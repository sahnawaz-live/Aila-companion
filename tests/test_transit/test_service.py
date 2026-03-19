from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from apps.core.exceptions import BusinessRuleError, NotFoundError, PassExpiredError
from apps.transit.service import TransitService


class TestTransitService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = TransitService(repo=self.mock_repo)

    def _make_ticket_doc(self, **overrides):
        base = {
            "$id": "tt1",
            "pass_id": "p1",
            "provider_name": "NYC MTA",
            "provider_id": "mta-1",
            "ticket_type": "day_pass",
            "zone": "Zone 1",
            "rides_remaining": 10,
            "rides_used": 2,
            "qr_payload_encrypted": "encrypted_qr",
            "nfc_token_id": None,
            "valid_from": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),
            "valid_until": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "status": "active",
        }
        base.update(overrides)
        return base

    def test_get_ticket_not_found(self):
        self.mock_repo.get_ticket.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_ticket("tt1")

    def test_get_ticket_success(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc()
        result = self.service.get_ticket("tt1")
        assert result.id == "tt1"
        assert result.provider_name == "NYC MTA"
        assert result.rides_remaining == 10

    def test_validate_ride_not_found(self):
        self.mock_repo.get_ticket.return_value = None
        with pytest.raises(NotFoundError):
            self.service.validate_ride("tt1", "d1")

    def test_validate_ride_exhausted(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc(
            status="exhausted"
        )
        with pytest.raises(BusinessRuleError, match="No rides"):
            self.service.validate_ride("tt1", "d1")

    def test_validate_ride_expired(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc(
            valid_until=(datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        )
        with pytest.raises(PassExpiredError):
            self.service.validate_ride("tt1", "d1")

    def test_validate_ride_success(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc(
            rides_remaining=5, rides_used=3
        )
        result = self.service.validate_ride("tt1", "d1")
        assert result.success is True
        assert result.rides_used == 4
        assert result.rides_remaining == 4
        assert result.status == "active"

    def test_validate_ride_last_ride_exhausts(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc(
            rides_remaining=1, rides_used=9
        )
        result = self.service.validate_ride("tt1", "d1")
        assert result.success is True
        assert result.rides_remaining == 0
        assert result.status == "exhausted"

    def test_validate_ride_unlimited(self):
        self.mock_repo.get_ticket.return_value = self._make_ticket_doc(
            rides_remaining=None, rides_used=100
        )
        result = self.service.validate_ride("tt1", "d1")
        assert result.success is True
        assert result.rides_remaining is None
        assert result.rides_used == 101

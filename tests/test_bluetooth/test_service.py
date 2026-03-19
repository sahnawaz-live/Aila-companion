from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from apps.bluetooth.schemas import BLESessionCreateRequest
from apps.bluetooth.service import BLEService
from apps.core.exceptions import BusinessRuleError, NotFoundError


class TestBLEService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = BLEService(repo=self.mock_repo)

    def _make_session_doc(self, **overrides):
        base = {
            "$id": "ble1",
            "pass_id": "p1",
            "lock_id": "lock-door-412",
            "session_key_encrypted": "encrypted_key",
            "challenge": "abcdef1234567890",
            "lock_vendor": "generic",
            "status": "pending",
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
        }
        base.update(overrides)
        return base

    def test_create_session(self):
        self.mock_repo.create_session.return_value = {
            "$id": "ble1",
        }
        result = self.service.create_session(
            BLESessionCreateRequest(
                pass_id="p1", lock_id="lock-1", lock_vendor="assa_abloy"
            ),
            device_id="d1",
        )
        assert result.id == "ble1"
        assert result.lock_vendor == "assa_abloy"
        assert result.session_key  # Non-empty
        assert result.challenge  # Non-empty
        self.mock_repo.create_session.assert_called_once()

    def test_get_session_not_found(self):
        self.mock_repo.get_session.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_session("ble1", "d1")

    def test_get_session_closed(self):
        self.mock_repo.get_session.return_value = self._make_session_doc(
            status="closed"
        )
        with pytest.raises(BusinessRuleError, match="closed"):
            self.service.get_session("ble1", "d1")

    def test_get_session_expired(self):
        self.mock_repo.get_session.return_value = self._make_session_doc(
            expires_at=(datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        )
        with pytest.raises(BusinessRuleError, match="expired"):
            self.service.get_session("ble1", "d1")

    def test_close_session_not_found(self):
        self.mock_repo.get_session.return_value = None
        with pytest.raises(NotFoundError):
            self.service.close_session("ble1")

    def test_close_session_success(self):
        self.mock_repo.get_session.return_value = self._make_session_doc()
        self.service.close_session("ble1")
        self.mock_repo.update_session.assert_called_once_with(
            "ble1", {"status": "closed"}
        )

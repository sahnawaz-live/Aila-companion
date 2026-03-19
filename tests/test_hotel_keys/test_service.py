from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from apps.core.exceptions import BusinessRuleError, NotFoundError, PassExpiredError
from apps.hotel_keys.service import HotelKeyService


class TestHotelKeyService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = HotelKeyService(repo=self.mock_repo)

    def _make_key_doc(self, **overrides):
        base = {
            "$id": "hk1",
            "pass_id": "p1",
            "hotel_name": "Grand Hotel",
            "hotel_id": "h1",
            "room_number": "412",
            "floor": "4",
            "access_zones": ["room_412", "pool", "gym"],
            "key_data_encrypted": "deadbeef",
            "nfc_token_id": None,
            "ble_config": None,
            "check_in": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),
            "check_out": (datetime.now(timezone.utc) + timedelta(days=3)).isoformat(),
            "status": "pending",
        }
        base.update(overrides)
        return base

    def test_get_hotel_key_not_found(self):
        self.mock_repo.get_hotel_key.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_hotel_key("hk1")

    def test_get_hotel_key_success(self):
        self.mock_repo.get_hotel_key.return_value = self._make_key_doc()
        result = self.service.get_hotel_key("hk1")
        assert result.id == "hk1"
        assert result.room_number == "412"
        assert "pool" in result.access_zones

    def test_activate_key_not_found(self):
        self.mock_repo.get_hotel_key.return_value = None
        with pytest.raises(NotFoundError):
            self.service.activate_key("hk1", "d1")

    def test_activate_key_revoked(self):
        doc = self._make_key_doc(status="revoked")
        self.mock_repo.get_hotel_key.return_value = doc
        with pytest.raises(BusinessRuleError, match="revoked"):
            self.service.activate_key("hk1", "d1")

    def test_activate_key_expired(self):
        doc = self._make_key_doc(
            check_out=(datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        )
        self.mock_repo.get_hotel_key.return_value = doc
        with pytest.raises(PassExpiredError):
            self.service.activate_key("hk1", "d1")

    def test_activate_key_success(self):
        doc = self._make_key_doc()
        self.mock_repo.get_hotel_key.return_value = doc
        result = self.service.activate_key("hk1", "d1")
        assert result.status == "active"
        self.mock_repo.update_hotel_key.assert_called_once_with(
            "hk1", {"status": "active"}
        )

    def test_get_nfc_payload_no_nfc(self):
        doc = self._make_key_doc(status="active", nfc_token_id=None)
        self.mock_repo.get_hotel_key.return_value = doc
        with pytest.raises(BusinessRuleError, match="NFC not configured"):
            self.service.get_nfc_payload("hk1", "d1")

    def test_get_ble_config_no_ble(self):
        doc = self._make_key_doc(status="active", ble_config=None)
        self.mock_repo.get_hotel_key.return_value = doc
        with pytest.raises(BusinessRuleError, match="BLE not configured"):
            self.service.get_ble_config("hk1")

    def test_get_ble_config_success(self):
        ble = {
            "lock_vendor": "assa_abloy",
            "lock_id": "lock-1",
            "session_key": "abc123",
            "service_uuid": "0000-1111",
            "characteristic_uuid": "2222-3333",
        }
        doc = self._make_key_doc(status="active", ble_config=ble)
        self.mock_repo.get_hotel_key.return_value = doc
        result = self.service.get_ble_config("hk1")
        assert result.lock_vendor == "assa_abloy"
        assert result.lock_id == "lock-1"

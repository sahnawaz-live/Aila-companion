from unittest.mock import MagicMock

import pytest

from apps.core.exceptions import BusinessRuleError, NotFoundError
from apps.nfc.schemas import NFCValidateRequest
from apps.nfc.service import NFCService


class TestNFCService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = NFCService(repo=self.mock_repo)

    def _make_token_doc(self, **overrides):
        base = {
            "$id": "nfc1",
            "pass_id": "p1",
            "token_uid": "aabbccdd001122",
            "master_key_id": "hotel_master",
            "diversified_key_encrypted": "encrypted_data",
            "anti_replay_counter": 5,
            "token_type": "hce",
            "status": "active",
        }
        base.update(overrides)
        return base

    def test_get_token_not_found(self):
        self.mock_repo.get_token.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_token("nfc1")

    def test_get_token_success(self):
        self.mock_repo.get_token.return_value = self._make_token_doc()
        result = self.service.get_token("nfc1")
        assert result.id == "nfc1"
        assert result.token_uid == "aabbccdd001122"
        assert result.anti_replay_counter == 5

    def test_provision_token_not_found(self):
        self.mock_repo.get_token.return_value = None
        with pytest.raises(NotFoundError):
            self.service.provision_token("nfc1", "d1")

    def test_provision_token_revoked(self):
        self.mock_repo.get_token.return_value = self._make_token_doc(status="revoked")
        with pytest.raises(BusinessRuleError, match="revoked"):
            self.service.provision_token("nfc1", "d1")

    def test_validate_tap_unknown_token(self):
        self.mock_repo.get_token_by_uid.return_value = None
        result = self.service.validate_tap(
            NFCValidateRequest(token_uid="unknown", counter=1)
        )
        assert result.valid is False
        assert "Unknown" in result.message

    def test_validate_tap_inactive_token(self):
        self.mock_repo.get_token_by_uid.return_value = self._make_token_doc(
            status="provisioned"
        )
        result = self.service.validate_tap(
            NFCValidateRequest(token_uid="aabbccdd001122", counter=10)
        )
        assert result.valid is False
        assert "provisioned" in result.message

    def test_validate_tap_anti_replay_violation(self):
        self.mock_repo.get_token_by_uid.return_value = self._make_token_doc(
            anti_replay_counter=10
        )
        result = self.service.validate_tap(
            NFCValidateRequest(token_uid="aabbccdd001122", counter=5)
        )
        assert result.valid is False
        assert "Anti-replay" in result.message

    def test_validate_tap_counter_equal_rejected(self):
        self.mock_repo.get_token_by_uid.return_value = self._make_token_doc(
            anti_replay_counter=10
        )
        result = self.service.validate_tap(
            NFCValidateRequest(token_uid="aabbccdd001122", counter=10)
        )
        assert result.valid is False

    def test_validate_tap_success(self):
        self.mock_repo.get_token_by_uid.return_value = self._make_token_doc(
            anti_replay_counter=5
        )
        result = self.service.validate_tap(
            NFCValidateRequest(token_uid="aabbccdd001122", counter=6)
        )
        assert result.valid is True
        assert result.message == "Access granted"
        self.mock_repo.update_token.assert_called_once()

    def test_increment_counter_not_found(self):
        self.mock_repo.get_token.return_value = None
        with pytest.raises(NotFoundError):
            self.service.increment_counter("nfc1")

    def test_increment_counter_success(self):
        self.mock_repo.get_token.return_value = self._make_token_doc(
            anti_replay_counter=5
        )
        result = self.service.increment_counter("nfc1")
        assert result.new_counter == 6

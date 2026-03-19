from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from apps.core.exceptions import BusinessRuleError, PassExpiredError
from apps.qr_access.schemas import QRValidateRequest
from apps.qr_access.service import QRAccessService


class TestQRAccessService:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = QRAccessService(repo=self.mock_repo)

    def _make_qr_doc(self, **overrides):
        base = {
            "$id": "qr1",
            "pass_id": "p1",
            "secret_seed": "encrypted_seed",
            "rotation_interval": 30,
            "purpose": "gate_access",
            "scope": "main_entrance",
            "max_uses": None,
            "use_count": 0,
            "valid_from": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),
            "valid_until": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
        }
        base.update(overrides)
        return base

    def test_get_qr_access_not_found(self):
        self.mock_repo.get_qr_access.return_value = None
        with pytest.raises(Exception):
            self.service.get_qr_access("qr1")

    def test_get_qr_access_success(self):
        self.mock_repo.get_qr_access.return_value = self._make_qr_doc()
        result = self.service.get_qr_access("qr1")
        assert result.id == "qr1"
        assert result.purpose == "gate_access"
        assert result.rotation_interval == 30

    def test_validate_qr_invalid_format(self):
        result = self.service.validate_qr(
            QRValidateRequest(qr_code="not-a-valid-qr")
        )
        assert result.valid is False

    def test_validate_qr_not_found(self):
        self.mock_repo.get_qr_access.return_value = None
        result = self.service.validate_qr(
            QRValidateRequest(qr_code="aila-qr://qr1:123456")
        )
        assert result.valid is False
        assert "not found" in result.message

    def test_validate_qr_expired(self):
        doc = self._make_qr_doc(
            valid_until=(datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        )
        self.mock_repo.get_qr_access.return_value = doc
        result = self.service.validate_qr(
            QRValidateRequest(qr_code="aila-qr://qr1:123456")
        )
        assert result.valid is False
        assert "expired" in result.message.lower()

    def test_validate_qr_usage_limit_reached(self):
        doc = self._make_qr_doc(max_uses=5, use_count=5)
        self.mock_repo.get_qr_access.return_value = doc
        result = self.service.validate_qr(
            QRValidateRequest(qr_code="aila-qr://qr1:123456")
        )
        assert result.valid is False
        assert "limit" in result.message.lower()

    def test_validate_qr_success(self):
        doc = self._make_qr_doc()
        self.mock_repo.get_qr_access.return_value = doc
        result = self.service.validate_qr(
            QRValidateRequest(qr_code="aila-qr://qr1:123456")
        )
        assert result.valid is True
        assert result.purpose == "gate_access"

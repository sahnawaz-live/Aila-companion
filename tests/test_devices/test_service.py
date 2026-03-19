import os
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

from apps.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    NotFoundError,
    ValidationError,
)
from apps.devices.schemas import PairCompleteRequest, PairInitiateRequest
from apps.devices.service import DeviceService


def _generate_test_keypair():
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return private_key, public_pem


def _sign_challenge(private_key, challenge_hex: str) -> str:
    challenge_bytes = bytes.fromhex(challenge_hex)
    signature = private_key.sign(challenge_bytes, ec.ECDSA(hashes.SHA256()))
    return signature.hex()


class TestDeviceServicePairing:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = DeviceService(repo=self.mock_repo)

    def test_initiate_pairing_creates_session(self):
        self.mock_repo.create_pairing_session.return_value = {"$id": "session-1"}

        result = self.service.initiate_pairing(
            PairInitiateRequest(user_id="user-1")
        )

        assert len(result.pairing_code) == 6
        assert result.pairing_code.isdigit()
        assert len(result.challenge) == 64  # 32 bytes hex
        assert "aila-companion://pair" in result.deep_link
        assert result.expires_at > datetime.now(timezone.utc)
        self.mock_repo.create_pairing_session.assert_called_once()

    def test_complete_pairing_not_found(self):
        self.mock_repo.get_pairing_session_by_code.return_value = None

        with pytest.raises(NotFoundError, match="not found"):
            self.service.complete_pairing(
                PairCompleteRequest(
                    pairing_code="123456",
                    challenge_signature="abc",
                    public_key="key",
                    device_name="Test",
                    platform="android",
                    device_fingerprint="fp",
                )
            )

    def test_complete_pairing_expired(self):
        expired = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        self.mock_repo.get_pairing_session_by_code.return_value = {
            "$id": "session-1",
            "user_id": "user-1",
            "challenge": os.urandom(32).hex(),
            "expires_at": expired,
            "status": "pending",
        }

        with pytest.raises(BusinessRuleError, match="expired"):
            self.service.complete_pairing(
                PairCompleteRequest(
                    pairing_code="123456",
                    challenge_signature="abc",
                    public_key="key",
                    device_name="Test",
                    platform="android",
                    device_fingerprint="fp",
                )
            )

    def test_complete_pairing_invalid_platform(self):
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        self.mock_repo.get_pairing_session_by_code.return_value = {
            "$id": "session-1",
            "user_id": "user-1",
            "challenge": os.urandom(32).hex(),
            "expires_at": future,
            "status": "pending",
        }

        with pytest.raises(ValidationError, match="Platform"):
            self.service.complete_pairing(
                PairCompleteRequest(
                    pairing_code="123456",
                    challenge_signature="abc",
                    public_key="key",
                    device_name="Test",
                    platform="windows",
                    device_fingerprint="fp",
                )
            )

    def test_complete_pairing_success(self):
        challenge = os.urandom(32).hex()
        private_key, public_pem = _generate_test_keypair()
        signature_hex = _sign_challenge(private_key, challenge)

        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        self.mock_repo.get_pairing_session_by_code.return_value = {
            "$id": "session-1",
            "user_id": "user-1",
            "challenge": challenge,
            "expires_at": future,
            "status": "pending",
        }
        self.mock_repo.create_device.return_value = {"$id": "device-1"}
        self.mock_repo.update_device.return_value = {}
        self.mock_repo.update_pairing_session.return_value = {}

        result = self.service.complete_pairing(
            PairCompleteRequest(
                pairing_code="123456",
                challenge_signature=signature_hex,
                public_key=public_pem,
                device_name="Pixel 8",
                platform="android",
                device_fingerprint="test-fp",
            )
        )

        assert result.device_id == "device-1"
        assert result.device_token  # Non-empty JWT
        assert result.expires_at > datetime.now(timezone.utc)
        self.mock_repo.create_device.assert_called_once()

    def test_complete_pairing_bad_signature(self):
        challenge = os.urandom(32).hex()
        _, public_pem = _generate_test_keypair()

        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
        self.mock_repo.get_pairing_session_by_code.return_value = {
            "$id": "session-1",
            "user_id": "user-1",
            "challenge": challenge,
            "expires_at": future,
            "status": "pending",
        }

        with pytest.raises(AuthenticationError, match="Invalid challenge signature"):
            self.service.complete_pairing(
                PairCompleteRequest(
                    pairing_code="123456",
                    challenge_signature="deadbeef" * 16,
                    public_key=public_pem,
                    device_name="Test",
                    platform="ios",
                    device_fingerprint="fp",
                )
            )


class TestDeviceServiceCRUD:
    def setup_method(self):
        self.mock_repo = MagicMock()
        self.service = DeviceService(repo=self.mock_repo)

    def test_list_devices(self):
        self.mock_repo.list_devices_by_user.return_value = [
            {
                "$id": "d1",
                "device_name": "Phone",
                "platform": "android",
                "status": "active",
                "paired_at": None,
                "last_seen_at": None,
            }
        ]
        result = self.service.list_devices("user-1")
        assert result.total == 1
        assert result.devices[0].id == "d1"

    def test_get_device_not_found(self):
        self.mock_repo.get_device.return_value = None
        with pytest.raises(NotFoundError):
            self.service.get_device("nonexistent")

    def test_get_device_success(self):
        self.mock_repo.get_device.return_value = {
            "$id": "d1",
            "device_name": "iPhone",
            "platform": "ios",
            "status": "active",
            "paired_at": None,
            "last_seen_at": None,
        }
        result = self.service.get_device("d1")
        assert result.id == "d1"
        assert result.platform == "ios"

    def test_revoke_device_not_found(self):
        self.mock_repo.get_device.return_value = None
        with pytest.raises(NotFoundError):
            self.service.revoke_device("d1", "user-1")

    def test_revoke_device_wrong_user(self):
        self.mock_repo.get_device.return_value = {
            "$id": "d1",
            "user_id": "user-2",
        }
        with pytest.raises(AuthenticationError):
            self.service.revoke_device("d1", "user-1")

    def test_revoke_device_success(self):
        self.mock_repo.get_device.return_value = {
            "$id": "d1",
            "user_id": "user-1",
        }
        self.service.revoke_device("d1", "user-1")
        self.mock_repo.update_device.assert_called_once_with(
            "d1", {"status": "revoked"}
        )

    def test_update_push_token_not_found(self):
        self.mock_repo.get_device.return_value = None
        with pytest.raises(NotFoundError):
            self.service.update_push_token("d1", "user-1", "token")

    def test_update_push_token_wrong_user(self):
        self.mock_repo.get_device.return_value = {
            "$id": "d1",
            "user_id": "user-2",
        }
        with pytest.raises(AuthenticationError):
            self.service.update_push_token("d1", "user-1", "token")

    def test_update_push_token_success(self):
        self.mock_repo.get_device.return_value = {
            "$id": "d1",
            "user_id": "user-1",
        }
        self.service.update_push_token("d1", "user-1", "new-push-token")
        self.mock_repo.update_device.assert_called_once_with(
            "d1", {"push_token": "new-push-token"}
        )

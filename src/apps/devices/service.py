import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

from apps.core.config import settings
from apps.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    NotFoundError,
    ValidationError,
)
from apps.core.logger import setup_logger
from apps.core.security import create_device_token

from .repository import DeviceRepository
from .schemas import (
    DeviceListResponse,
    DeviceResponse,
    PairCompleteRequest,
    PairCompleteResponse,
    PairInitiateRequest,
    PairInitiateResponse,
)

logger = setup_logger(__name__)

PAIRING_SESSION_TTL_MINUTES = 10


class DeviceService:
    def __init__(self, repo: DeviceRepository | None = None):
        self.repo = repo or DeviceRepository()

    def initiate_pairing(self, request: PairInitiateRequest) -> PairInitiateResponse:
        pairing_code = f"{secrets.randbelow(1000000):06d}"
        challenge = os.urandom(32).hex()
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=PAIRING_SESSION_TTL_MINUTES
        )

        self.repo.create_pairing_session(
            {
                "user_id": request.user_id,
                "pairing_code": pairing_code,
                "challenge": challenge,
                "status": "pending",
                "expires_at": expires_at.isoformat(),
            }
        )

        deep_link = (
            f"aila-companion://pair?code={pairing_code}&challenge={challenge}"
        )

        return PairInitiateResponse(
            pairing_code=pairing_code,
            challenge=challenge,
            expires_at=expires_at,
            deep_link=deep_link,
            qr_payload=deep_link,
        )

    def complete_pairing(self, request: PairCompleteRequest) -> PairCompleteResponse:
        session = self.repo.get_pairing_session_by_code(request.pairing_code)
        if not session:
            raise NotFoundError("Pairing session not found or expired")

        expires_at_str = session.get("expires_at", "")
        if expires_at_str:
            expires_at = datetime.fromisoformat(expires_at_str)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > expires_at:
                raise BusinessRuleError("Pairing session has expired")

        if request.platform not in ("android", "ios"):
            raise ValidationError("Platform must be 'android' or 'ios'")

        challenge_bytes = bytes.fromhex(session["challenge"])
        self._verify_challenge_signature(
            challenge_bytes, request.challenge_signature, request.public_key
        )

        device_token = create_device_token(
            device_id="pending", user_id=session["user_id"]
        )
        token_hash = hashlib.sha256(device_token.encode()).hexdigest()

        device_doc = self.repo.create_device(
            {
                "user_id": session["user_id"],
                "device_name": request.device_name,
                "platform": request.platform,
                "device_fingerprint": request.device_fingerprint,
                "public_key": request.public_key,
                "device_token_hash": token_hash,
                "status": "active",
                "paired_at": datetime.now(timezone.utc).isoformat(),
            }
        )

        device_id = device_doc["$id"]

        device_token = create_device_token(
            device_id=device_id, user_id=session["user_id"]
        )
        token_hash = hashlib.sha256(device_token.encode()).hexdigest()
        self.repo.update_device(device_id, {"device_token_hash": token_hash})

        self.repo.update_pairing_session(
            session["$id"],
            {
                "status": "completed",
                "device_public_key": request.public_key,
            },
        )

        token_exp = datetime.now(timezone.utc) + timedelta(
            days=settings.DEVICE_TOKEN_EXPIRY_DAYS
        )

        logger.info(
            f"Device paired: {device_id} for user {session['user_id']}"
        )

        return PairCompleteResponse(
            device_id=device_id,
            device_token=device_token,
            expires_at=token_exp,
        )

    def list_devices(self, user_id: str) -> DeviceListResponse:
        docs = self.repo.list_devices_by_user(user_id)
        devices = [
            DeviceResponse(
                id=d["$id"],
                device_name=d["device_name"],
                platform=d["platform"],
                status=d["status"],
                paired_at=d.get("paired_at"),
                last_seen_at=d.get("last_seen_at"),
            )
            for d in docs
        ]
        return DeviceListResponse(devices=devices, total=len(devices))

    def get_device(self, device_id: str) -> DeviceResponse:
        doc = self.repo.get_device(device_id)
        if not doc:
            raise NotFoundError(f"Device {device_id} not found")
        return DeviceResponse(
            id=doc["$id"],
            device_name=doc["device_name"],
            platform=doc["platform"],
            status=doc["status"],
            paired_at=doc.get("paired_at"),
            last_seen_at=doc.get("last_seen_at"),
        )

    def revoke_device(self, device_id: str, user_id: str) -> None:
        doc = self.repo.get_device(device_id)
        if not doc:
            raise NotFoundError(f"Device {device_id} not found")
        if doc["user_id"] != user_id:
            raise AuthenticationError("Device does not belong to this user")
        self.repo.update_device(device_id, {"status": "revoked"})
        logger.info(f"Device revoked: {device_id}")

    def update_push_token(
        self, device_id: str, user_id: str, push_token: str
    ) -> None:
        doc = self.repo.get_device(device_id)
        if not doc:
            raise NotFoundError(f"Device {device_id} not found")
        if doc["user_id"] != user_id:
            raise AuthenticationError("Device does not belong to this user")
        self.repo.update_device(device_id, {"push_token": push_token})

    def _verify_challenge_signature(
        self, challenge: bytes, signature_hex: str, public_key_pem: str
    ) -> None:
        try:
            public_key = serialization.load_pem_public_key(
                public_key_pem.encode()
            )
            signature_bytes = bytes.fromhex(signature_hex)
            public_key.verify(signature_bytes, challenge, ec.ECDSA(hashes.SHA256()))
        except Exception as e:
            raise AuthenticationError(
                "Invalid challenge signature", details={"reason": str(e)}
            )

import hashlib
import os
from datetime import datetime, timedelta, timezone

from apps.core.crypto import decrypt_payload, encrypt_payload
from apps.core.exceptions import BusinessRuleError, NotFoundError
from apps.core.logger import setup_logger

from .repository import BLERepository
from .schemas import (
    BLEAuthenticateResponse,
    BLESessionCreateRequest,
    BLESessionResponse,
)

logger = setup_logger(__name__)

BLE_SESSION_TTL_MINUTES = 5


class BLEService:
    def __init__(self, repo: BLERepository | None = None):
        self.repo = repo or BLERepository()

    def create_session(
        self, request: BLESessionCreateRequest, device_id: str
    ) -> BLESessionResponse:
        session_key = os.urandom(32).hex()
        challenge = os.urandom(16).hex()
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=BLE_SESSION_TTL_MINUTES
        )

        encrypted_key = encrypt_payload(
            session_key, device_id, request.pass_id
        )

        doc = self.repo.create_session(
            {
                "pass_id": request.pass_id,
                "lock_id": request.lock_id,
                "session_key_encrypted": encrypted_key,
                "challenge": challenge,
                "lock_vendor": request.lock_vendor,
                "status": "pending",
                "expires_at": expires_at.isoformat(),
            }
        )

        logger.info(
            f"BLE session created: {doc['$id']} for lock {request.lock_id}"
        )

        return BLESessionResponse(
            id=doc["$id"],
            pass_id=request.pass_id,
            lock_id=request.lock_id,
            lock_vendor=request.lock_vendor,
            status="pending",
            session_key=session_key,
            challenge=challenge,
            expires_at=expires_at,
        )

    def get_session(
        self, session_id: str, device_id: str
    ) -> BLESessionResponse:
        doc = self.repo.get_session(session_id)
        if not doc:
            raise NotFoundError(f"BLE session {session_id} not found")

        self._check_session_valid(doc)

        pass_id = doc["pass_id"]
        session_key = decrypt_payload(
            doc["session_key_encrypted"], device_id, pass_id
        )

        return BLESessionResponse(
            id=doc["$id"],
            pass_id=pass_id,
            lock_id=doc["lock_id"],
            lock_vendor=doc["lock_vendor"],
            status=doc["status"],
            session_key=session_key,
            challenge=doc.get("challenge"),
            expires_at=doc.get("expires_at"),
        )

    def authenticate_session(
        self, session_id: str, challenge_response: str, device_id: str
    ) -> BLEAuthenticateResponse:
        doc = self.repo.get_session(session_id)
        if not doc:
            raise NotFoundError(f"BLE session {session_id} not found")

        self._check_session_valid(doc)

        pass_id = doc["pass_id"]
        session_key = decrypt_payload(
            doc["session_key_encrypted"], device_id, pass_id
        )

        expected = hashlib.sha256(
            f"{session_key}:{doc['challenge']}".encode()
        ).hexdigest()

        if challenge_response != expected:
            logger.warning(f"BLE auth failed for session {session_id}")
            return BLEAuthenticateResponse(
                authenticated=False,
                message="Challenge response mismatch",
                status=doc["status"],
            )

        self.repo.update_session(session_id, {"status": "authenticated"})

        logger.info(f"BLE session authenticated: {session_id}")

        return BLEAuthenticateResponse(
            authenticated=True,
            message="Authenticated successfully",
            status="authenticated",
        )

    def close_session(self, session_id: str) -> None:
        doc = self.repo.get_session(session_id)
        if not doc:
            raise NotFoundError(f"BLE session {session_id} not found")

        self.repo.update_session(session_id, {"status": "closed"})
        logger.info(f"BLE session closed: {session_id}")

    def _check_session_valid(self, doc: dict) -> None:
        if doc["status"] == "closed":
            raise BusinessRuleError("BLE session is closed")

        expires_at = doc.get("expires_at")
        if expires_at:
            ea = datetime.fromisoformat(expires_at)
            if ea.tzinfo is None:
                ea = ea.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) > ea:
                raise BusinessRuleError("BLE session has expired")

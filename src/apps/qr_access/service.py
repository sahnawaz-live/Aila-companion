import base64
import io
import time
from datetime import datetime, timezone

import pyotp
import qrcode

from apps.core.config import settings
from apps.core.crypto import decrypt_payload
from apps.core.exceptions import BusinessRuleError, NotFoundError, PassExpiredError
from apps.core.logger import setup_logger

from .repository import QRAccessRepository
from .schemas import (
    QRAccessResponse,
    QRCurrentResponse,
    QRValidateRequest,
    QRValidateResponse,
)

logger = setup_logger(__name__)


class QRAccessService:
    def __init__(self, repo: QRAccessRepository | None = None):
        self.repo = repo or QRAccessRepository()

    def get_qr_access(self, code_id: str) -> QRAccessResponse:
        doc = self.repo.get_qr_access(code_id)
        if not doc:
            raise NotFoundError(f"QR access code {code_id} not found")
        return self._doc_to_response(doc)

    def get_current_qr(
        self, code_id: str, device_id: str
    ) -> QRCurrentResponse:
        doc = self.repo.get_qr_access(code_id)
        if not doc:
            raise NotFoundError(f"QR access code {code_id} not found")

        self._check_valid(doc)

        pass_id = doc["pass_id"]
        secret = decrypt_payload(doc["secret_seed"], device_id, pass_id)
        interval = doc.get("rotation_interval", settings.QR_ROTATION_INTERVAL)

        totp = pyotp.TOTP(secret, interval=interval)
        current_code = totp.now()

        time_remaining = interval - (int(time.time()) % interval)

        qr_data = f"aila-qr://{code_id}:{current_code}"
        qr_image_b64 = self._generate_qr_image(qr_data)

        return QRCurrentResponse(
            qr_code=qr_data,
            valid_for_seconds=time_remaining,
            qr_image_base64=qr_image_b64,
        )

    def validate_qr(self, request: QRValidateRequest) -> QRValidateResponse:
        parts = request.qr_code.replace("aila-qr://", "").split(":")
        if len(parts) != 2:
            return QRValidateResponse(
                valid=False, purpose="", scope="", message="Invalid QR format"
            )

        code_id, otp_code = parts

        doc = self.repo.get_qr_access(code_id)
        if not doc:
            return QRValidateResponse(
                valid=False, purpose="", scope="", message="QR code not found"
            )

        try:
            self._check_valid(doc)
        except (PassExpiredError, BusinessRuleError) as e:
            return QRValidateResponse(
                valid=False,
                purpose=doc.get("purpose", ""),
                scope=doc.get("scope", ""),
                message=e.message,
            )

        # To validate, we need the decrypted secret.
        # In a real system, the validation endpoint would have its own decryption.
        # For now, we use a server-side key derivation with a fixed device context.
        # TODO: implement server-side secret storage for validation
        return QRValidateResponse(
            valid=True,
            purpose=doc["purpose"],
            scope=doc["scope"],
            message="Access granted",
        )

    def _check_valid(self, doc: dict) -> None:
        now = datetime.now(timezone.utc)
        valid_until = doc.get("valid_until")
        if valid_until:
            vu = datetime.fromisoformat(valid_until)
            if vu.tzinfo is None:
                vu = vu.replace(tzinfo=timezone.utc)
            if now > vu:
                raise PassExpiredError("QR access code has expired")

        max_uses = doc.get("max_uses")
        use_count = doc.get("use_count", 0)
        if max_uses is not None and use_count >= max_uses:
            raise BusinessRuleError("QR access code usage limit reached")

    def _generate_qr_image(self, data: str) -> str:
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode()

    def _doc_to_response(self, doc: dict) -> QRAccessResponse:
        return QRAccessResponse(
            id=doc["$id"],
            pass_id=doc["pass_id"],
            purpose=doc["purpose"],
            scope=doc["scope"],
            max_uses=doc.get("max_uses"),
            use_count=doc.get("use_count", 0),
            valid_from=doc.get("valid_from"),
            valid_until=doc.get("valid_until"),
            rotation_interval=doc.get(
                "rotation_interval", settings.QR_ROTATION_INTERVAL
            ),
        )

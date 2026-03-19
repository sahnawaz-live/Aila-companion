from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class QRAccessResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_id: str
    purpose: str
    scope: str
    max_uses: Optional[int] = None
    use_count: int
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    rotation_interval: int


class QRCurrentResponse(BaseModel):
    qr_code: str  # Current TOTP-based QR data
    valid_for_seconds: int  # Seconds until rotation
    qr_image_base64: Optional[str] = None


class QRValidateRequest(BaseModel):
    qr_code: str
    scanner_id: Optional[str] = None
    location: Optional[str] = None


class QRValidateResponse(BaseModel):
    valid: bool
    purpose: str
    scope: str
    message: str

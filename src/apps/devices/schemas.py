from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PairInitiateRequest(BaseModel):
    user_id: str


class PairInitiateResponse(BaseModel):
    pairing_code: str
    challenge: str
    expires_at: datetime
    deep_link: str
    qr_payload: str


class PairCompleteRequest(BaseModel):
    pairing_code: str
    challenge_signature: str  # Hex-encoded ECDSA signature
    public_key: str  # PEM-encoded ECDSA P-256 public key
    device_name: str
    platform: str  # "android" | "ios"
    device_fingerprint: str


class PairCompleteResponse(BaseModel):
    device_id: str
    device_token: str
    expires_at: datetime


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    device_name: str
    platform: str
    status: str
    paired_at: Optional[datetime] = None
    last_seen_at: Optional[datetime] = None


class DeviceListResponse(BaseModel):
    devices: list[DeviceResponse]
    total: int


class UpdatePushTokenRequest(BaseModel):
    push_token: str

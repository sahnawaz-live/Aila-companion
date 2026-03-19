from datetime import datetime
from typing import Optional

from pydantic import ConfigDict, Field

from apps.core.appwrite_models import AppwriteRowMeta


class DeviceRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str
    device_name: str
    platform: str  # "android" | "ios"
    device_fingerprint: str
    public_key: str  # ECDSA P-256 public key (PEM)
    device_token_hash: str  # bcrypt hash of the device token
    status: str = "pending"  # "pending" | "active" | "revoked"
    paired_at: Optional[datetime] = None
    last_seen_at: Optional[datetime] = None
    push_token: Optional[str] = None


class PairingSessionRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str
    pairing_code: str  # 6-digit code
    challenge: str  # Cryptographic challenge (hex)
    status: str = "pending"  # "pending" | "completed" | "expired"
    expires_at: datetime = Field(...)
    device_public_key: Optional[str] = None

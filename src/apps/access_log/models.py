from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class AccessLogRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str
    device_id: str
    pass_id: str
    action: str  # "unlock" | "validate" | "scan" | "tap"
    medium: str  # "nfc" | "qr" | "ble" | "link"
    result: str  # "granted" | "denied" | "expired" | "revoked"
    location: Optional[str] = None
    ip_address: Optional[str] = None
    device_info: Optional[dict] = None
    failure_reason: Optional[str] = None

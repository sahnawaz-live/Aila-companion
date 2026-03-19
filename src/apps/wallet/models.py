from datetime import datetime
from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class PassRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str
    device_id: str
    pass_type: str  # "hotel_key" | "transit_ticket" | "qr_access" | "nfc_token" | "ble_session"
    reference_id: str  # FK to specific type collection
    issuer_name: str
    issuer_id: Optional[str] = None
    title: str
    subtitle: Optional[str] = None
    status: str = "active"  # "active" | "expired" | "revoked" | "used"
    valid_from: datetime = None
    valid_until: datetime = None
    metadata: Optional[dict] = None

from datetime import datetime
from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class TransitTicketRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    pass_id: str
    provider_name: str  # "NYC MTA", "London TfL"
    provider_id: Optional[str] = None
    ticket_type: str  # "single_ride" | "day_pass" | "weekly" | "monthly"
    zone: Optional[str] = None  # "Zone 1-2"
    rides_remaining: Optional[int] = None  # None = unlimited
    rides_used: int = 0
    qr_payload_encrypted: str  # Encrypted QR data
    nfc_token_id: Optional[str] = None
    valid_from: datetime = None
    valid_until: datetime = None
    status: str = "active"  # "active" | "exhausted" | "expired"

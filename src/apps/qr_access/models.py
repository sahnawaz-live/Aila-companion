from datetime import datetime
from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class QRAccessRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    pass_id: str
    secret_seed: str  # TOTP secret (encrypted)
    rotation_interval: int = 30  # Seconds between QR rotations
    purpose: str  # "gate_access" | "event_entry" | "lounge"
    scope: str  # What this QR grants access to
    max_uses: Optional[int] = None  # None = unlimited
    use_count: int = 0
    valid_from: datetime = None
    valid_until: datetime = None

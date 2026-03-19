from datetime import datetime
from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class BLESessionRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    pass_id: str
    lock_id: str  # Identifier of the physical lock
    session_key_encrypted: str  # Ephemeral AES session key
    challenge: Optional[str] = None  # Current challenge from lock
    lock_vendor: str = "generic"  # "assa_abloy" | "salto" | "dormakaba" | "generic"
    status: str = "pending"  # "pending" | "connected" | "authenticated" | "closed"
    expires_at: datetime = None

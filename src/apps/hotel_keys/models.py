from datetime import datetime
from typing import Optional

from pydantic import ConfigDict

from apps.core.appwrite_models import AppwriteRowMeta


class HotelKeyRow(AppwriteRowMeta):
    model_config = ConfigDict(populate_by_name=True)

    pass_id: str
    hotel_name: str
    hotel_id: Optional[str] = None  # Aila hotel booking ID
    room_number: str
    floor: Optional[str] = None
    access_zones: list[str] = []  # ["room_412", "pool", "gym", "parking_gate"]
    key_data_encrypted: str  # AES-256-GCM encrypted key payload
    nfc_token_id: Optional[str] = None
    ble_config: Optional[dict] = None  # BLE lock vendor config
    check_in: datetime = None
    check_out: datetime = None
    status: str = "pending"  # "pending" | "active" | "checked_out" | "revoked"

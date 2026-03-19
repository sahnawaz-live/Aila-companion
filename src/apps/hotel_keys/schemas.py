from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class HotelKeyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_id: str
    hotel_name: str
    hotel_id: Optional[str] = None
    room_number: str
    floor: Optional[str] = None
    access_zones: list[str]
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    status: str
    nfc_token_id: Optional[str] = None
    has_ble: bool = False


class NFCPayloadResponse(BaseModel):
    token_uid: str
    payload: str  # Decrypted NFC payload for the device to use
    anti_replay_counter: int


class BLEConfigResponse(BaseModel):
    lock_vendor: str
    lock_id: str
    session_key: str
    service_uuid: str
    characteristic_uuid: str


class ActivateKeyRequest(BaseModel):
    device_id: str

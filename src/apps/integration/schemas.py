from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class IssueHotelKeyRequest(BaseModel):
    user_id: str
    device_id: str
    hotel_name: str
    hotel_id: Optional[str] = None
    room_number: str
    floor: Optional[str] = None
    access_zones: list[str]
    check_in: datetime
    check_out: datetime
    key_data: str  # Raw key payload (will be encrypted)
    nfc_enabled: bool = False
    nfc_token_type: str = "hce"
    ble_config: Optional[dict] = None


class IssueTransitTicketRequest(BaseModel):
    user_id: str
    device_id: str
    provider_name: str
    provider_id: Optional[str] = None
    ticket_type: str  # "single_ride" | "day_pass" | "weekly" | "monthly"
    zone: Optional[str] = None
    rides_total: Optional[int] = None  # None = unlimited
    qr_data: str  # Raw QR payload (will be encrypted)
    valid_from: datetime
    valid_until: datetime
    nfc_enabled: bool = False


class IssueQRAccessRequest(BaseModel):
    user_id: str
    device_id: str
    purpose: str  # "gate_access" | "event_entry" | "lounge"
    scope: str
    title: str
    issuer_name: str
    rotation_interval: int = 30
    max_uses: Optional[int] = None
    valid_from: datetime
    valid_until: datetime


class IssueNFCTokenRequest(BaseModel):
    user_id: str
    device_id: str
    pass_id: str
    token_type: str = "hce"
    master_key_id: str
    diversified_key: str  # Raw key (will be encrypted)


class RevokePassRequest(BaseModel):
    pass_id: str
    reason: Optional[str] = None


class ExtendPassRequest(BaseModel):
    pass_id: str
    new_valid_until: datetime


class IssueResponse(BaseModel):
    pass_id: str
    reference_id: str
    status: str

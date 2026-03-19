from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class TransitTicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_id: str
    provider_name: str
    provider_id: Optional[str] = None
    ticket_type: str
    zone: Optional[str] = None
    rides_remaining: Optional[int] = None
    rides_used: int
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    status: str
    has_nfc: bool = False


class TransitTicketListResponse(BaseModel):
    tickets: list[TransitTicketResponse]
    total: int


class TransitValidateResponse(BaseModel):
    success: bool
    rides_remaining: Optional[int] = None
    rides_used: int
    status: str


class TransitQRResponse(BaseModel):
    qr_data: str  # Decrypted QR payload for display
    valid_until: Optional[datetime] = None

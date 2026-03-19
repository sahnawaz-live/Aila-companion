from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BLESessionCreateRequest(BaseModel):
    pass_id: str
    lock_id: str
    lock_vendor: str = "generic"


class BLESessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_id: str
    lock_id: str
    lock_vendor: str
    status: str
    session_key: Optional[str] = None  # Only included when session is active
    challenge: Optional[str] = None
    expires_at: Optional[datetime] = None


class BLEAuthenticateRequest(BaseModel):
    challenge_response: str  # Device's response to challenge


class BLEAuthenticateResponse(BaseModel):
    authenticated: bool
    message: str
    status: str

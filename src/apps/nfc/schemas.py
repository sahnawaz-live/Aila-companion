from typing import Optional

from pydantic import BaseModel, ConfigDict


class NFCTokenResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_id: str
    token_uid: str
    token_type: str
    anti_replay_counter: int
    status: str


class NFCProvisionRequest(BaseModel):
    device_id: str


class NFCProvisionResponse(BaseModel):
    token_uid: str
    diversified_key: str  # Decrypted for device provisioning
    token_type: str
    status: str


class NFCValidateRequest(BaseModel):
    token_uid: str
    counter: int
    signature: Optional[str] = None  # Optional HMAC
    reader_id: Optional[str] = None
    location: Optional[str] = None


class NFCValidateResponse(BaseModel):
    valid: bool
    message: str
    pass_id: Optional[str] = None


class NFCIncrementCounterResponse(BaseModel):
    new_counter: int

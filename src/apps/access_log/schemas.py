from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AccessLogEntry(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    user_id: str
    device_id: str
    pass_id: str
    action: str
    medium: str
    result: str
    location: Optional[str] = None
    failure_reason: Optional[str] = None
    created_at: Optional[datetime] = None


class AccessLogListResponse(BaseModel):
    logs: list[AccessLogEntry]
    total: int


class RecordAccessRequest(BaseModel):
    pass_id: str
    action: str
    medium: str
    result: str
    location: Optional[str] = None
    device_info: Optional[dict] = None
    failure_reason: Optional[str] = None

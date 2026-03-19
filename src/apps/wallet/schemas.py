from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PassResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    pass_type: str
    reference_id: str
    issuer_name: str
    issuer_id: Optional[str] = None
    title: str
    subtitle: Optional[str] = None
    status: str
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    metadata: Optional[dict] = None


class WalletResponse(BaseModel):
    passes: list[PassResponse]
    total: int


class WalletSyncResponse(BaseModel):
    updated: list[PassResponse]
    removed_ids: list[str]
    sync_timestamp: datetime

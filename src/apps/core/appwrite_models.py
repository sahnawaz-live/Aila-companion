from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AppwriteRowMeta(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(alias="$id")
    created_at: Optional[datetime] = Field(default=None, alias="$createdAt")
    updated_at: Optional[datetime] = Field(default=None, alias="$updatedAt")
    database_id: Optional[str] = Field(default=None, alias="$databaseId")
    table_id: Optional[str] = Field(default=None, alias="$tableId")

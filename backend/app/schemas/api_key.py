import uuid
from datetime import datetime

from pydantic import BaseModel


class ApiKeyCreate(BaseModel):
    api_key: str
    api_secret: str
    label: str = "default"
    is_testnet: bool = False


class ApiKeyResponse(BaseModel):
    id: uuid.UUID
    label: str
    masked_key: str
    is_testnet: bool
    is_active: bool
    permissions: dict | None
    last_validated: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}

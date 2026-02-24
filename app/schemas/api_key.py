import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict

class APIKeyCreate(BaseModel):
    name: str = Field(..., max_length=255) # e.g. "Production Key", "Development Key"

class ApiKeyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # lets us build this from a SQLAlchemy APIKey object

    id: uuid.UUID
    key_prefix: str
    name: str
    created_at: datetime
    updated_at: datetime
    is_active: bool
    usage_count: int
    last_used_at: datetime | None
    expires_at: datetime | None


class ApiKeyCreatedResponse(ApiKeyResponse):
    """Only returned ONCE at creation — includes the actual key"""
    api_key: str             # e.g. "sk_live_xT3ab...xyz"
    warning: str = "Store this key securely. It will not be shown again."
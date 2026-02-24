import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict




# Pydantic models for user registration and response
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=8)
    company_name: str | None = Field(None, max_length=100)

    @field_validator("password")
    def validate_password(cls, v: str):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # lets us build this from a SQLAlchemy User object
   
    id: uuid.UUID
    email: EmailStr
    full_name: str
    company_name: str | None
    is_active: bool
    email_verified: bool
    created_at: datetime

class UserLogin(BaseModel):
    email: EmailStr
    password: str
import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict

class AnalysisUpload(BaseModel):
    """Schema for uploading a new WhatsApp chat export file"""
    file_name: str = Field(..., max_length=255)  # e.g. "WhatsApp Chat with John Doe.txt"
    file_content: bytes  # The actual file content as bytes
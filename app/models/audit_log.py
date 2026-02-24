import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)


    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(50), nullable=False) # What they did — e.g. "upload_file", "view_analysis", "create_api_key"
      # What type of thing they acted on — e.g. "analysis", "api_key", "user"
    resource_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    resource_id: Mapped[str | None] = mapped_column(String(255), nullable=True) # The specific thing they acted on — e.g. the analysis ID, API key ID, or user ID

     # Where the request came from
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)   # 45 covers IPv6
    user_agent: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Did it work?
    status: Mapped[str] = mapped_column(String(20), default="success", nullable=False)
    # "success" or "failure"
    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # only set when status = "failure"

    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

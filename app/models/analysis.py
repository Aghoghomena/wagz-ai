import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    api_key_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("api_keys.id"), nullable=True, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Analysis details
    satisfaction_score: Mapped[int | None] = mapped_column(Integer, nullable=True)  # e.g. 1-5
    satisfaction_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)  # e.g. 0.85 how sure the model is about the satisfaction score
    satisfaction_sentiment: Mapped[str | None] = mapped_column(String(20), nullable=True)  # e.g. "positive", "neutral", "negative"
    reasoning: Mapped[str | None] = mapped_column(String(255), nullable=True)  # e.g. "Customer expressed satisfaction with the product quality."

    #Churn prediction details
    churn_risk_level: Mapped[str | None] = mapped_column(String(20), nullable=True)  # e.g. "low", "medium", "high" risk of lossing the customer
    churn_reasoning: Mapped[str | None] = mapped_column(String(255), nullable=True)  # e.g. "Customer mentioned considering switching to a competitor."
    churn_probability: Mapped[float | None] = mapped_column(Float, nullable=True) # e.g. 0.75 how sure the model is about the churn prediction
    churn_signals: Mapped[list | None] = mapped_column(JSON, nullable=True) # e.g. ["negative_sentiment", "mention_of_competitor", "decreased_engagement"] the specific signals that contributed to the churn prediction

    #Recommended actions
    action_priority: Mapped[str | None] = mapped_column(String(20), nullable=True)  # e.g. "low", "medium", "high"
    action_category: Mapped[str | None] = mapped_column(String(50), nullable=True)  # e.g. "customer_support", "product_improvement"
    recommended_actions: Mapped[list | None] = mapped_column(JSON, nullable=True) # e.g. [{"action": "offer_discount", "reason": "Customer expressed dissatisfaction with pricing.", "confidence": 0.8}, {"action": "personalized_outreach", "reason": "Customer mentioned considering switching to a competitor.", "confidence": 0.75}]

    # Metadata
    processing_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model_version: Mapped[str] = mapped_column(String(50), default="hybrid_ml_rules_v1") # e.g. "hybrid_ml_rules_v1"

    # Soft delete — we mark deleted_at instead of actually deleting
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    #File Info
    original_file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    stored_file_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)

    #Job status
    # pending   → file uploaded, waiting to be processed
    # processing → analysis is running right now
    # completed  → results are ready
    # failed     → something went wrong
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    error_message: Mapped[str | None] = mapped_column(String(255), nullable=True)  # If status is "failed", we can store a brief error message here for debugging and user feedback.


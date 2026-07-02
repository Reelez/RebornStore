"""Webhook event dedup table for payment gateway idempotency."""
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class WebhookEvent(Base):
    """Records processed gateway webhook event IDs to prevent double-processing."""

    __tablename__ = "webhook_events"

    provider_event_id: Mapped[str] = mapped_column(String, primary_key=True)
    processed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

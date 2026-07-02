"""Seller profile model: per-seller commission override and payout configuration."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.models.payout import PayoutMethod


class SellerProfile(Base):
    __tablename__ = "seller_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    commission_rate: Mapped[float | None] = mapped_column(Numeric(4, 2), nullable=True)
    payout_method: Mapped[PayoutMethod | None] = mapped_column(Enum(PayoutMethod, name="payout_method"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

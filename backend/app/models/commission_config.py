"""Global commission configuration and per-seller launch incentive tracking."""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class CommissionConfig(Base):
    """Single-row, admin-editable global commission configuration."""

    __tablename__ = "commission_config"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flat_pct: Mapped[float] = mapped_column(Numeric(4, 2), nullable=False, default=10.00)
    fixed_fee: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0.25)
    min_floor: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    incentive_months: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SellerIncentive(Base):
    """Per-seller launch incentive (0% commission) cohort timer."""

    __tablename__ = "seller_incentive"

    seller_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

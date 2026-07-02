"""Seller ledger and balance models (append-only ledger pattern)."""
import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class LedgerEntryState(str, enum.Enum):
    PENDING = "pending"
    AVAILABLE = "available"
    PAID = "paid"


class LedgerEntryType(str, enum.Enum):
    CREDIT = "credit"
    EARN = "earn"
    RELEASE = "release"
    PAYOUT = "payout"
    REVERSAL = "reversal"
    CLAWBACK = "clawback"


class SellerLedgerEntry(Base):
    """Append-only ledger of seller fund movements. No UPDATE/DELETE."""

    __tablename__ = "seller_ledger_entries"
    __table_args__ = (
        UniqueConstraint("idempotency_key", name="uq_seller_ledger_entries_idempotency_key"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    seller_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    order_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True, index=True)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    state: Mapped[LedgerEntryState] = mapped_column(Enum(LedgerEntryState, name="ledger_entry_state"), nullable=False)
    entry_type: Mapped[LedgerEntryType] = mapped_column(Enum(LedgerEntryType, name="ledger_entry_type"), nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SellerBalance(Base):
    """Derived snapshot of seller balances per state (perf/cache)."""

    __tablename__ = "seller_balances"

    seller_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    pending: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    available: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    paid: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

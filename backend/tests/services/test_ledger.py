"""Unit tests for the ledger service (fund-ledger & refund-commission specs)."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import JSON
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.db import Base
from app.models.order import Order, OrderStatus, PaymentMethod
from app.models.seller_balance import (
    LedgerEntryState,
    LedgerEntryType,
    SellerBalance,
    SellerLedgerEntry,
)
from app.models.user import User, UserRole
from app.services.ledger import (
    credit_pending,
    mark_earned,
    refresh_seller_balance,
    reverse_entry,
    sweep_holds,
)


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite://", future=True)
    Order.__table__.c.shipping_address.type = JSON()
    tables = [
        User.__table__,
        Order.__table__,
        SellerLedgerEntry.__table__,
        SellerBalance.__table__,
    ]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=tables))

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    await engine.dispose()


async def make_seller(session: AsyncSession) -> uuid.UUID:
    seller = User(email=f"{uuid.uuid4()}@example.com", password_hash="x", role=UserRole.SELLER)
    session.add(seller)
    await session.flush()
    return seller.id


async def make_buyer(session: AsyncSession) -> uuid.UUID:
    buyer = User(email=f"{uuid.uuid4()}@example.com", password_hash="x", role=UserRole.BUYER)
    session.add(buyer)
    await session.flush()
    return buyer.id


async def make_order(
    session: AsyncSession,
    seller_id: uuid.UUID,
    buyer_id: uuid.UUID,
    total_amount: Decimal = Decimal("20.00"),
    platform_fee: Decimal = Decimal("2.25"),
) -> Order:
    order = Order(
        buyer_id=buyer_id,
        seller_id=seller_id,
        status=OrderStatus.PAID,
        total_amount=total_amount,
        platform_fee=platform_fee,
        seller_amount=total_amount - platform_fee,
        payment_method=PaymentMethod.STRIPE,
    )
    session.add(order)
    await session.flush()
    return order


async def sum_entries(session: AsyncSession, seller_id: uuid.UUID, state=None) -> Decimal:
    from sqlalchemy import select

    stmt = select(SellerLedgerEntry).where(SellerLedgerEntry.seller_id == seller_id)
    if state is not None:
        stmt = stmt.where(SellerLedgerEntry.state == state)
    result = await session.execute(stmt)
    total = Decimal("0")
    for entry in result.scalars().all():
        total += Decimal(str(entry.amount))
    return total


# ---------------------------------------------------------------------------
# fund-ledger: Seller Balance States / credit_pending
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_credit_pending_adds_pending_balance(session: AsyncSession):
    """Scenario: Funds enter pending at capture."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)

    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("17.75")
    assert balance.available == Decimal("0")
    assert balance.paid == Decimal("0")


@pytest.mark.asyncio
async def test_credit_pending_idempotent_on_duplicate_key(session: AsyncSession):
    """Duplicate webhook events (same idempotency_key) must not double-credit."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)

    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("17.75")


# ---------------------------------------------------------------------------
# fund-ledger: Earning Commission at Delivery / mark_earned
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_mark_earned_sets_available_at_7_days_out(session: AsyncSession):
    """Scenario: Commission earned on delivery confirmation / Hold period starts at delivery."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)

    assert order.available_at is not None
    assert order.available_at - now == timedelta(days=7)


@pytest.mark.asyncio
async def test_mark_earned_is_idempotent(session: AsyncSession):
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)
    first_available_at = order.available_at

    # Second call (e.g. duplicate event) must not shift the hold timer.
    result = await mark_earned(session, order, now=now + timedelta(hours=1))
    assert result is None
    assert order.available_at == first_available_at


# ---------------------------------------------------------------------------
# fund-ledger: 7-Day Hold / sweep_holds
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_sweep_auto_releases_after_hold_expiry(session: AsyncSession):
    """Scenario: Auto-release after hold with no dispute."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now - timedelta(days=8))

    released = await sweep_holds(session, now=now)
    assert len(released) == 2

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("0")
    assert balance.available == Decimal("17.75")


@pytest.mark.asyncio
async def test_sweep_does_not_release_before_hold_expiry(session: AsyncSession):
    """Scenario: Hold period starts at delivery (not yet expired)."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)  # available_at = now + 7d

    released = await sweep_holds(session, now=now)
    assert released == []

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("17.75")
    assert balance.available == Decimal("0")


@pytest.mark.asyncio
async def test_sweep_extended_by_open_dispute(session: AsyncSession):
    """Scenario: Hold extended by open dispute."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now - timedelta(days=8))

    released = await sweep_holds(session, now=now, has_open_dispute=lambda o: True)
    assert released == []

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("17.75")
    assert balance.available == Decimal("0")


@pytest.mark.asyncio
async def test_sweep_is_idempotent_on_resweep(session: AsyncSession):
    """A periodic re-sweep should not double-release the same order."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now - timedelta(days=8))

    await sweep_holds(session, now=now)
    second = await sweep_holds(session, now=now)
    assert second == []

    balance = await session.get(SellerBalance, seller_id)
    assert balance.available == Decimal("17.75")


# ---------------------------------------------------------------------------
# fund-ledger: Available-to-Paid (snapshot consistency) + Append-only audit
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_balance_equals_sum_of_entries_invariant(session: AsyncSession):
    """Invariant: balance == sum of entries per state, after a full
    credit -> earn -> sweep sequence."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now - timedelta(days=8))
    await sweep_holds(session, now=now)

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == await sum_entries(session, seller_id, LedgerEntryState.PENDING)
    assert balance.available == await sum_entries(session, seller_id, LedgerEntryState.AVAILABLE)
    assert balance.paid == await sum_entries(session, seller_id, LedgerEntryState.PAID)


@pytest.mark.asyncio
async def test_reversal_creates_corrective_entry_original_unchanged(session: AsyncSession):
    """Scenario: Reversal creates corrective entry (append-only audit trail)."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    original = await credit_pending(
        session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1"
    )
    original_amount = original.amount

    await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="refund_1")

    refreshed_original = await session.get(SellerLedgerEntry, original.id)
    assert refreshed_original.amount == original_amount


# ---------------------------------------------------------------------------
# refund-commission: Window A — Full Refund Before Delivery
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_refund_before_delivery_zeroes_commission_and_pending(session: AsyncSession):
    """Scenario: Refund before delivery."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id, total_amount=Decimal("20.00"), platform_fee=Decimal("2.25"))
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="refund_1")

    assert order.platform_fee == Decimal("0")
    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("0")


@pytest.mark.asyncio
async def test_refund_before_delivery_idempotent(session: AsyncSession):
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id)
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="refund_1")
    await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="refund_1")

    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("0")


# ---------------------------------------------------------------------------
# refund-commission: Window B — Refund After Delivery Within Hold
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_refund_within_hold_full_clawback(session: AsyncSession):
    """Scenario: Refund within hold window (full)."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id, total_amount=Decimal("20.00"), platform_fee=Decimal("2.25"))
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)  # still within hold

    await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="refund_1")

    assert order.platform_fee == Decimal("0")
    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("0")


@pytest.mark.asyncio
async def test_partial_refund_within_hold_prorates_50_pct(session: AsyncSession):
    """Scenario: Partial refund within hold (50%)."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id, total_amount=Decimal("20.00"), platform_fee=Decimal("2.25"))
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)

    await reverse_entry(session, order, pct=Decimal("0.5"), idempotency_key="refund_1")

    assert order.platform_fee == Decimal("1.12")  # 2.25 * 0.5 = 1.125 -> banker's rounding to 1.12
    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == Decimal("8.87")  # 17.75 * 0.5 = 8.875 -> banker's rounding to 8.87


@pytest.mark.asyncio
async def test_partial_refund_appends_corrective_entries_originals_retained(session: AsyncSession):
    """Scenario: Ledger remains balanced post-reversal — original entries
    remain visible alongside corrective entries."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id, total_amount=Decimal("20.00"), platform_fee=Decimal("2.25"))
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now)
    await reverse_entry(session, order, pct=Decimal("0.5"), idempotency_key="refund_1")

    from sqlalchemy import select

    result = await session.execute(
        select(SellerLedgerEntry).where(SellerLedgerEntry.seller_id == seller_id)
    )
    entries = result.scalars().all()
    entry_types = [e.entry_type for e in entries]

    assert LedgerEntryType.CREDIT in entry_types
    assert LedgerEntryType.CLAWBACK in entry_types

    # Balance reflects the corrected net position.
    balance = await session.get(SellerBalance, seller_id)
    assert balance.pending == await sum_entries(session, seller_id, LedgerEntryState.PENDING)


# ---------------------------------------------------------------------------
# refund-commission: Window C — Post-Release Dispute
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_post_release_dispute_no_auto_deduct(session: AsyncSession):
    """Scenario: Dispute after release — MUST NOT automatically deduct."""
    seller_id = await make_seller(session)
    buyer_id = await make_buyer(session)
    order = await make_order(session, seller_id, buyer_id, total_amount=Decimal("20.00"), platform_fee=Decimal("2.25"))
    await credit_pending(session, seller_id, order.id, Decimal("17.75"), idempotency_key="pay_1")

    now = datetime.now(timezone.utc)
    await mark_earned(session, order, now=now - timedelta(days=8))
    await sweep_holds(session, now=now)  # funds now available

    result = await reverse_entry(session, order, pct=Decimal("1.0"), idempotency_key="dispute_1")
    assert result == []

    balance = await session.get(SellerBalance, seller_id)
    assert balance.available == Decimal("17.75")
    assert balance.pending == Decimal("0")

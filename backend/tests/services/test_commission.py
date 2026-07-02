"""Unit tests for the commission service (commission-policy spec)."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import JSON
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.db import Base
from app.models.commission_config import CommissionConfig, SellerIncentive
from app.models.order import Order, OrderStatus, PaymentMethod
from app.models.user import User, UserRole
from app.services.commission import (
    apply_min_floor,
    compute_commission,
    compute_flat_commission,
    is_in_incentive_period,
    snapshot_commission,
)


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite://", future=True)
    # SQLite has no native JSONB type; substitute a generic JSON type for
    # this in-memory test schema only.
    Order.__table__.c.shipping_address.type = JSON()
    tables = [
        User.__table__,
        CommissionConfig.__table__,
        SellerIncentive.__table__,
        Order.__table__,
    ]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=tables))

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    await engine.dispose()


def make_config(**overrides) -> CommissionConfig:
    defaults = dict(flat_pct=Decimal("10.00"), fixed_fee=Decimal("0.25"), min_floor=Decimal("0.50"), incentive_months=3)
    defaults.update(overrides)
    return CommissionConfig(**defaults)


async def make_seller(session: AsyncSession) -> uuid.UUID:
    seller = User(email=f"{uuid.uuid4()}@example.com", password_hash="x", role=UserRole.SELLER)
    session.add(seller)
    await session.flush()
    return seller.id


# ---------------------------------------------------------------------------
# Requirement: Standard Flat Commission Rate
# ---------------------------------------------------------------------------

def test_standard_sale_commission():
    """Scenario: Standard sale commission -> 10% x $20 + $0.25 = $2.25."""
    config = make_config()
    commission = compute_flat_commission(Decimal("20.00"), config)
    assert commission == Decimal("2.25")


@pytest.mark.asyncio
async def test_compute_commission_past_incentive_uses_standard_rate(session: AsyncSession):
    """GIVEN a seller past their launch incentive period
    WHEN an order is captured with sale price $20.00
    THEN the system computes commission as $2.25.
    """
    config = make_config()
    seller_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=120)
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    commission = await compute_commission(session, seller_id, Decimal("20.00"), config)
    assert commission == Decimal("2.25")


# ---------------------------------------------------------------------------
# Requirement: Minimum Commission Floor
# ---------------------------------------------------------------------------

def test_low_price_order_hits_floor():
    """Scenario: Low-price order hits floor."""
    config = make_config(min_floor=Decimal("0.50"))
    # 10% x $1.00 + $0.25 = $0.35, below the $0.50 floor.
    flat = compute_flat_commission(Decimal("1.00"), config)
    assert flat == Decimal("0.35")

    commission = apply_min_floor(flat, config)
    assert commission == Decimal("0.50")


def test_floor_not_triggered_on_normal_orders():
    """Scenario: Floor not triggered on normal orders."""
    config = make_config(min_floor=Decimal("0.50"))
    flat = compute_flat_commission(Decimal("20.00"), config)
    assert flat == Decimal("2.25")

    commission = apply_min_floor(flat, config)
    assert commission == Decimal("2.25")


@pytest.mark.asyncio
async def test_compute_commission_applies_floor_for_past_incentive_seller(session: AsyncSession):
    """End-to-end: a low-price order for a seller past incentive hits the floor."""
    config = make_config(min_floor=Decimal("0.50"))
    seller_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=120)
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    commission = await compute_commission(session, seller_id, Decimal("1.00"), config)
    assert commission == Decimal("0.50")


# ---------------------------------------------------------------------------
# Requirement: Launch Incentive (0% Commission Period)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_first_sale_starts_incentive_timer_and_applies_zero_commission(session: AsyncSession):
    """Scenario: First sale starts incentive timer.

    GIVEN a seller has never had a prior sale
    WHEN their first order is captured
    THEN the system records the incentive start date as that capture date
    AND applies 0% commission to this order.
    """
    config = make_config()
    seller_id = await make_seller(session)
    now = datetime.now(timezone.utc)

    commission = await compute_commission(session, seller_id, Decimal("20.00"), config, now=now)

    assert commission == Decimal("0")

    incentive = await session.get(SellerIncentive, seller_id)
    assert incentive is not None
    started_at = incentive.started_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    assert started_at == now


@pytest.mark.asyncio
async def test_order_within_incentive_window_applies_zero_commission(session: AsyncSession):
    """Scenario: Order within incentive window."""
    config = make_config()
    seller_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=30)
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    commission = await compute_commission(session, seller_id, Decimal("20.00"), config)
    assert commission == Decimal("0")


@pytest.mark.asyncio
async def test_order_after_incentive_expiry_switches_directly_to_standard_rate(session: AsyncSession):
    """Scenario: Order after incentive expiry switches directly to standard rate.

    No intermediate/tiered rate is applied — straight from 0% to 10% + $0.25.
    """
    config = make_config()
    seller_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=95)  # > 3 months
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    commission = await compute_commission(session, seller_id, Decimal("20.00"), config)
    assert commission == Decimal("2.25")


@pytest.mark.asyncio
async def test_incentive_boundary_exactly_three_months(session: AsyncSession):
    """Boundary case: exactly 3 months from start date is still within the
    incentive window (expiry is exclusive: now < expiry)."""
    config = make_config()
    seller_id = await make_seller(session)

    now = datetime(2026, 6, 13, tzinfo=timezone.utc)
    started_at = datetime(2026, 3, 13, tzinfo=timezone.utc)  # exactly 3 months before `now`
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    # At exactly the expiry instant, the incentive has ended.
    in_incentive = await is_in_incentive_period(session, seller_id, config, now=now)
    assert in_incentive is False

    # One second before expiry, still within the incentive window.
    in_incentive_before = await is_in_incentive_period(
        session, seller_id, config, now=now - timedelta(seconds=1)
    )
    assert in_incentive_before is True


# ---------------------------------------------------------------------------
# Requirement: Commission Snapshot at Capture
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_commission_snapshotted_at_capture(session: AsyncSession):
    """Scenario: Commission snapshotted at capture.

    GIVEN a payment is successfully captured for an order
    WHEN the system finalizes the capture
    THEN it persists the computed commission value on `orders.platform_fee`.
    """
    config = make_config()
    seller_id = await make_seller(session)
    buyer_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=120)
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    order = Order(
        buyer_id=buyer_id,
        seller_id=seller_id,
        status=OrderStatus.PAID,
        total_amount=Decimal("20.00"),
        payment_method=PaymentMethod.STRIPE,
    )
    session.add(order)
    await session.flush()

    await snapshot_commission(session, order, config)

    assert order.platform_fee == Decimal("2.25")
    assert order.seller_amount == Decimal("17.75")


@pytest.mark.asyncio
async def test_commission_snapshot_zero_during_incentive(session: AsyncSession):
    """Scenario: Gateway fee absorbed during 0% incentive — verifies the
    snapshot path applies 0% commission and the seller gets the full price.
    """
    config = make_config()
    seller_id = await make_seller(session)
    buyer_id = await make_seller(session)

    order = Order(
        buyer_id=buyer_id,
        seller_id=seller_id,
        status=OrderStatus.PAID,
        total_amount=Decimal("20.00"),
        payment_method=PaymentMethod.STRIPE,
    )
    session.add(order)
    await session.flush()

    await snapshot_commission(session, order, config)

    assert order.platform_fee == Decimal("0")
    assert order.seller_amount == Decimal("20.00")


# ---------------------------------------------------------------------------
# Requirement: Per-Seller Override Hook (Reserved)
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_no_override_present_uses_global_standard_rate(session: AsyncSession):
    """Scenario: No override present.

    GIVEN a seller profile has no commission rate override set
    WHEN commission is computed for that seller's order
    THEN the system uses the global standard flat rate (subject to
    incentive rules).

    The commission service operates purely on `CommissionConfig` (the
    global default); no per-seller override is read in the standard flow,
    so the result matches the global flat rate once the seller is past
    incentive.
    """
    config = make_config()
    seller_id = await make_seller(session)

    started_at = datetime.now(timezone.utc) - timedelta(days=120)
    session.add(SellerIncentive(seller_id=seller_id, started_at=started_at))
    await session.flush()

    commission = await compute_commission(session, seller_id, Decimal("20.00"), config)
    assert commission == Decimal("2.25")

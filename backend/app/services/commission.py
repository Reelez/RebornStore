"""Commission computation service.

Implements the commission-policy spec:
- Standard flat rate: 10% + $0.25 fixed (configurable via CommissionConfig)
- Minimum commission floor enforcement
- Launch incentive: 0% commission for a seller's first 3 months from their
  first sale, then a direct switch to the standard flat rate (no tiers)
- Snapshot computation at payment capture time, persisted to
  `orders.platform_fee` / `orders.seller_amount`
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.commission_config import CommissionConfig, SellerIncentive
from app.models.order import Order


def compute_flat_commission(price: Decimal, config: CommissionConfig) -> Decimal:
    """Compute the standard flat commission: flat_pct% of price + fixed_fee.

    Does not apply the minimum floor or incentive — pure flat-rate math.
    """
    flat_pct = Decimal(str(config.flat_pct))
    fixed_fee = Decimal(str(config.fixed_fee))
    price = Decimal(str(price))
    return (flat_pct / Decimal("100") * price) + fixed_fee


def apply_min_floor(commission: Decimal, config: CommissionConfig) -> Decimal:
    """Apply the configured minimum commission floor.

    If the computed commission is below `min_floor`, return `min_floor`;
    otherwise return the commission unchanged.
    """
    min_floor = Decimal(str(config.min_floor))
    if commission < min_floor:
        return min_floor
    return commission


async def is_in_incentive_period(
    session: AsyncSession,
    seller_id: uuid.UUID,
    config: CommissionConfig,
    now: datetime | None = None,
) -> bool:
    """Return True if the seller is within their 0% launch incentive window.

    The incentive window is `config.incentive_months` from the seller's
    `SellerIncentive.started_at` (first sale date). If no `SellerIncentive`
    row exists, the seller is considered within the incentive window (this
    is their first sale — caller is responsible for creating the row).
    """
    now = now or datetime.now(timezone.utc)

    incentive = await session.get(SellerIncentive, seller_id)
    if incentive is None:
        return True

    started_at = incentive.started_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)

    expiry = _add_months(started_at, config.incentive_months)
    return now < expiry


def _add_months(dt: datetime, months: int) -> datetime:
    """Add a number of months to a datetime, handling year rollover."""
    month_index = dt.month - 1 + months
    year = dt.year + month_index // 12
    month = month_index % 12 + 1
    day = dt.day
    # Clamp day to the last valid day of the target month.
    while True:
        try:
            return dt.replace(year=year, month=month, day=day)
        except ValueError:
            day -= 1


async def ensure_incentive_started(
    session: AsyncSession,
    seller_id: uuid.UUID,
    now: datetime | None = None,
) -> SellerIncentive:
    """Ensure a `SellerIncentive` row exists for the seller, creating it on
    first sale with `started_at = now`.

    Returns the (possibly newly created) `SellerIncentive` row.
    """
    now = now or datetime.now(timezone.utc)

    incentive = await session.get(SellerIncentive, seller_id)
    if incentive is None:
        incentive = SellerIncentive(seller_id=seller_id, started_at=now)
        session.add(incentive)
        await session.flush()
    return incentive


async def compute_commission(
    session: AsyncSession,
    seller_id: uuid.UUID,
    price: Decimal,
    config: CommissionConfig,
    now: datetime | None = None,
) -> Decimal:
    """Compute the commission for a sale by `seller_id` at `price`.

    Applies, in order:
    1. Launch incentive check (0% if within the incentive window; the
       incentive timer is started on the seller's first sale).
    2. Standard flat-rate computation (flat_pct% + fixed_fee).
    3. Minimum commission floor (only when NOT in the incentive period).
    """
    now = now or datetime.now(timezone.utc)
    price = Decimal(str(price))

    in_incentive = await is_in_incentive_period(session, seller_id, config, now)

    # First sale (no SellerIncentive row yet): start the timer now.
    await ensure_incentive_started(session, seller_id, now)

    if in_incentive:
        return Decimal("0")

    commission = compute_flat_commission(price, config)
    commission = apply_min_floor(commission, config)
    return commission


async def snapshot_commission(
    session: AsyncSession,
    order: Order,
    config: CommissionConfig,
    now: datetime | None = None,
) -> Order:
    """Compute and persist the commission snapshot on `order` at payment
    capture time.

    Sets `order.platform_fee` and `order.seller_amount = total_amount -
    platform_fee`. This value is immutable thereafter except via explicit
    refund/reversal adjustments (out of scope for this service).
    """
    price = Decimal(str(order.total_amount))

    commission = await compute_commission(session, order.seller_id, price, config, now)

    order.platform_fee = commission
    order.seller_amount = price - commission
    return order

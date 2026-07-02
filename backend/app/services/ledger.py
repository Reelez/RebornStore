"""Seller fund ledger service (fund-ledger & refund-commission specs).

Implements the append-only ledger as the source of truth for seller
balances. `SellerBalance` is a derived snapshot, recomputed from
`SellerLedgerEntry` rows via `refresh_seller_balance`.

Invariant: ledger entries are never updated or deleted. Reversals are
recorded as new corrective entries (positive or negative amounts) that
leave prior entries untouched.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderStatus
from app.models.seller_balance import (
    LedgerEntryState,
    LedgerEntryType,
    SellerBalance,
    SellerLedgerEntry,
)

HOLD_PERIOD = timedelta(days=7)


async def _get_by_idempotency_key(
    session: AsyncSession, idempotency_key: str | None
) -> SellerLedgerEntry | None:
    if idempotency_key is None:
        return None
    result = await session.execute(
        select(SellerLedgerEntry).where(SellerLedgerEntry.idempotency_key == idempotency_key)
    )
    return result.scalar_one_or_none()


async def refresh_seller_balance(session: AsyncSession, seller_id: uuid.UUID) -> SellerBalance:
    """Recompute the `seller_balances` snapshot for `seller_id` from the
    append-only ledger: `SUM(amount) GROUP BY state`.

    This is the only place `SellerBalance` rows are written, and it always
    derives the values from `seller_ledger_entries` — never from a running
    counter — preserving the append-only invariant.
    """
    result = await session.execute(
        select(SellerLedgerEntry).where(SellerLedgerEntry.seller_id == seller_id)
    )
    entries = result.scalars().all()

    totals = {
        LedgerEntryState.PENDING: Decimal("0"),
        LedgerEntryState.AVAILABLE: Decimal("0"),
        LedgerEntryState.PAID: Decimal("0"),
    }
    for entry in entries:
        totals[entry.state] += Decimal(str(entry.amount))

    balance = await session.get(SellerBalance, seller_id)
    if balance is None:
        balance = SellerBalance(seller_id=seller_id)
        session.add(balance)

    balance.pending = totals[LedgerEntryState.PENDING]
    balance.available = totals[LedgerEntryState.AVAILABLE]
    balance.paid = totals[LedgerEntryState.PAID]

    await session.flush()
    return balance


async def credit_pending(
    session: AsyncSession,
    seller_id: uuid.UUID,
    order_id: uuid.UUID,
    net_amount: Decimal,
    idempotency_key: str | None = None,
) -> SellerLedgerEntry:
    """Record a `pending` credit for the seller's net amount on payment
    capture (fund-ledger: Funds enter pending at capture).

    Idempotent: if an entry with `idempotency_key` already exists, returns
    it without creating a duplicate.
    """
    existing = await _get_by_idempotency_key(session, idempotency_key)
    if existing is not None:
        return existing

    entry = SellerLedgerEntry(
        seller_id=seller_id,
        order_id=order_id,
        amount=Decimal(str(net_amount)),
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.CREDIT,
        idempotency_key=idempotency_key,
    )
    session.add(entry)
    await session.flush()
    await refresh_seller_balance(session, seller_id)
    return entry


async def mark_earned(
    session: AsyncSession,
    order: Order,
    now: datetime | None = None,
    idempotency_key: str | None = None,
) -> SellerLedgerEntry | None:
    """Mark the snapshotted commission as earned at delivery confirmation
    and start the 7-day hold timer (fund-ledger: Earning Commission at
    Delivery, Hold period starts at delivery).

    Sets `order.available_at = now + 7d` and appends a zero-amount `EARN`
    marker entry (audit trail of the recognition event, does not move
    funds between states).

    Idempotent: if `order.available_at` is already set, this is a no-op
    and returns `None`.
    """
    if order.available_at is not None:
        return None

    now = now or datetime.now(timezone.utc)

    existing = await _get_by_idempotency_key(session, idempotency_key)
    if existing is not None:
        return existing

    order.available_at = now + HOLD_PERIOD

    entry = SellerLedgerEntry(
        seller_id=order.seller_id,
        order_id=order.id,
        amount=Decimal("0"),
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.EARN,
        idempotency_key=idempotency_key,
    )
    session.add(entry)
    await session.flush()
    return entry


async def sweep_holds(
    session: AsyncSession,
    now: datetime | None = None,
    has_open_dispute: callable | None = None,
) -> list[SellerLedgerEntry]:
    """Move `pending` funds to `available` for orders whose 7-day hold has
    expired and which have no open dispute (fund-ledger: Auto-release after
    hold, Hold extended by open dispute).

    `has_open_dispute(order) -> bool` is an optional hook; orders for which
    it returns True are skipped (hold extension). Defaults to "never open".

    For each eligible order, appends a `RELEASE` corrective entry pair:
    a negative `pending` entry and a positive `available` entry, both equal
    to the order's net pending balance, leaving prior entries untouched.
    """
    now = now or datetime.now(timezone.utc)
    has_open_dispute = has_open_dispute or (lambda order: False)

    result = await session.execute(
        select(Order).where(
            Order.available_at.is_not(None),
            Order.available_at <= now,
        )
    )
    orders = result.scalars().all()

    released: list[SellerLedgerEntry] = []
    affected_sellers: set[uuid.UUID] = set()

    for order in orders:
        if has_open_dispute(order):
            continue

        net_pending = await _order_pending_balance(session, order.id)
        if net_pending <= Decimal("0"):
            continue

        release_key = f"release:{order.id}"
        if await _get_by_idempotency_key(session, release_key) is not None:
            continue

        debit = SellerLedgerEntry(
            seller_id=order.seller_id,
            order_id=order.id,
            amount=-net_pending,
            state=LedgerEntryState.PENDING,
            entry_type=LedgerEntryType.RELEASE,
            idempotency_key=f"{release_key}:pending",
        )
        credit = SellerLedgerEntry(
            seller_id=order.seller_id,
            order_id=order.id,
            amount=net_pending,
            state=LedgerEntryState.AVAILABLE,
            entry_type=LedgerEntryType.RELEASE,
            idempotency_key=f"{release_key}:available",
        )
        session.add_all([debit, credit])
        released.extend([debit, credit])
        affected_sellers.add(order.seller_id)

    await session.flush()

    for seller_id in affected_sellers:
        await refresh_seller_balance(session, seller_id)

    return released


async def _order_pending_balance(session: AsyncSession, order_id: uuid.UUID) -> Decimal:
    """Sum of `pending`-state ledger entries for a given order."""
    result = await session.execute(
        select(SellerLedgerEntry).where(
            SellerLedgerEntry.order_id == order_id,
            SellerLedgerEntry.state == LedgerEntryState.PENDING,
        )
    )
    entries = result.scalars().all()
    total = Decimal("0")
    for entry in entries:
        total += Decimal(str(entry.amount))
    return total


async def reverse_entry(
    session: AsyncSession,
    order: Order,
    pct: Decimal | float = Decimal("1.0"),
    idempotency_key: str | None = None,
) -> list[SellerLedgerEntry]:
    """Reverse commission and seller net amount for `order` by `pct`
    (refund-commission spec: the three refund/dispute windows).

    Window A — Before delivery (`order.available_at is None`):
        Full reversal (regardless of `pct`): zero out `platform_fee`,
        remove the seller's net amount from `pending`.

    Window B — After delivery, within the 7-day hold
        (`order.available_at` set and in the future, or seller funds still
        `pending`): pro-rata reversal by `pct` — claws back `pct` of the
        seller net amount from `pending` and reverses `pct` of the
        commission via a corrective entry.

    Window C — Post-release (seller funds already `available`/`paid`,
        i.e. hold has expired and a release entry exists): MUST NOT
        auto-deduct. Returns an empty list — caller should flag the order
        for the platform-funded refund pool decision instead.

    All reversals are appended as new `REVERSAL`/`CLAWBACK` entries; no
    existing entry is modified or deleted.
    """
    existing = await _get_by_idempotency_key(session, idempotency_key)
    if existing is not None:
        return [existing]

    pct = Decimal(str(pct))

    released_key = f"release:{order.id}:available"
    already_released = await _get_by_idempotency_key(session, released_key) is not None

    if already_released:
        # Window C: post-release dispute — no automatic clawback.
        return []

    net_pending = await _order_pending_balance(session, order.id)
    if net_pending <= Decimal("0"):
        return []

    if order.available_at is None:
        # Window A: full refund before delivery.
        pct = Decimal("1.0")
        order.platform_fee = Decimal("0")
        order.seller_amount = Decimal("0")
    else:
        # Window B: within-hold (possibly partial) refund.
        order.platform_fee = (Decimal(str(order.platform_fee)) * (Decimal("1") - pct)).quantize(
            Decimal("0.01")
        )

    clawback_amount = (net_pending * pct).quantize(Decimal("0.01"))

    entries: list[SellerLedgerEntry] = []

    clawback = SellerLedgerEntry(
        seller_id=order.seller_id,
        order_id=order.id,
        amount=-clawback_amount,
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.CLAWBACK,
        idempotency_key=idempotency_key,
    )
    session.add(clawback)
    entries.append(clawback)

    # Reversal marker entry (zero-amount audit record of the commission
    # reversal, distinct from the funds clawback above).
    reversal_marker = SellerLedgerEntry(
        seller_id=order.seller_id,
        order_id=order.id,
        amount=Decimal("0"),
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.REVERSAL,
        idempotency_key=f"{idempotency_key}:reversal" if idempotency_key else None,
    )
    session.add(reversal_marker)
    entries.append(reversal_marker)

    await session.flush()
    await refresh_seller_balance(session, order.seller_id)
    return entries

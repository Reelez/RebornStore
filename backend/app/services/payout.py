"""Payout service (payout spec).

Implements the weekly Monday payout batch, manual withdrawal requests, and a
gateway disbursement abstraction (bank transfer / Yappy) with failure
handling that leaves funds in `available` for retry.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.payout import (
    PayoutBatch,
    PayoutBatchItem,
    PayoutBatchStatus,
    PayoutItemStatus,
    PayoutMethod,
    WithdrawalRequest,
    WithdrawalStatus,
)
from app.models.seller_balance import (
    LedgerEntryState,
    LedgerEntryType,
    SellerBalance,
    SellerLedgerEntry,
)
from app.models.seller_profile import SellerProfile
from app.services.ledger import refresh_seller_balance


class DisbursementResult:
    """Result of a gateway disbursement attempt."""

    def __init__(self, success: bool, provider_ref: str | None = None, failure_reason: str | None = None):
        self.success = success
        self.provider_ref = provider_ref
        self.failure_reason = failure_reason


async def disburse(seller_id: uuid.UUID, amount: Decimal, method: PayoutMethod) -> DisbursementResult:
    """Gateway abstraction for routing a disbursement via bank transfer or
    Yappy (payout: Payout Method Selection).

    This is a stub integration point — `payments-integration` change wires
    real Stripe/Yappy disbursement calls. Always succeeds here.
    """
    return DisbursementResult(success=True, provider_ref=f"{method.value}:{uuid.uuid4()}")


async def _seller_available_balance(session: AsyncSession, seller_id: uuid.UUID) -> Decimal:
    balance = await session.get(SellerBalance, seller_id)
    if balance is None:
        return Decimal("0")
    return Decimal(str(balance.available))


async def _seller_payout_method(session: AsyncSession, seller_id: uuid.UUID) -> PayoutMethod:
    profile = await session.get(SellerProfile, seller_id)
    if profile is not None and profile.payout_method is not None:
        return profile.payout_method
    return PayoutMethod.BANK_TRANSFER


async def _move_available_to_paid(
    session: AsyncSession,
    seller_id: uuid.UUID,
    order_id: uuid.UUID | None,
    amount: Decimal,
    idempotency_key: str,
) -> None:
    """Append corrective entries moving `amount` from `available` to `paid`."""
    debit = SellerLedgerEntry(
        seller_id=seller_id,
        order_id=order_id,
        amount=-amount,
        state=LedgerEntryState.AVAILABLE,
        entry_type=LedgerEntryType.PAYOUT,
        idempotency_key=f"{idempotency_key}:available",
    )
    credit = SellerLedgerEntry(
        seller_id=seller_id,
        order_id=order_id,
        amount=amount,
        state=LedgerEntryState.PAID,
        entry_type=LedgerEntryType.PAYOUT,
        idempotency_key=f"{idempotency_key}:paid",
    )
    session.add_all([debit, credit])
    await session.flush()
    await refresh_seller_balance(session, seller_id)


async def run_weekly_batch(session: AsyncSession, run_date: date | None = None) -> PayoutBatch:
    """Run the weekly Monday payout batch (payout: Weekly Payout Batch).

    For every seller with a positive `available` balance, creates a
    `PayoutBatchItem`, attempts disbursement via the seller's configured
    method, and on success moves the disbursed amount to `paid`. Sellers
    with zero `available` balance are skipped. On disbursement failure,
    funds remain `available` and the item is flagged (status=failed) for
    retry/manual review.
    """
    run_date = run_date or datetime.now(timezone.utc).date()

    batch = PayoutBatch(run_date=run_date, status=PayoutBatchStatus.RUNNING, total=Decimal("0"))
    session.add(batch)
    await session.flush()

    result = await session.execute(select(SellerBalance).where(SellerBalance.available > 0))
    balances = result.scalars().all()

    total = Decimal("0")

    for balance in balances:
        amount = Decimal(str(balance.available))
        if amount <= Decimal("0"):
            continue

        seller_id = balance.seller_id
        method = await _seller_payout_method(session, seller_id)

        item = PayoutBatchItem(
            batch_id=batch.id,
            seller_id=seller_id,
            amount=amount,
            method=method,
            status=PayoutItemStatus.PENDING,
        )
        session.add(item)
        await session.flush()

        disbursement = await disburse(seller_id, amount, method)

        if disbursement.success:
            item.status = PayoutItemStatus.PAID
            item.provider_ref = disbursement.provider_ref
            await _move_available_to_paid(
                session, seller_id, None, amount, idempotency_key=f"payout_item:{item.id}"
            )
            total += amount
        else:
            # Disbursement failed: funds remain `available`; flag for retry.
            item.status = PayoutItemStatus.FAILED
            item.failure_reason = disbursement.failure_reason or "disbursement_failed"

        await session.flush()

    batch.total = total
    batch.status = PayoutBatchStatus.COMPLETED
    await session.flush()
    return batch


async def request_withdrawal(
    session: AsyncSession, seller_id: uuid.UUID, amount: Decimal
) -> WithdrawalRequest:
    """Handle a manual withdrawal request (payout: Manual Withdrawal).

    Validates `amount <= available`; rejects without modifying the ledger
    if the requested amount exceeds the seller's available balance
    (payout: Withdrawal exceeds available balance).

    On success, disburses via the seller's configured method and moves the
    requested amount from `available` to `paid`. On disbursement failure,
    funds remain `available` and the request is marked `failed`.
    """
    amount = Decimal(str(amount))
    available = await _seller_available_balance(session, seller_id)

    if amount <= Decimal("0") or amount > available:
        request = WithdrawalRequest(
            seller_id=seller_id,
            amount=amount,
            status=WithdrawalStatus.REJECTED,
        )
        session.add(request)
        await session.flush()
        return request

    request = WithdrawalRequest(
        seller_id=seller_id,
        amount=amount,
        status=WithdrawalStatus.REQUESTED,
    )
    session.add(request)
    await session.flush()

    method = await _seller_payout_method(session, seller_id)
    disbursement = await disburse(seller_id, amount, method)

    if disbursement.success:
        await _move_available_to_paid(
            session, seller_id, None, amount, idempotency_key=f"withdrawal:{request.id}"
        )
        request.status = WithdrawalStatus.PAID
    else:
        request.status = WithdrawalStatus.FAILED

    await session.flush()
    return request

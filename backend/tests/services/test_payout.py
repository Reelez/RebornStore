"""Unit tests for the payout service (payout spec)."""
import uuid
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import JSON
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.db import Base
from app.models.order import Order
from app.models.payout import (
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
from app.models.user import User, UserRole
from app.services import payout as payout_service
from app.services.payout import request_withdrawal, run_weekly_batch


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite://", future=True)
    Order.__table__.c.shipping_address.type = JSON()
    tables = [
        User.__table__,
        Order.__table__,
        SellerLedgerEntry.__table__,
        SellerBalance.__table__,
        SellerProfile.__table__,
        payout_service.PayoutBatch.__table__,
        PayoutBatchItem.__table__,
        WithdrawalRequest.__table__,
    ]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=tables))

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    await engine.dispose()


async def make_seller(session: AsyncSession, payout_method: PayoutMethod | None = None) -> uuid.UUID:
    seller = User(email=f"{uuid.uuid4()}@example.com", password_hash="x", role=UserRole.SELLER)
    session.add(seller)
    await session.flush()

    if payout_method is not None:
        profile = SellerProfile(user_id=seller.id, payout_method=payout_method)
        session.add(profile)
        await session.flush()

    return seller.id


async def set_available_balance(session: AsyncSession, seller_id: uuid.UUID, amount: Decimal) -> None:
    entry = SellerLedgerEntry(
        seller_id=seller_id,
        order_id=None,
        amount=amount,
        state=LedgerEntryState.AVAILABLE,
        entry_type=LedgerEntryType.RELEASE,
        idempotency_key=f"seed:{uuid.uuid4()}",
    )
    session.add(entry)
    await session.flush()
    from app.services.ledger import refresh_seller_balance

    await refresh_seller_balance(session, seller_id)


async def get_balance(session: AsyncSession, seller_id: uuid.UUID) -> SellerBalance:
    return await session.get(SellerBalance, seller_id)


# ---------------------------------------------------------------------------
# payout: Weekly Payout Batch
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_seller_included_in_weekly_batch(session: AsyncSession):
    """Scenario: Seller included in weekly batch."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("17.75"))

    batch = await run_weekly_batch(session)

    assert batch.status == PayoutBatchStatus.COMPLETED
    assert batch.total == Decimal("17.75")

    balance = await get_balance(session, seller_id)
    assert balance.available == Decimal("0")
    assert balance.paid == Decimal("17.75")


@pytest.mark.asyncio
async def test_seller_with_zero_balance_skipped(session: AsyncSession):
    """Scenario: Seller with zero available balance skipped."""
    seller_id = await make_seller(session)
    # No balance row created -> available == 0, not eligible.

    batch = await run_weekly_batch(session)

    assert batch.total == Decimal("0")

    from sqlalchemy import select

    result = await session.execute(select(PayoutBatchItem).where(PayoutBatchItem.seller_id == seller_id))
    assert result.scalar_one_or_none() is None


# ---------------------------------------------------------------------------
# payout: Manual Withdrawal
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_manual_withdrawal_request(session: AsyncSession):
    """Scenario: Manual withdrawal request."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("10.00"))

    request = await request_withdrawal(session, seller_id, Decimal("10.00"))

    assert request.status == WithdrawalStatus.PAID

    balance = await get_balance(session, seller_id)
    assert balance.available == Decimal("0")
    assert balance.paid == Decimal("10.00")


@pytest.mark.asyncio
async def test_withdrawal_exceeds_available_balance(session: AsyncSession):
    """Scenario: Withdrawal exceeds available balance."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("5.00"))

    request = await request_withdrawal(session, seller_id, Decimal("10.00"))

    assert request.status == WithdrawalStatus.REJECTED

    balance = await get_balance(session, seller_id)
    assert balance.available == Decimal("5.00")
    assert balance.paid == Decimal("0")


@pytest.mark.asyncio
async def test_manual_withdrawal_partial_amount(session: AsyncSession):
    """Manual withdrawal of less than the full available balance."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("10.00"))

    request = await request_withdrawal(session, seller_id, Decimal("4.00"))

    assert request.status == WithdrawalStatus.PAID

    balance = await get_balance(session, seller_id)
    assert balance.available == Decimal("6.00")
    assert balance.paid == Decimal("4.00")


# ---------------------------------------------------------------------------
# payout: Payout Method Selection
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_payout_via_configured_yappy_method(session: AsyncSession):
    """Scenario: Payout via configured method (Yappy)."""
    seller_id = await make_seller(session, payout_method=PayoutMethod.YAPPY)
    await set_available_balance(session, seller_id, Decimal("12.00"))

    batch = await run_weekly_batch(session)

    from sqlalchemy import select

    result = await session.execute(
        select(PayoutBatchItem).where(PayoutBatchItem.batch_id == batch.id, PayoutBatchItem.seller_id == seller_id)
    )
    item = result.scalar_one()
    assert item.method == PayoutMethod.YAPPY
    assert item.status == PayoutItemStatus.PAID


@pytest.mark.asyncio
async def test_payout_defaults_to_bank_transfer_when_no_method_configured(session: AsyncSession):
    """Sellers without a configured payout method default to bank transfer."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("8.00"))

    batch = await run_weekly_batch(session)

    from sqlalchemy import select

    result = await session.execute(
        select(PayoutBatchItem).where(PayoutBatchItem.batch_id == batch.id, PayoutBatchItem.seller_id == seller_id)
    )
    item = result.scalar_one()
    assert item.method == PayoutMethod.BANK_TRANSFER


# ---------------------------------------------------------------------------
# payout: Failed Disbursement Handling
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_disbursement_failure_retains_available_balance(session: AsyncSession, monkeypatch):
    """Scenario: Disbursement failure retained in available."""
    seller_id = await make_seller(session)
    await set_available_balance(session, seller_id, Decimal("15.00"))

    async def failing_disburse(seller_id, amount, method):
        return payout_service.DisbursementResult(success=False, failure_reason="gateway_timeout")

    monkeypatch.setattr(payout_service, "disburse", failing_disburse)

    batch = await run_weekly_batch(session)

    assert batch.total == Decimal("0")

    balance = await get_balance(session, seller_id)
    assert balance.available == Decimal("15.00")
    assert balance.paid == Decimal("0")

    from sqlalchemy import select

    result = await session.execute(
        select(PayoutBatchItem).where(PayoutBatchItem.batch_id == batch.id, PayoutBatchItem.seller_id == seller_id)
    )
    item = result.scalar_one()
    assert item.status == PayoutItemStatus.FAILED
    assert item.failure_reason == "gateway_timeout"

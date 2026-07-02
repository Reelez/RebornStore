"""Model-level tests for the seller ledger: unique idempotency_key and append-only inserts."""
import uuid

import pytest
import pytest_asyncio
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.db import Base
from app.models.seller_balance import LedgerEntryState, LedgerEntryType, SellerLedgerEntry
from app.models.user import User, UserRole


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite://", future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    await engine.dispose()


@pytest.mark.asyncio
async def test_ledger_entry_idempotency_key_unique(session: AsyncSession):
    seller = User(email="seller@example.com", password_hash="x", role=UserRole.SELLER)
    session.add(seller)
    await session.flush()

    key = str(uuid.uuid4())
    entry1 = SellerLedgerEntry(
        seller_id=seller.id,
        order_id=None,
        amount=17.75,
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.CREDIT,
        idempotency_key=key,
    )
    session.add(entry1)
    await session.flush()

    entry2 = SellerLedgerEntry(
        seller_id=seller.id,
        order_id=None,
        amount=17.75,
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.CREDIT,
        idempotency_key=key,
    )
    session.add(entry2)

    with pytest.raises(IntegrityError):
        await session.flush()


@pytest.mark.asyncio
async def test_reversal_is_appended_not_overwritten(session: AsyncSession):
    """Append-only: a reversal must be a new row, original entry remains."""
    seller = User(email="seller2@example.com", password_hash="x", role=UserRole.SELLER)
    session.add(seller)
    await session.flush()

    credit = SellerLedgerEntry(
        seller_id=seller.id,
        order_id=None,
        amount=17.75,
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.CREDIT,
        idempotency_key=str(uuid.uuid4()),
    )
    session.add(credit)
    await session.flush()

    reversal = SellerLedgerEntry(
        seller_id=seller.id,
        order_id=None,
        amount=-17.75,
        state=LedgerEntryState.PENDING,
        entry_type=LedgerEntryType.REVERSAL,
        idempotency_key=str(uuid.uuid4()),
    )
    session.add(reversal)
    await session.flush()

    from sqlalchemy import select

    result = await session.execute(
        select(SellerLedgerEntry).where(SellerLedgerEntry.seller_id == seller.id)
    )
    entries = result.scalars().all()
    assert len(entries) == 2
    assert sum(float(e.amount) for e in entries) == 0

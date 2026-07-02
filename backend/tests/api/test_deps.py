"""Tests for the Clerk -> internal user identity bridge (seller-identity spec)."""
import uuid

import pytest
import pytest_asyncio
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.deps import get_clerk_id, get_current_seller
from app.core.db import Base
from app.models.user import User, UserRole


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite://", future=True)
    tables = [User.__table__]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=tables))

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as s:
        yield s

    await engine.dispose()


# ---------------------------------------------------------------------------
# seller-identity: Valid session resolves to internal user
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_existing_user_resolves_by_clerk_id(session: AsyncSession):
    """An existing users row with a matching clerk_id is returned as-is."""
    clerk_id = f"clerk_{uuid.uuid4()}"
    existing = User(clerk_id=clerk_id, email=None, password_hash="", role=UserRole.SELLER, full_name="Existing Name")
    session.add(existing)
    await session.commit()
    await session.refresh(existing)

    seller = await get_current_seller(clerk_id=clerk_id, clerk_name="Ignored Name", session=session)

    assert seller.id == existing.id
    assert seller.full_name == "Existing Name"
    assert seller.role == UserRole.SELLER


@pytest.mark.asyncio
async def test_missing_user_lazily_created_with_seller_role(session: AsyncSession):
    """No matching users row -> a new one is created with role=SELLER, email=None."""
    clerk_id = f"clerk_{uuid.uuid4()}"

    seller = await get_current_seller(clerk_id=clerk_id, clerk_name="New Seller", session=session)

    assert seller.clerk_id == clerk_id
    assert seller.role == UserRole.SELLER
    assert seller.email is None
    assert seller.full_name == "New Seller"


@pytest.mark.asyncio
async def test_lazy_create_full_name_none_when_header_absent(session: AsyncSession):
    """When x-clerk-user-name is absent, full_name stays NULL — no hard failure."""
    clerk_id = f"clerk_{uuid.uuid4()}"

    seller = await get_current_seller(clerk_id=clerk_id, clerk_name=None, session=session)

    assert seller.full_name is None


# ---------------------------------------------------------------------------
# seller-identity: Missing Clerk session rejected
# ---------------------------------------------------------------------------


def test_missing_clerk_header_raises_401():
    with pytest.raises(HTTPException) as exc_info:
        get_clerk_id(x_clerk_user_id="")

    assert exc_info.value.status_code == 401

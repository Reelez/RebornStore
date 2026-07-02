"""Shared auth dependencies: Clerk session -> internal seller identity."""
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.models.user import User, UserRole


def get_clerk_id(x_clerk_user_id: str = Header(...)) -> str:
    """Extract the Clerk subject from the request header.

    Raises 401 when the header is absent — no seller-scoped route can run
    without a Clerk session.
    """
    if not x_clerk_user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return x_clerk_user_id


def get_clerk_name(x_clerk_user_name: str | None = Header(None)) -> str | None:
    """Extract the Clerk display name, if the client sent one.

    Never fails when absent — used only to populate `full_name` on
    lazy-create; missing name simply means `full_name` stays NULL.
    """
    return x_clerk_user_name


async def get_current_seller(
    clerk_id: str = Depends(get_clerk_id),
    clerk_name: str | None = Depends(get_clerk_name),
    session: AsyncSession = Depends(get_db),
) -> User:
    """Resolve the Clerk session to an internal `users` row.

    Looks up by `clerk_id`; if no row exists, lazily creates one with
    `role=SELLER`, `email=None`, `full_name=clerk_name`. The client never
    supplies `seller_id` directly — this is the only source of truth.
    """
    result = await session.execute(select(User).where(User.clerk_id == clerk_id))
    seller = result.scalar_one_or_none()
    if seller is not None:
        return seller

    seller = User(
        clerk_id=clerk_id,
        email=None,
        password_hash="",
        role=UserRole.SELLER,
        full_name=clerk_name,
    )
    session.add(seller)
    await session.commit()
    await session.refresh(seller)
    return seller

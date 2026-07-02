"""User profile endpoints."""
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_clerk_id
from app.core.db import get_db
from app.models.user_profile import UserProfile

router = APIRouter(prefix="/api/profile", tags=["profile"])


class ProfileIn(BaseModel):
    phone: str | None = None
    gender: str | None = None
    birth_date: date | None = None
    doc_type: str | None = None
    doc_number: str | None = None
    province: str | None = None


class ProfileOut(ProfileIn):
    clerk_id: str


@router.get("", response_model=ProfileOut)
async def get_profile(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    profile = await db.get(UserProfile, clerk_id)
    if not profile:
        return ProfileOut(clerk_id=clerk_id)
    return ProfileOut(
        clerk_id=profile.clerk_id,
        phone=profile.phone,
        gender=profile.gender,
        birth_date=profile.birth_date,
        doc_type=profile.doc_type,
        doc_number=profile.doc_number,
        province=profile.province,
    )


@router.put("", response_model=ProfileOut)
async def upsert_profile(body: ProfileIn, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    profile = await db.get(UserProfile, clerk_id)
    if not profile:
        profile = UserProfile(clerk_id=clerk_id)
        db.add(profile)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    await db.commit()
    await db.refresh(profile)
    return ProfileOut(
        clerk_id=profile.clerk_id,
        phone=profile.phone,
        gender=profile.gender,
        birth_date=profile.birth_date,
        doc_type=profile.doc_type,
        doc_number=profile.doc_number,
        province=profile.province,
    )

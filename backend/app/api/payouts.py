"""Payout API: seller balance lookup and manual withdrawal requests."""
from __future__ import annotations

import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.models.payout import WithdrawalStatus
from app.models.seller_balance import SellerBalance
from app.services.payout import request_withdrawal

router = APIRouter(prefix="/payouts", tags=["payouts"])


class BalanceResponse(BaseModel):
    seller_id: uuid.UUID
    pending: Decimal
    available: Decimal
    paid: Decimal


class WithdrawalRequestBody(BaseModel):
    seller_id: uuid.UUID
    amount: Decimal


class WithdrawalResponse(BaseModel):
    id: uuid.UUID
    seller_id: uuid.UUID
    amount: Decimal
    status: WithdrawalStatus


@router.get("/balance/{seller_id}", response_model=BalanceResponse)
async def get_balance(seller_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> BalanceResponse:
    """Return the seller's pending/available/paid balance snapshot."""
    balance = await session.get(SellerBalance, seller_id)
    if balance is None:
        return BalanceResponse(seller_id=seller_id, pending=Decimal("0"), available=Decimal("0"), paid=Decimal("0"))
    return BalanceResponse(
        seller_id=seller_id,
        pending=Decimal(str(balance.pending)),
        available=Decimal(str(balance.available)),
        paid=Decimal(str(balance.paid)),
    )


@router.post("/withdraw", response_model=WithdrawalResponse, status_code=status.HTTP_201_CREATED)
async def withdraw(body: WithdrawalRequestBody, session: AsyncSession = Depends(get_db)) -> WithdrawalResponse:
    """Request a manual withdrawal of the seller's `available` balance
    (payout: Manual Withdrawal, Withdrawal exceeds available balance)."""
    request = await request_withdrawal(session, body.seller_id, body.amount)
    await session.commit()

    if request.status == WithdrawalStatus.REJECTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Withdrawal amount exceeds available balance",
        )

    return WithdrawalResponse(
        id=request.id,
        seller_id=request.seller_id,
        amount=Decimal(str(request.amount)),
        status=request.status,
    )

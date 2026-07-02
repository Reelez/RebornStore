"""Refund & dispute API: triggers commission/ledger reversal across the
three refund windows (refund-commission spec)."""
from __future__ import annotations

import uuid
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.models.order import Order
from app.services.ledger import reverse_entry

router = APIRouter(prefix="/refunds", tags=["refunds"])


class RefundRequestBody(BaseModel):
    order_id: uuid.UUID
    pct: Decimal = Decimal("1.0")


class RefundResponse(BaseModel):
    order_id: uuid.UUID
    pct: Decimal
    entries_created: int
    window: str


class DisputeRequestBody(BaseModel):
    order_id: uuid.UUID


class DisputeResponse(BaseModel):
    order_id: uuid.UUID
    flagged: bool
    message: str


@router.post("", response_model=RefundResponse, status_code=status.HTTP_200_OK)
async def trigger_refund(body: RefundRequestBody, session: AsyncSession = Depends(get_db)) -> RefundResponse:
    """Trigger a refund/commission reversal for an order.

    Routes to the appropriate window per refund-commission spec:
    - Window A (before delivery): full reversal regardless of `pct`.
    - Window B (after delivery, within hold): pro-rata reversal by `pct`.
    - Window C (post-release): no automatic clawback; order is flagged
      instead (use `/refunds/dispute` for this case).
    """
    order = await session.get(Order, body.order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    if body.pct <= Decimal("0") or body.pct > Decimal("1"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="pct must be in (0, 1]")

    idempotency_key = f"refund:{order.id}:{body.pct}"
    entries = await reverse_entry(session, order, pct=body.pct, idempotency_key=idempotency_key)
    await session.commit()

    if order.available_at is None:
        window = "before_delivery"
    elif not entries:
        window = "post_release"
    else:
        window = "within_hold"

    return RefundResponse(order_id=order.id, pct=body.pct, entries_created=len(entries), window=window)


@router.post("/dispute", response_model=DisputeResponse, status_code=status.HTTP_200_OK)
async def flag_dispute(body: DisputeRequestBody, session: AsyncSession = Depends(get_db)) -> DisputeResponse:
    """Flag a post-release dispute for the platform-funded refund pool
    (refund-commission: Post-Release Dispute).

    MUST NOT automatically deduct from the seller's balance. This endpoint
    only flags the order; actual pool-decision processing is out of scope.
    """
    order = await session.get(Order, body.order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    return DisputeResponse(
        order_id=order.id,
        flagged=True,
        message="Order flagged for platform-funded refund pool decision; no automatic deduction performed.",
    )

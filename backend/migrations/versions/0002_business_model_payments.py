"""business model & payments: ledger, payouts, commission config, seller profiles, webhook dedup

Revision ID: 0002
Revises: 0001
Create Date: 2026-06-13

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    for name, values in (
        ("ledger_entry_state", ("pending", "available", "paid")),
        ("ledger_entry_type", ("credit", "earn", "release", "payout", "reversal", "clawback")),
        ("payout_batch_status", ("running", "completed", "failed")),
        ("payout_method", ("bank_transfer", "yappy")),
        ("payout_item_status", ("pending", "paid", "failed")),
        ("withdrawal_status", ("requested", "paid", "rejected", "failed")),
    ):
        postgresql.ENUM(*values, name=name).create(bind, checkfirst=True)

    # create_type=False: types already created above; prevents double-CREATE on table build
    ledger_entry_state = postgresql.ENUM("pending", "available", "paid", name="ledger_entry_state", create_type=False)
    ledger_entry_type = postgresql.ENUM(
        "credit", "earn", "release", "payout", "reversal", "clawback", name="ledger_entry_type", create_type=False
    )
    payout_batch_status = postgresql.ENUM("running", "completed", "failed", name="payout_batch_status", create_type=False)
    payout_method = postgresql.ENUM("bank_transfer", "yappy", name="payout_method", create_type=False)
    payout_item_status = postgresql.ENUM("pending", "paid", "failed", name="payout_item_status", create_type=False)
    withdrawal_status = postgresql.ENUM("requested", "paid", "rejected", "failed", name="withdrawal_status", create_type=False)

    # --- seller_ledger_entries (append-only ledger) ---
    op.create_table(
        "seller_ledger_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("orders.id"), nullable=True),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("state", ledger_entry_state, nullable=False),
        sa.Column("entry_type", ledger_entry_type, nullable=False),
        sa.Column("idempotency_key", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_seller_ledger_entries_seller_id", "seller_ledger_entries", ["seller_id"])
    op.create_index("ix_seller_ledger_entries_order_id", "seller_ledger_entries", ["order_id"])
    op.create_unique_constraint(
        "uq_seller_ledger_entries_idempotency_key", "seller_ledger_entries", ["idempotency_key"]
    )

    # --- seller_balances (derived snapshot) ---
    op.create_table(
        "seller_balances",
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("pending", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("available", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("paid", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # --- commission_config (single-row, admin-editable) ---
    op.create_table(
        "commission_config",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("flat_pct", sa.Numeric(4, 2), nullable=False, server_default="10.00"),
        sa.Column("fixed_fee", sa.Numeric(10, 2), nullable=False, server_default="0.25"),
        sa.Column("min_floor", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("incentive_months", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # --- seller_incentive (per-seller 0% cohort timer) ---
    op.create_table(
        "seller_incentive",
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
    )

    # --- payout_batches ---
    op.create_table(
        "payout_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("run_date", sa.Date(), nullable=False),
        sa.Column("status", payout_batch_status, nullable=False, server_default="running"),
        sa.Column("total", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # --- payout_batch_items ---
    op.create_table(
        "payout_batch_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("batch_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("payout_batches.id"), nullable=True),
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("method", payout_method, nullable=False),
        sa.Column("status", payout_item_status, nullable=False, server_default="pending"),
        sa.Column("provider_ref", sa.String(), nullable=True),
        sa.Column("failure_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_payout_batch_items_batch_id", "payout_batch_items", ["batch_id"])
    op.create_index("ix_payout_batch_items_seller_id", "payout_batch_items", ["seller_id"])

    # --- withdrawal_requests ---
    op.create_table(
        "withdrawal_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", withdrawal_status, nullable=False, server_default="requested"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_withdrawal_requests_seller_id", "withdrawal_requests", ["seller_id"])

    # --- webhook_events (idempotency dedup) ---
    op.create_table(
        "webhook_events",
        sa.Column("provider_event_id", sa.String(), primary_key=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # --- seller_profiles (commission override + payout method) ---
    op.create_table(
        "seller_profiles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("commission_rate", sa.Numeric(4, 2), nullable=True),
        sa.Column("payout_method", payout_method, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # --- orders additive columns ---
    op.add_column("orders", sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("orders", sa.Column("available_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("orders", sa.Column("gateway_fee", sa.Numeric(10, 2), nullable=False, server_default="0"))


def downgrade() -> None:
    op.drop_column("orders", "gateway_fee")
    op.drop_column("orders", "available_at")
    op.drop_column("orders", "delivered_at")

    op.drop_table("seller_profiles")
    op.drop_table("webhook_events")

    op.drop_index("ix_withdrawal_requests_seller_id", table_name="withdrawal_requests")
    op.drop_table("withdrawal_requests")

    op.drop_index("ix_payout_batch_items_seller_id", table_name="payout_batch_items")
    op.drop_index("ix_payout_batch_items_batch_id", table_name="payout_batch_items")
    op.drop_table("payout_batch_items")

    op.drop_table("payout_batches")
    op.drop_table("seller_incentive")
    op.drop_table("commission_config")
    op.drop_table("seller_balances")

    op.drop_constraint(
        "uq_seller_ledger_entries_idempotency_key", "seller_ledger_entries", type_="unique"
    )
    op.drop_index("ix_seller_ledger_entries_order_id", table_name="seller_ledger_entries")
    op.drop_index("ix_seller_ledger_entries_seller_id", table_name="seller_ledger_entries")
    op.drop_table("seller_ledger_entries")

    for enum_name in (
        "withdrawal_status",
        "payout_item_status",
        "payout_method",
        "payout_batch_status",
        "ledger_entry_type",
        "ledger_entry_state",
    ):
        sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)

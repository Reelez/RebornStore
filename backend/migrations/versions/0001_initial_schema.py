"""initial schema: users, products, orders, payments

Revision ID: 0001
Revises:
Create Date: 2026-06-13

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    for name, values in (
        ("user_role", ("buyer", "seller", "admin")),
        ("product_condition", ("new", "very_good", "good", "acceptable")),
        ("product_status", ("active", "paused", "sold", "draft")),
        ("order_status", ("pending", "paid", "shipped", "delivered", "cancelled")),
        ("payment_method", ("stripe", "yappy", "bank_transfer")),
        ("payment_provider", ("stripe", "yappy")),
        ("payment_status", ("pending", "completed", "failed", "refunded")),
    ):
        postgresql.ENUM(*values, name=name).create(bind, checkfirst=True)

    # create_type=False: types already created above; prevents double-CREATE on table build
    user_role = postgresql.ENUM("buyer", "seller", "admin", name="user_role", create_type=False)
    product_condition = postgresql.ENUM("new", "very_good", "good", "acceptable", name="product_condition", create_type=False)
    product_status = postgresql.ENUM("active", "paused", "sold", "draft", name="product_status", create_type=False)
    order_status = postgresql.ENUM("pending", "paid", "shipped", "delivered", "cancelled", name="order_status", create_type=False)
    payment_method = postgresql.ENUM("stripe", "yappy", "bank_transfer", name="payment_method", create_type=False)
    payment_provider = postgresql.ENUM("stripe", "yappy", name="payment_provider", create_type=False)
    payment_status = postgresql.ENUM("pending", "completed", "failed", "refunded", name="payment_status", create_type=False)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("role", user_role, nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("full_name", sa.String(100), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column("province", sa.String(50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "products",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("brand", sa.String(100), nullable=True),
        sa.Column("condition", product_condition, nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", product_status, nullable=False, server_default="draft"),
        sa.Column("views_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("measurements", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_products_seller_id", "products", ["seller_id"])
    op.create_index("ix_products_category_id", "products", ["category_id"])

    op.create_table(
        "orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("buyer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("seller_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", order_status, nullable=False, server_default="pending"),
        sa.Column("total_amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("platform_fee", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("seller_amount", sa.Numeric(10, 2), nullable=False, server_default="0"),
        sa.Column("shipping_address", postgresql.JSONB(), nullable=True),
        sa.Column("tracking_number", sa.String(), nullable=True),
        sa.Column("payment_method", payment_method, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_orders_buyer_id", "orders", ["buyer_id"])
    op.create_index("ix_orders_seller_id", "orders", ["seller_id"])

    op.create_table(
        "payments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider", payment_provider, nullable=False),
        sa.Column("provider_tx_id", sa.String(), nullable=True),
        sa.Column("status", payment_status, nullable=False, server_default="pending"),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("metadata", postgresql.JSONB(), nullable=True),
    )
    op.create_index("ix_payments_order_id", "payments", ["order_id"])


def downgrade() -> None:
    op.drop_table("payments")
    op.drop_table("orders")
    op.drop_table("products")
    op.drop_table("users")

    for enum_name in (
        "payment_status",
        "payment_provider",
        "payment_method",
        "order_status",
        "product_status",
        "product_condition",
        "user_role",
    ):
        sa.Enum(name=enum_name).drop(op.get_bind(), checkfirst=True)

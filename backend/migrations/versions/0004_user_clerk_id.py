"""add users.clerk_id and make users.email nullable

Revision ID: 0004
Revises: 0003
Create Date: 2026-07-01
"""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("clerk_id", sa.String(128), nullable=True))
    op.create_unique_constraint("uq_users_clerk_id", "users", ["clerk_id"])
    op.create_index("ix_users_clerk_id", "users", ["clerk_id"])
    op.alter_column("users", "email", existing_type=sa.String(255), nullable=True)


def downgrade() -> None:
    op.alter_column("users", "email", existing_type=sa.String(255), nullable=False)
    op.drop_index("ix_users_clerk_id", table_name="users")
    op.drop_constraint("uq_users_clerk_id", "users", type_="unique")
    op.drop_column("users", "clerk_id")

"""Complete assignment and account constraints.

Revision ID: 78f9a2c40d15
Revises: bc5d40d9c5e1
Create Date: 2026-12-17
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "78f9a2c40d15"
down_revision: Union[str, Sequence[str], None] = "bc5d40d9c5e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "affectations",
        "data_affection",
        new_column_name="date_affectation",
        existing_type=sa.Date(),
        existing_nullable=False,
    )
    op.create_unique_constraint(
        "uq_affectation_client", "affectations", ["idclient"]
    )
    op.alter_column(
        "comptes",
        "iduser",
        existing_type=sa.Integer(),
        nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "comptes",
        "iduser",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.drop_constraint("uq_affectation_client", "affectations", type_="unique")
    op.alter_column(
        "affectations",
        "date_affectation",
        new_column_name="data_affection",
        existing_type=sa.Date(),
        existing_nullable=False,
    )

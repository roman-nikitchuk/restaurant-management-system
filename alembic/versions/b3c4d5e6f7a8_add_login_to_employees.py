"""add login and password to employees

Revision ID: b3c4d5e6f7a8
Revises: 17c5e4e64583
Create Date: 2026-06-18 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b3c4d5e6f7a8'
down_revision: Union[str, None] = '17c5e4e64583'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('employees', sa.Column('login', sa.String(length=50), nullable=True))
    op.add_column('employees', sa.Column('password', sa.String(length=255), nullable=True))
    op.create_unique_constraint('uq_employees_login', 'employees', ['login'])


def downgrade() -> None:
    op.drop_constraint('uq_employees_login', 'employees', type_='unique')
    op.drop_column('employees', 'password')
    op.drop_column('employees', 'login')

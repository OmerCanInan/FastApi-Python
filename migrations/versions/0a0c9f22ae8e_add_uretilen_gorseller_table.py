"""add uretilen_gorseller table

Revision ID: 0a0c9f22ae8e
Revises: 7a0eeac918b6
Create Date: 2026-11-30 13:25:00.720120

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0a0c9f22ae8e'
down_revision: Union[str, Sequence[str], None] = '7a0eeac918b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE uretilen_gorseller (
            id SERIAL PRIMARY KEY,
            prompt TEXT NOT NULL,
            tohum BIGINT NOT NULL,
            model TEXT NOT NULL,
            referanslar TEXT[] NOT NULL DEFAULT '{}',
            boyut INTEGER NOT NULL,
            hash TEXT NOT NULL UNIQUE,
            depo_anahtari TEXT NOT NULL,
            olusturma TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE uretilen_gorseller")

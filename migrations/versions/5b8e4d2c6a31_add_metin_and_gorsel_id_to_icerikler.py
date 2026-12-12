"""add metin and gorsel_id to icerikler

Revision ID: 5b8e4d2c6a31
Revises: 3f1c2a9b7d10
Create Date: 2026-12-12 21:00:00

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '5b8e4d2c6a31'
down_revision: Union[str, Sequence[str], None] = '3f1c2a9b7d10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE icerikler
            ADD COLUMN metin TEXT NOT NULL DEFAULT '',
            ADD COLUMN gorsel_id INTEGER REFERENCES uretilen_gorseller (id) ON DELETE SET NULL
    """)


def downgrade() -> None:
    op.execute("ALTER TABLE icerikler DROP COLUMN gorsel_id, DROP COLUMN metin")

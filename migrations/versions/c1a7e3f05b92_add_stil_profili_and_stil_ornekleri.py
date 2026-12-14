"""add stil_profili and stil_ornekleri

Revision ID: c1a7e3f05b92
Revises: 5b8e4d2c6a31
Create Date: 2026-12-14 12:00:00

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'c1a7e3f05b92'
down_revision: Union[str, Sequence[str], None] = '5b8e4d2c6a31'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE stil_profili (
            id INTEGER PRIMARY KEY DEFAULT 1 CHECK (id = 1),   -- tek satırlık tablo
            ton TEXT NOT NULL DEFAULT 'samimi' CHECK (ton IN ('samimi', 'resmi', 'teknik')),
            emoji TEXT NOT NULL DEFAULT 'az' CHECK (emoji IN ('yok', 'az', 'cok')),
            hashtag_sayisi INTEGER NOT NULL DEFAULT 3 CHECK (hashtag_sayisi BETWEEN 0 AND 30),
            yasakli_ifadeler TEXT[] NOT NULL DEFAULT '{}',
            guncelleme TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("INSERT INTO stil_profili (id) VALUES (1)")  # varsayılan satır
    op.execute("""
        CREATE TABLE stil_ornekleri (
            id SERIAL PRIMARY KEY,
            platform TEXT NOT NULL CHECK (platform IN ('linkedin', 'instagram', 'x')),
            metin TEXT NOT NULL CHECK (char_length(metin) BETWEEN 50 AND 3000),
            olusturma TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)


def downgrade() -> None:
    op.execute("DROP TABLE stil_ornekleri")
    op.execute("DROP TABLE stil_profili")

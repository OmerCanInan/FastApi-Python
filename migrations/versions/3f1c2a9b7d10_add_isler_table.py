"""add isler table

Revision ID: 3f1c2a9b7d10
Revises: 0a0c9f22ae8e
Create Date: 2026-12-12 20:00:00

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '3f1c2a9b7d10'
down_revision: Union[str, Sequence[str], None] = '0a0c9f22ae8e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE isler (
            id TEXT PRIMARY KEY,
            tur TEXT NOT NULL
                CHECK (tur IN ('yol_haritasi', 'uretim', 'gorsel', 'dosya_isleme')),
            durum TEXT NOT NULL DEFAULT 'bekliyor'
                CHECK (durum IN ('bekliyor', 'calisiyor', 'tamamlandi', 'hata')),
            asama TEXT NOT NULL DEFAULT 'Sırada',
            ilerleme INTEGER NOT NULL DEFAULT 0 CHECK (ilerleme BETWEEN 0 AND 100),
            sonuc JSONB,
            hata TEXT,
            olusturma TIMESTAMPTZ NOT NULL DEFAULT now(),
            guncelleme TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX isler_olusturma_idx ON isler (olusturma DESC)")


def downgrade() -> None:
    op.execute("DROP TABLE isler")

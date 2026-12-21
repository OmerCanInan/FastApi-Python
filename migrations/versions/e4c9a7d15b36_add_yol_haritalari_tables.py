"""add yol_haritalari and yol_haritasi_ogeleri

Revision ID: e4c9a7d15b36
Revises: d1b4f6a2c8e0
Create Date: 2026-12-22 01:00:00

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'e4c9a7d15b36'
down_revision: Union[str, Sequence[str], None] = 'd1b4f6a2c8e0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE yol_haritalari (
            id SERIAL PRIMARY KEY,
            sure TEXT NOT NULL CHECK (sure IN ('gun', 'hafta')),
            platformlar TEXT[] NOT NULL,
            gorsel BOOLEAN NOT NULL,
            baslangic DATE NOT NULL,
            durum TEXT NOT NULL DEFAULT 'calisiyor'
                CHECK (durum IN ('calisiyor', 'tamamlandi', 'hata')),
            olusturma TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE yol_haritasi_ogeleri (
            id SERIAL PRIMARY KEY,
            yol_haritasi_id INTEGER NOT NULL REFERENCES yol_haritalari (id) ON DELETE CASCADE,
            tarih DATE NOT NULL,
            platform TEXT NOT NULL CHECK (platform IN ('linkedin', 'instagram', 'x')),
            konu TEXT NOT NULL,
            kaynak TEXT NOT NULL,
            icerik_id INTEGER REFERENCES icerikler (id) ON DELETE SET NULL
        )
    """)
    op.execute("CREATE INDEX yol_haritasi_ogeleri_harita_idx ON yol_haritasi_ogeleri (yol_haritasi_id)")
    # Aynı anda en fazla bir yol haritası işi: iki istek aynı milisaniyede gelse bile veritabanı engeller
    op.execute("""
        CREATE UNIQUE INDEX isler_tek_yol_haritasi_idx ON isler (tur)
        WHERE tur = 'yol_haritasi' AND durum IN ('bekliyor', 'calisiyor')
    """)


def downgrade() -> None:
    op.execute("DROP INDEX isler_tek_yol_haritasi_idx")
    op.execute("DROP TABLE yol_haritasi_ogeleri")
    op.execute("DROP TABLE yol_haritalari")

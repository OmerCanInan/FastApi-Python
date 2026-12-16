"""add guncelleme to parcalar

Revision ID: d1b4f6a2c8e0
Revises: c1a7e3f05b92
Create Date: 2026-12-14 13:00:00

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'd1b4f6a2c8e0'
down_revision: Union[str, Sequence[str], None] = 'c1a7e3f05b92'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # parcalari_kaydet bir kaynağın parçalarını silip yeniden eklediği için
    # DEFAULT now() her işlemede tarihi kendiliğinden günceller; koda dokunmaya gerek yok.
    # Var olan satırlar migration anının tarihini alır.
    op.execute("ALTER TABLE parcalar ADD COLUMN guncelleme TIMESTAMPTZ NOT NULL DEFAULT now()")
    op.execute("CREATE INDEX parcalar_kaynak_guncelleme_idx ON parcalar (kaynak, guncelleme DESC)")


def downgrade() -> None:
    op.execute("DROP INDEX parcalar_kaynak_guncelleme_idx")
    op.execute("ALTER TABLE parcalar DROP COLUMN guncelleme")

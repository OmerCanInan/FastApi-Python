import json
import uuid
from collections.abc import Callable

from sqlalchemy import text

from content_creator.altyapi.db import engine

# Görev fonksiyonlarına verilen ilerleme bildirimi: ilerle("Yazılıyor", 40)
Ilerle = Callable[[str, int], None]

_SUTUNLAR = "id AS is_id, tur, durum, asama, ilerleme, sonuc, hata, olusturma"


def is_olustur(tur: str) -> str:
    is_id = uuid.uuid4().hex[:12]
    with engine.begin() as b:
        b.execute(text("INSERT INTO isler (id, tur) VALUES (:id, :tur)"), {"id": is_id, "tur": tur})
    return is_id


def is_getir(is_id: str) -> dict | None:
    with engine.connect() as b:
        satir = b.execute(
            text(f"SELECT {_SUTUNLAR} FROM isler WHERE id = :id"), {"id": is_id}
        ).first()
    return dict(satir._mapping) if satir else None


def son_isler(adet: int = 20) -> list[dict]:
    with engine.connect() as b:
        satirlar = b.execute(
            text(f"SELECT {_SUTUNLAR} FROM isler ORDER BY olusturma DESC LIMIT :adet"),
            {"adet": adet},
        ).all()
    return [dict(s._mapping) for s in satirlar]


def calisan_is_var_mi(tur: str) -> bool:
    with engine.connect() as b:
        return b.execute(
            text("SELECT EXISTS (SELECT 1 FROM isler WHERE tur = :tur "
                 "AND durum IN ('bekliyor', 'calisiyor'))"),
            {"tur": tur},
        ).scalar()


def _guncelle(is_id: str, durum: str, asama: str, ilerleme: int,
              sonuc: dict | None = None, hata: str | None = None) -> None:
    with engine.begin() as b:
        b.execute(
            text("UPDATE isler SET durum = :durum, asama = :asama, ilerleme = :ilerleme, "
                 "sonuc = CAST(:sonuc AS JSONB), hata = :hata, guncelleme = now() "
                 "WHERE id = :id"),
            {"id": is_id, "durum": durum, "asama": asama, "ilerleme": max(0, min(100, ilerleme)),
             "sonuc": json.dumps(sonuc, ensure_ascii=False) if sonuc is not None else None,
             "hata": hata},
        )


def calistir(is_id: str, gorev: Callable[..., dict | None], *args) -> None:
    """Görevi çalıştırır, durumunu isler tablosuna yazar. Arka planda çağrılır."""
    def ilerle(asama: str, ilerleme: int) -> None:
        _guncelle(is_id, "calisiyor", asama, ilerleme)

    ilerle("Başladı", 1)
    try:
        sonuc = gorev(*args, ilerle=ilerle) or {}
    except Exception as hata:
        _guncelle(is_id, "hata", "Hata", 100, hata=f"{hata.__class__.__name__}: {hata}")
        return
    _guncelle(is_id, "tamamlandi", "Tamamlandı", 100, sonuc=sonuc)


def yarim_kalanlari_kapat() -> int:
    """Sunucu kapanırken yarıda kalan işleri hata olarak işaretler (açılışta çağrılır)."""
    with engine.begin() as b:
        return b.execute(
            text("UPDATE isler SET durum = 'hata', asama = 'Hata', "
                 "hata = 'Sunucu yeniden başladığı için iş yarıda kaldı', guncelleme = now() "
                 "WHERE durum IN ('bekliyor', 'calisiyor')")
        ).rowcount

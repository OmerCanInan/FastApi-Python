from fastapi import APIRouter, HTTPException, Response
from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.api.semalar import Ornek, OrnekGirdi, StilProfili

router = APIRouter(prefix="/stil", tags=["Stil"])


@router.get("")
def stil_getir() -> StilProfili:
    with engine.connect() as b:
        satir = b.execute(
            text("SELECT ton, emoji, hashtag_sayisi, yasakli_ifadeler FROM stil_profili WHERE id = 1")
        ).first()
    if satir is None:  # beklenmez (migration varsayılan satırı ekler); yine de varsayılan dön
        return StilProfili(ton="samimi", emoji="az", hashtag_sayisi=3, yasakli_ifadeler=[])
    return StilProfili(**satir._mapping)


@router.put("")
def stil_kaydet(girdi: StilProfili) -> StilProfili:
    veri = girdi.model_dump()
    veri["yasakli_ifadeler"] = list(dict.fromkeys(veri["yasakli_ifadeler"]))  # tekrarları sırayı koruyarak at
    with engine.begin() as b:
        # Upsert: satır yoksa ekler, varsa günceller (tek sorgu)
        satir = b.execute(
            text("INSERT INTO stil_profili (id, ton, emoji, hashtag_sayisi, yasakli_ifadeler) "
                 "VALUES (1, :ton, :emoji, :hashtag_sayisi, :yasakli_ifadeler) "
                 "ON CONFLICT (id) DO UPDATE SET ton = EXCLUDED.ton, emoji = EXCLUDED.emoji, "
                 "hashtag_sayisi = EXCLUDED.hashtag_sayisi, "
                 "yasakli_ifadeler = EXCLUDED.yasakli_ifadeler, guncelleme = now() "
                 "RETURNING ton, emoji, hashtag_sayisi, yasakli_ifadeler"),
            veri,  # Python listesi psycopg3 tarafından TEXT[]'e çevrilir
        ).one()
    return StilProfili(**satir._mapping)


@router.get("/ornekler")
def ornekleri_listele() -> list[Ornek]:
    with engine.connect() as b:
        satirlar = b.execute(text("SELECT * FROM stil_ornekleri ORDER BY id DESC")).all()  # en yeni önce
    return [Ornek(**s._mapping) for s in satirlar]


@router.post("/ornekler", status_code=201)
def ornek_ekle(girdi: OrnekGirdi) -> Ornek:
    with engine.begin() as b:
        satir = b.execute(
            text("INSERT INTO stil_ornekleri (platform, metin) "
                 "VALUES (:platform, :metin) RETURNING *"),
            girdi.model_dump(),
        ).one()
    return Ornek(**satir._mapping)


@router.delete("/ornekler/{ornek_id}", status_code=204)
def ornek_sil(ornek_id: int) -> Response:
    with engine.begin() as b:
        silinen = b.execute(
            text("DELETE FROM stil_ornekleri WHERE id = :id"), {"id": ornek_id}
        ).rowcount
    if not silinen:
        raise HTTPException(status_code=404, detail="Örnek bulunamadı")
    return Response(status_code=204)

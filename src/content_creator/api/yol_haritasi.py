from fastapi import APIRouter, BackgroundTasks, HTTPException
from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.altyapi.isler import calistir
from content_creator.api.semalar import IsBasladi, YolHaritasi, YolHaritasiGirdi, YolHaritasiOzeti
from content_creator.uretim.yol_haritasi import (
    ZatenCalisiyor,
    yol_haritasi_gorevi,
    yol_haritasi_hazirla,
)

router = APIRouter(tags=["Yol haritası"])


@router.post("/yol-haritasi", status_code=202)
def yol_haritasi_baslat(girdi: YolHaritasiGirdi, arka_plan: BackgroundTasks) -> IsBasladi:
    platformlar = list(dict.fromkeys(girdi.platformlar))  # tekrarları sırayı koruyarak at
    try:
        is_id, yol_haritasi_id = yol_haritasi_hazirla(girdi.sure, platformlar, girdi.gorsel)
    except ZatenCalisiyor:
        raise HTTPException(status_code=409, detail="Zaten çalışan bir yol haritası planı var") from None
    arka_plan.add_task(calistir, is_id, yol_haritasi_gorevi, yol_haritasi_id)
    return IsBasladi(is_id=is_id)


@router.get("/yol-haritalari")
def yol_haritalarini_listele() -> list[YolHaritasiOzeti]:
    with engine.connect() as b:
        satirlar = b.execute(text(
            "SELECT id, sure, baslangic, durum, olusturma FROM yol_haritalari ORDER BY id DESC LIMIT 100"
        )).all()
    return [YolHaritasiOzeti(**s._mapping) for s in satirlar]


@router.get("/yol-haritalari/{yol_haritasi_id}")
def yol_haritasi_getir(yol_haritasi_id: int) -> YolHaritasi:
    with engine.connect() as b:
        harita = b.execute(
            text("SELECT id, sure, baslangic, durum, olusturma FROM yol_haritalari WHERE id = :id"),
            {"id": yol_haritasi_id},
        ).first()
        ogeler = b.execute(
            text("SELECT tarih, platform, konu, icerik_id FROM yol_haritasi_ogeleri "
                 "WHERE yol_haritasi_id = :id ORDER BY id"),
            {"id": yol_haritasi_id},
        ).all()
    if harita is None:
        raise HTTPException(status_code=404, detail="Yol haritası bulunamadı")
    return YolHaritasi(**harita._mapping, ogeler=[dict(o._mapping) for o in ogeler])

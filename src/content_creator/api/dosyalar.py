import hashlib

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, Response, UploadFile
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from content_creator.altyapi.db import engine
from content_creator.altyapi.depo import BUCKET, s3
from content_creator.altyapi.isler import calistir, is_olustur
from content_creator.api.semalar import Dosya
from content_creator.rag.alim import yuklenen_dosyayi_al
from content_creator.rag.arama import kaynagi_sil

router = APIRouter(tags=["Dosyalar"])


@router.post("/yukle", status_code=201)
async def dosya_yukle(dosya: UploadFile, arka_plan: BackgroundTasks) -> Dosya:
    veri = await dosya.read()
    ozet = hashlib.sha256(veri).hexdigest()
    anahtar = f"yuklenenler/{ozet}"
    try:
        with engine.begin() as b:
            satir = b.execute(
                text("INSERT INTO dosyalar (ad, tur, boyut, hash, depo_anahtari) "
                     "VALUES (:ad, :tur, :boyut, :hash, :depo_anahtari) RETURNING *"),
                {"ad": dosya.filename, "tur": dosya.content_type,
                 "boyut": len(veri), "hash": ozet, "depo_anahtari": anahtar},
            ).one() # İlk satırı alıyoruz, çünkü RETURNING * ile eklenen satırı döndürüyoruz
            s3.put_object(
                Bucket=BUCKET,
                Key=anahtar,
                Body=veri,
                ContentType=dosya.content_type or "application/octet-stream",  # Bilinmeyen 2'li veri tipi için varsayılan
            )
    except IntegrityError:
        raise HTTPException(status_code=409, detail="Bu dosya zaten yüklenmiş")

    # Bilgi tabanına işleme uzun sürebilir: cevabı hemen dön, işi arka planda yap
    is_id = is_olustur("dosya_isleme")
    arka_plan.add_task(calistir, is_id, yuklenen_dosyayi_al, dosya.filename, veri)
    return Dosya(**satir._mapping, is_id=is_id) # Satırı bir sözlük gibi kullanmak için _mapping özelliğini kullanıyoruz ** ise sözlüğü açmak için kullanılır


@router.get("/dosyalar")
def dosyalari_listele() -> list[Dosya]:
    with engine.connect() as b:
        satirlar = b.execute(text("SELECT * FROM dosyalar ORDER BY id")).all()
    return [Dosya(**s._mapping) for s in satirlar]


@router.get("/dosyalar/{dosya_id}/link")
def dosya_linki(dosya_id: int, sure: int = Query(default=600, ge=60, le=3600)) -> dict:
    with engine.connect() as b:
        satir = b.execute(
            text("SELECT depo_anahtari FROM dosyalar WHERE id = :id"), {"id": dosya_id}
        ).first()
    if satir is None:
        raise HTTPException(status_code=404, detail="Dosya bulunamadı")
    if satir.depo_anahtari is None:
        raise HTTPException(status_code=404, detail="Bu dosyanın içeriği depoda yok")
    link = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": satir.depo_anahtari},
        ExpiresIn=sure,
    )
    return {"link": link, "gecerlilik_sn": sure}


@router.delete("/dosyalar/{dosya_id}", status_code=204)
def dosya_sil(dosya_id: int) -> Response:
    with engine.begin() as b:
        satir = b.execute(
            text("DELETE FROM dosyalar WHERE id = :id RETURNING ad, depo_anahtari"), {"id": dosya_id}
        ).first()
    if satir is None:
        raise HTTPException(status_code=404, detail="Dosya bulunamadı")
    if satir.depo_anahtari:
        s3.delete_object(Bucket=BUCKET, Key=satir.depo_anahtari)
    kaynagi_sil(f"yuklenen/{satir.ad}")  # bilgi tabanındaki parçaları da sil
    return Response(status_code=204)

import hashlib
import random

from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.altyapi.depo import BUCKET, s3
from content_creator.modeller.gorsel_uretici import MODEL, gorsel_uret


def gorsel_uret_ve_kaydet(prompt: str, referanslar: list[str] | None = None,
                          tohum: int | None = None) -> dict:
    if tohum is None:
        tohum = random.randint(0, 2**31 - 1)
    referanslar = referanslar or []
    resim = gorsel_uret(prompt, referanslar=referanslar, tohum=tohum)
    ozet = hashlib.sha256(resim).hexdigest()
    anahtar = f"uretilen/{ozet}.jpg"

    with engine.begin() as baglanti:
        satir = baglanti.execute(
            text("""
                INSERT INTO uretilen_gorseller
                    (prompt, tohum, model, referanslar, boyut, hash, depo_anahtari)
                VALUES (:prompt, :tohum, :model, :referanslar, :boyut, :hash, :anahtar)
                ON CONFLICT (hash) DO NOTHING
                RETURNING id
            """),
            {"prompt": prompt, "tohum": tohum, "model": MODEL, "referanslar": referanslar,
             "boyut": len(resim), "hash": ozet, "anahtar": anahtar},
        ).first()
        if satir is not None:
            s3.put_object(Bucket=BUCKET, Key=anahtar, Body=resim, ContentType="image/jpeg")
            gorsel_id = satir.id
        else:  # birebir aynı görsel daha önce kaydedilmiş: onun id'sini kullan
            gorsel_id = baglanti.execute(
                text("SELECT id FROM uretilen_gorseller WHERE hash = :hash"), {"hash": ozet}
            ).scalar_one()

    return {"id": gorsel_id, "tohum": tohum, "depo_anahtari": anahtar, "yeni": satir is not None}

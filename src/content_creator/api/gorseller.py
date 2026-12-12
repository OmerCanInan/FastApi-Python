from fastapi import APIRouter
from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.altyapi.depo import BUCKET, s3
from content_creator.api.semalar import Gorsel

router = APIRouter(prefix="/gorseller", tags=["Görseller"])

LINK_SURESI = 3600  # görsel linkleri 1 saat geçerli


@router.get("")
def gorselleri_listele() -> list[Gorsel]:
    with engine.connect() as b:
        satirlar = b.execute(text("""
            SELECT g.id, g.prompt, g.tohum, g.model, g.boyut, g.olusturma, g.depo_anahtari,
                   (SELECT i.id FROM icerikler i WHERE i.gorsel_id = g.id
                    ORDER BY i.id DESC LIMIT 1) AS icerik_id
            FROM uretilen_gorseller g
            ORDER BY g.id DESC
            LIMIT 100
        """)).all()
    gorseller = []
    for s in satirlar:
        link = s3.generate_presigned_url(
            "get_object", Params={"Bucket": BUCKET, "Key": s.depo_anahtari}, ExpiresIn=LINK_SURESI
        )
        alanlar = {k: v for k, v in s._mapping.items() if k != "depo_anahtari"}
        gorseller.append(Gorsel(**alanlar, link=link))
    return gorseller

from fastapi import APIRouter, HTTPException, Query, Response
from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.api.semalar import Durum, Icerik, IcerikGirdi, IcerikGuncelle

router = APIRouter(prefix="/icerikler", tags=["İçerikler"])


@router.post("", status_code=201)
def icerik_olustur(girdi: IcerikGirdi) -> Icerik:
    with engine.begin() as b:
        satir = b.execute(
            text("INSERT INTO icerikler (baslik, platform, adet) "
                 "VALUES (:baslik, :platform, :adet) RETURNING *"),
            girdi.model_dump(), # Pydantic modelini sözlüğe dönüştürmek için model_dump() kullanıyoruz
        ).one()
    return Icerik(**satir._mapping) # Veritabanından dönen satırı bir sözlük gibi kullanmak için _mapping özelliğini kullanıyoruz ** ise sözlüğü açmak için kullanılır


@router.get("")
def icerikleri_listele(platform: str | None = None, durum: Durum | None = None,
                       limit: int = Query(default=10, ge=1, le=100)) -> list[Icerik]:
    kosullar, parametreler = [], {"limit": limit}
    if platform:
        kosullar.append("platform = :platform")
        parametreler["platform"] = platform
    if durum:
        kosullar.append("durum = :durum")
        parametreler["durum"] = durum
    sql = "SELECT * FROM icerikler"
    if kosullar:
        sql += " WHERE " + " AND ".join(kosullar)
    sql += " ORDER BY id DESC LIMIT :limit"
    with engine.connect() as b:
        satirlar = b.execute(text(sql), parametreler).all()
    return [Icerik(**s._mapping) for s in satirlar]


@router.get("/{icerik_id}")
def icerik_getir(icerik_id: int) -> Icerik:
    with engine.connect() as b:
        satir = b.execute(
            text("SELECT * FROM icerikler WHERE id = :id"), {"id": icerik_id}
        ).first()
    if satir is None:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    return Icerik(**satir._mapping)


@router.patch("/{icerik_id}")
def icerik_guncelle(icerik_id: int, girdi: IcerikGuncelle) -> Icerik:
    # Sadece gönderilen alanlar güncellenir; sütun adları koddan geliyor, kullanıcıdan değil
    alanlar = girdi.model_dump(exclude_unset=True, exclude_none=True)
    if not alanlar:
        return icerik_getir(icerik_id)
    atamalar = ", ".join(f"{ad} = :{ad}" for ad in alanlar)
    with engine.begin() as b:
        satir = b.execute(
            text(f"UPDATE icerikler SET {atamalar} WHERE id = :id RETURNING *"),
            {**alanlar, "id": icerik_id},
        ).first()
    if satir is None:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    return Icerik(**satir._mapping)


@router.delete("/{icerik_id}", status_code=204)
def icerik_sil(icerik_id: int) -> Response:
    with engine.begin() as b:
        silinen = b.execute(
            text("DELETE FROM icerikler WHERE id = :id"), {"id": icerik_id}
        ).rowcount
    if not silinen:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı")
    return Response(status_code=204)

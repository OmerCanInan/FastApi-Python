from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class IcerikGirdi(BaseModel):
    baslik: str = Field(min_length=3, max_length=100)
    platform: str
    adet: int = Field(default=1, ge=1, le=10)


Durum = Literal["taslak", "onaylandi", "yayinlandi"]


class Icerik(IcerikGirdi):
    id: int
    olusturma: datetime
    durum: str
    metin: str = ""
    gorsel_id: int | None = None


class IcerikGuncelle(BaseModel):
    """PATCH gövdesi: sadece gönderilen alanlar değişir."""
    metin: str | None = Field(default=None, max_length=5000)
    durum: Durum | None = None


class Dosya(BaseModel):
    id: int
    ad: str
    tur: str | None
    boyut: int
    hash: str
    yuklenme: datetime
    depo_anahtari: str | None
    is_id: str | None = None  # sadece /yukle cevabında: bilgi tabanına işleme işi


class SoruGirdi(BaseModel):
    soru: str = Field(min_length=3, max_length=500)


class SoruCevabi(BaseModel):
    cevap: str
    kaynaklar: list[str]
    aramalar: list[str] = []
    istek_sayisi: int = 1


class Is(BaseModel):
    is_id: str
    tur: str
    durum: str
    asama: str
    ilerleme: int
    sonuc: dict | None
    hata: str | None
    olusturma: datetime


class Gorsel(BaseModel):
    id: int
    icerik_id: int | None
    prompt: str
    tohum: int
    model: str
    boyut: int
    olusturma: datetime
    link: str

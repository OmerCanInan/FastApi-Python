from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints


Platform = Literal["linkedin", "instagram", "x"]


class IcerikGirdi(BaseModel):
    baslik: str = Field(min_length=3, max_length=100)
    platform: Platform
    adet: int = Field(default=1, ge=1, le=10)


Durum = Literal["taslak", "onaylandi", "yayinlandi"]


class Icerik(IcerikGirdi):
    id: int
    platform: str  # eski kayıtlarda listede olmayan bir değer olsa da okunabilsin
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


# --- Stil profili ---
Ton = Literal["samimi", "resmi", "teknik"]
EmojiSeviyesi = Literal["yok", "az", "cok"]
# Baştaki/sondaki boşluklar silinir; boş veya çok uzun ifade kabul edilmez
YasakliIfade = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class StilProfili(BaseModel):
    """Hem PUT gövdesi hem GET/PUT cevabı (guncelleme alanı cevapta yok)."""
    ton: Ton
    emoji: EmojiSeviyesi
    hashtag_sayisi: int = Field(ge=0, le=30)
    yasakli_ifadeler: list[YasakliIfade] = Field(default=[], max_length=50)


class OrnekGirdi(BaseModel):
    platform: Platform
    metin: Annotated[str, StringConstraints(strip_whitespace=True, min_length=50, max_length=3000)]


class Ornek(BaseModel):
    id: int
    platform: str
    metin: str
    olusturma: datetime


# --- Üretim ---
class IsBasladi(BaseModel):
    """202 cevabı: iş arka planda başladı, durumu GET /isler/{is_id} ile izlenir."""
    is_id: str


class UretimGirdi(BaseModel):
    konu: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
    platform: Platform
    gorsel: bool = False


class GorselGirdi(BaseModel):
    icerik_id: int
    tohum: int | None = Field(default=None, ge=0, le=2**31 - 1)  # boşsa rastgele seçilir


# --- Yol haritası ---
class YolHaritasiGirdi(BaseModel):
    sure: Literal["hafta", "gun"] = "hafta"
    platformlar: list[Platform] = Field(min_length=1)  # platformu her zaman kullanıcı seçer
    gorsel: bool = False


class YolHaritasiOzeti(BaseModel):
    id: int
    sure: str
    baslangic: date
    durum: str
    olusturma: datetime


class YolHaritasiOgesi(BaseModel):
    tarih: date
    platform: str
    konu: str
    icerik_id: int | None  # henüz üretilmediyse veya üretilemediyse boş


class YolHaritasi(YolHaritasiOzeti):
    ogeler: list[YolHaritasiOgesi]

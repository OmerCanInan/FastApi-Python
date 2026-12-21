"""Tek içerik üretim hattı (D4): gönderiyi yazdırır ve icerikler tablosuna taslak olarak kaydeder."""
from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.altyapi.isler import Ilerle
from content_creator.uretim.gorsel_adimi import icerige_gorsel_uret
from content_creator.uretim.yazar import gonderi_yaz

BASLIK_SINIRI = 100  # api/semalar.py: IcerikGirdi.baslik en fazla 100 karakter


def _baslik_yap(konu: str) -> str:
    konu = " ".join(konu.split())  # satır sonlarını ve çift boşlukları temizle
    if len(konu) <= BASLIK_SINIRI:
        return konu
    return konu[:BASLIK_SINIRI - 1].rstrip() + "…"


def _kaydet(konu: str, platform: str, metin: str) -> int:
    with engine.begin() as b:
        return b.execute(
            text("INSERT INTO icerikler (baslik, platform, metin) "
                 "VALUES (:baslik, :platform, :metin) RETURNING id"),
            {"baslik": _baslik_yap(konu), "platform": platform, "metin": metin},
        ).scalar_one()


def icerik_uret(konu: str, platform: str, gorsel: bool, ilerle: Ilerle,
                kaynak: str | None = None) -> dict:
    """Arka plan görevi. Sonuç: icerik_id + uyarilar (kullanıcının bakması gereken noktalar)."""
    sonuc = gonderi_yaz(konu, platform, kaynak=kaynak, ilerle=ilerle)
    icerik_id = _kaydet(konu, platform, sonuc["metin"])
    uyarilar = list(sonuc["uyarilar"])
    if gorsel:
        ilerle("Görsel üretiliyor", 90)
        try:
            icerige_gorsel_uret(icerik_id)
        except Exception as hata:  # metin hazır ve kayıtlı; görsel hatası onu çöpe atmasın
            uyarilar.append(f"Görsel üretilemedi: {hata}")
    return {"icerik_id": icerik_id, "kaynaklar": sonuc["kaynaklar"], "uyarilar": uyarilar}

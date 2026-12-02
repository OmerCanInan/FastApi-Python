from pathlib import Path

from content_creator.modeller.gorsel import fotografi_acikla, modeli_bosalt
from content_creator.rag.arama import parcalari_kaydet
from content_creator.rag.ozetle import dosya_ozetle
from content_creator.rag.parcala import kod_parcala, metin_parcala


def kod_parcalari(kaynak: str, metin: str) -> list[str]:
    try:
        ozet = dosya_ozetle(kaynak, metin)
    except Exception as hata:
        print(f"  özet alınamadı ({hata.__class__.__name__}), açıklamasız devam")
        return [f"Dosya: {kaynak}\n\n{kod}" for _, kod in kod_parcala(metin)]

    aciklamalar = {f.ad: f.aciklama for f in ozet.fonksiyonlar}
    parcalar = []
    for ad, kod in kod_parcala(metin):
        if ad == "_ust":
            aciklama = "Üst kısım: import'lar, sabitler ve ayarlar"
        else:
            aciklama = aciklamalar.get(ad, "")
        parcalar.append(
            f"Dosya: {kaynak}\nDosya özeti: {ozet.genel}\nAçıklama: {aciklama}\n\n{kod}"
        )
    return parcalar


def metin_parcalari(kaynak: str, metin: str) -> list[str]:
    return [f"Dosya: {kaynak}\n\n{p}" for p in metin_parcala(metin)]


def dosyayi_al(dosya: Path) -> int:
    kaynak = dosya.as_posix()
    metin = dosya.read_text(encoding="utf-8")
    if not metin.strip():
        return 0
    if dosya.suffix == ".py":
        parcalar = kod_parcalari(kaynak, metin)
    else:
        parcalar = metin_parcalari(kaynak, metin)
    return parcalari_kaydet(kaynak, parcalar)


GORSEL_UZANTILARI = {".jpg", ".jpeg", ".png", ".webp"}


def gorselleri_al(gorseller: list[Path]) -> dict[str, int]:
    aciklamalar = {}
    for gorsel in gorseller:
        kaynak = gorsel.as_posix()
        aciklamalar[kaynak] = fotografi_acikla(kaynak)
    modeli_bosalt()

    sonuc = {}
    for kaynak, aciklama in aciklamalar.items():
        parca = f"Dosya: {kaynak}\nTür: ekran görüntüsü\n\n{aciklama}"
        sonuc[kaynak] = parcalari_kaydet(kaynak, [parca])
    return sonuc

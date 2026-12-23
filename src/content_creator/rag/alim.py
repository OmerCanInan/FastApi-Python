import tempfile
from pathlib import Path

from content_creator.altyapi.isler import Ilerle
from content_creator.modeller.gorsel import fotografi_acikla, modeli_bosalt
from content_creator.rag.arama import parcalari_kaydet
from content_creator.rag.belge import docx_metni, pdf_metni
from content_creator.rag.ozetle import dosya_ozetle
from content_creator.rag.parcala import kod_parcala, metin_parcala


def _metne_cevir(veri: bytes) -> str:
    if veri.startswith((b"\xff\xfe", b"\xfe\xff")):  # PowerShell'in ">" çıktısı UTF-16 olabilir
        metin = veri.decode("utf-16", errors="replace")
    else:
        try:
            metin = veri.decode("utf-8-sig")  # -sig: varsa baştaki görünmez BOM işaretini atar
        except UnicodeDecodeError:
            metin = veri.decode("cp1254", errors="replace")  # eski Windows Türkçe kodlaması
    return metin.replace("\x00", "")  # Postgres metinde NUL karakteri kabul etmez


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


def metni_al(kaynak: str, metin: str) -> int:
    if not metin.strip():
        return 0
    parcalar = []
    if kaynak.endswith(".py"):
        try:
            parcalar = kod_parcalari(kaynak, metin)
        except SyntaxError:  # yarım kalmış veya Python 2 kodu: düz metin gibi işle
            print(f"  {kaynak} Python olarak ayrıştırılamadı, düz metin olarak işleniyor")
    if not parcalar:  # .py değil, ayrıştırılamadı ya da sadece yorum satırı içeriyor
        parcalar = metin_parcalari(kaynak, metin)
    return parcalari_kaydet(kaynak, parcalar)


def dosyayi_al(dosya: Path) -> int:
    return metni_al(dosya.as_posix(), dosya.read_text(encoding="utf-8"))


GORSEL_UZANTILARI = {".jpg", ".jpeg", ".png", ".webp"}


def gorselleri_al(gorseller: list[Path], kaynaklar: list[str] | None = None) -> dict[str, int]:
    kaynaklar = kaynaklar or [g.as_posix() for g in gorseller]
    aciklamalar = {}
    for gorsel, kaynak in zip(gorseller, kaynaklar):
        aciklamalar[kaynak] = fotografi_acikla(str(gorsel))
    modeli_bosalt()

    sonuc = {}
    for kaynak, aciklama in aciklamalar.items():
        parca = f"Dosya: {kaynak}\nTür: ekran görüntüsü\n\n{aciklama}"
        sonuc[kaynak] = parcalari_kaydet(kaynak, [parca])
    return sonuc


METIN_UZANTILARI = {
    ".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".ini", ".cfg",
    ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".sql", ".csv", ".cs", ".java",
}

BELGE_OKUYUCULARI = {".pdf": pdf_metni, ".docx": docx_metni}


def yuklenen_dosyayi_al(ad: str, veri: bytes, ilerle: Ilerle) -> dict:
    """/yukle ile gelen dosyayı bilgi tabanına işler (arka plan işi olarak çalışır)."""
    kaynak = f"yuklenen/{ad}"
    uzanti = Path(ad).suffix.lower()
    if uzanti in GORSEL_UZANTILARI:
        ilerle("Görsel açıklanıyor", 20)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as klasor:
            yol = Path(klasor) / f"gorsel{uzanti}"
            yol.write_bytes(veri)
            adet = gorselleri_al([yol], [kaynak])[kaynak]
    elif uzanti in METIN_UZANTILARI:
        ilerle("Metin parçalanıyor", 20)
        adet = metni_al(kaynak, _metne_cevir(veri))
    elif uzanti in BELGE_OKUYUCULARI:
        ilerle("Belge okunuyor", 20)
        metin = BELGE_OKUYUCULARI[uzanti](veri)
        ilerle("Metin parçalanıyor", 50)
        adet = metni_al(kaynak, metin)
    else:
        raise ValueError(f"'{uzanti or ad}' türündeki dosyalar henüz bilgi tabanına işlenemiyor")
    return {"kaynak": kaynak, "parca_sayisi": adet}

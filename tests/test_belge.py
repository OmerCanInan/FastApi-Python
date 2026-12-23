"""PDF ve Word belgelerinin metne çevrilmesi. Örnek belgeler testte üretilir, depoda ikili dosya tutulmaz."""
import io

import pytest
from docx import Document
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from content_creator.rag import arama, belge
from content_creator.rag.parcala import metin_parcala


def word(kur) -> bytes:
    dosya = Document()
    kur(dosya)
    tampon = io.BytesIO()
    dosya.save(tampon)
    return tampon.getvalue()


def pdf(*sayfalar: str, parola: str | None = None, sahip_parolasi: str | None = None) -> bytes:
    """Her metin için bir sayfa; boş metin, metinsiz (taranmış gibi) sayfa üretir."""
    yazici = PdfWriter()
    for metin in sayfalar:
        sayfa = yazici.add_blank_page(600, 800)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        sayfa[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        akis = DecodedStreamObject()
        akis.set_data(f"BT /F1 12 Tf 50 700 Td ({metin}) Tj ET".encode() if metin else b"")
        sayfa[NameObject("/Contents")] = yazici._add_object(akis)
    if parola is not None:
        yazici.encrypt(parola, sahip_parolasi, algorithm="AES-256")
    tampon = io.BytesIO()
    yazici.write(tampon)
    return tampon.getvalue()


def test_word_basliklardan_bolunur_ve_tablo_sirasini_korur():
    def kur(d):
        d.add_heading("Kurulum", 1)
        d.add_paragraph("Önce şu adımı çalıştır.")
        tablo = d.add_table(2, 2)
        for i, hucre in enumerate(c for satir in tablo.rows for c in satir.cells):
            hucre.text = f"h{i}"
        d.add_paragraph("madde", style="List Bullet")
        d.add_heading("Kullanım", 2)
        d.add_paragraph("Sonra aç.")

    metin = belge.docx_metni(word(kur))
    assert metin == ("# Kurulum\n\nÖnce şu adımı çalıştır.\n\nh0 | h1\nh2 | h3\n\n- madde\n\n"
                     "## Kullanım\n\nSonra aç.")
    assert len(metin_parcala(metin)) == 2


def test_word_birlesik_hucre_bir_kez_yazilir():
    def kur(d):
        tablo = d.add_table(1, 3)
        tablo.cell(0, 0).merge(tablo.cell(0, 1)).text = "geniş"
        tablo.cell(0, 2).text = "dar"
    assert belge.docx_metni(word(kur)) == "geniş | dar"


def test_pdf_butun_sayfalari_okur():
    assert belge.pdf_metni(pdf("birinci sayfa", "ikinci sayfa")).split() == "birinci sayfa ikinci sayfa".split()


def test_sadece_duzenlemeye_kapali_pdf_okunur():
    veri = pdf("acik metin", parola="", sahip_parolasi="gizli")
    assert PdfReader(io.BytesIO(veri)).is_encrypted
    assert "acik metin" in belge.pdf_metni(veri)


@pytest.mark.parametrize("oku, veri, mesaj", [
    (belge.pdf_metni, b"%PDF bozuk", "açılamadı"),
    (belge.pdf_metni, b"", "açılamadı"),
    (belge.pdf_metni, pdf(""), "taranmış"),
    (belge.pdf_metni, pdf("x", parola="1234"), "parola korumalı"),
    (belge.docx_metni, b"PK bozuk", "açılamadı"),
    (belge.docx_metni, word(lambda d: None), "metin yok"),
])
def test_okunamayan_belge_anlasilir_hata_verir(oku, veri, mesaj):
    with pytest.raises(ValueError, match=mesaj):
        oku(veri)


def test_acilinca_dev_olan_word_reddedilir(monkeypatch):
    monkeypatch.setattr(belge, "EN_FAZLA_ACILMIS_BOYUT", 100)
    with pytest.raises(ValueError, match="çok büyük"):
        belge.docx_metni(word(lambda d: d.add_paragraph("a")))


def test_yuklenen_belge_aramada_bulunur(yukle):
    _, sonuc = yukle("Rapor.PDF", pdf("zurafa projesi"))
    assert sonuc["durum"] == "tamamlandi", sonuc["hata"]
    _, sonuc = yukle("notlar.docx", word(lambda d: d.add_paragraph("penguen modülü")))
    assert sonuc["durum"] == "tamamlandi", sonuc["hata"]
    assert arama.ara("zurafa")[0]["kaynak"] == "yuklenen/Rapor.PDF"
    assert arama.ara("penguen")[0]["kaynak"] == "yuklenen/notlar.docx"

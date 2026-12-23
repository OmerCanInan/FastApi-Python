"""PDF ve Word (.docx) dosyalarından düz metin çıkarır. Sonuç, .md dosyaları gibi parçalanır."""
import io
import zipfile

from docx import Document
from docx.table import Table
from pypdf import PdfReader

EN_FAZLA_ACILMIS_BOYUT = 200 * 1024 * 1024  # .docx bir zip'tir; açılınca belleği dolduracak dosyayı reddet


def _dolu_olmali(metin: str, mesaj: str) -> str:
    metin = metin.replace("\x00", "")  # Postgres metinde NUL karakteri kabul etmez
    if not metin.strip():
        raise ValueError(mesaj)
    return metin


def pdf_metni(veri: bytes) -> str:
    try:
        okuyucu = PdfReader(io.BytesIO(veri))
        # Sadece düzenlemeye karşı korunan PDF'ler boş parolayla açılır; açılmazsa 0 döner
        sifreli = okuyucu.is_encrypted and not okuyucu.decrypt("")
        sayfalar = [] if sifreli else [sayfa.extract_text() for sayfa in okuyucu.pages]
    except Exception as hata:  # bozuk PDF'lerde pypdf çok farklı hata türleri fırlatabiliyor
        raise ValueError("PDF açılamadı; dosya bozuk olabilir") from hata
    if sifreli:
        raise ValueError("PDF parola korumalı; parolasını kaldırıp yeniden yükle")
    return _dolu_olmali(
        "\n\n".join(sayfalar),
        "PDF'te okunabilir metin yok; taranmış belgeyse sayfaları görsel (.png, .jpg) olarak yükle",
    )


def _paragraf_metni(paragraf) -> str:
    metin = paragraf.text.strip()
    stil = (paragraf.style.name or "") if paragraf.style is not None else ""
    # Word başlıklarını markdown başlığına çevir: metin_parcala belgeyi başlıklardan böler
    if metin and (stil.startswith("Heading ") or stil == "Title"):
        seviye = stil.removeprefix("Heading ")
        return "#" * (int(seviye) if seviye.isdigit() else 1) + " " + metin
    if metin and stil.startswith("List"):
        return f"- {metin}"
    return metin


def _tablo_metni(tablo: Table) -> str:
    satirlar = []
    for satir in tablo.rows:
        hucreler = []
        onceki = None
        for hucre in satir.cells:
            if hucre._tc is not onceki:  # birleştirilmiş hücre her sütunda tekrar gelir, bir kez yaz
                hucreler.append(" ".join(hucre.text.split()))
            onceki = hucre._tc
        satirlar.append(" | ".join(hucreler))
    return "\n".join(satirlar)


def docx_metni(veri: bytes) -> str:
    try:
        with zipfile.ZipFile(io.BytesIO(veri)) as arsiv:
            boyut = sum(d.file_size for d in arsiv.infolist())
        if boyut <= EN_FAZLA_ACILMIS_BOYUT:
            # Paragraf ve tabloları belgedeki sırasıyla gez
            bolumler = [
                _tablo_metni(oge) if isinstance(oge, Table) else _paragraf_metni(oge)
                for oge in Document(io.BytesIO(veri)).iter_inner_content()
            ]
    except Exception as hata:
        raise ValueError("Word belgesi açılamadı; dosya bozuk veya parola korumalı olabilir") from hata
    if boyut > EN_FAZLA_ACILMIS_BOYUT:
        raise ValueError("Word belgesi çok büyük")
    return _dolu_olmali("\n\n".join(b for b in bolumler if b), "Word belgesinde okunabilir metin yok")

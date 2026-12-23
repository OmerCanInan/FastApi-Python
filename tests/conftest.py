"""Testlerin ortak hazırlığı.

Veritabanı gerçek (yerel Postgres + pgvector), yapay zekâ modelleri sahtedir: anahtar gerekmez, kota harcanmaz.

DİKKAT: Her testten önce tablolar BOŞALTILIR. Bu yüzden .env'deki DATABASE_URL asla kullanılmaz;
TEST_DATABASE_URL istenir ve sadece bu bilgisayardaki bir veritabanı kabul edilir.
"""
import hashlib
import importlib
import os
import sys
import types
from pathlib import Path
from urllib.parse import urlsplit

import pytest

TEST_DB = os.environ.get("TEST_DATABASE_URL", "")
if urlsplit(TEST_DB).hostname not in {"localhost", "127.0.0.1"}:
    pytest.exit(
        "Testler tabloları boşaltır, bu yüzden yerel bir TEST_DATABASE_URL ister. README'deki Testler bölümüne bak.",
        returncode=2,
    )

# load_dotenv var olan değişkenleri ezmez: burada yazılanlar .env'deki gerçek anahtarların önüne geçer
os.environ.update({
    "DATABASE_URL": TEST_DB,
    "S3_ENDPOINT": "http://localhost:9", "S3_REGION": "test", "S3_ACCESS_KEY": "test",
    "S3_SECRET_KEY": "test", "S3_BUCKET": "test",
    "GEMINI_API_KEY": "test", "GEMINI_MODEL_YAZAR": "yazar-model",
    "GEMINI_MODEL_HAFIF": "hafif-model", "GEMINI_MODEL_ELESTIRMEN": "hafif-model",
    "CLOUDFLARE_API_TOKEN": "test", "CLOUDFLARE_ACCOUNT_ID": "test", "CLOUDFLARE_GORSEL_MODELI": "test",
    "HAFTALIK_URETIM": "0",
})


def _sahte_vektorle(metinler: list[str]) -> list[list[float]]:
    """bge-m3 yerine: ortak kelimesi olan metinlerin vektörleri birbirine yakın çıkar."""
    sonuc = []
    for metin in metinler:
        vektor = [0.001] * 1024
        for kelime in metin.lower().split():
            vektor[int(hashlib.md5(kelime.encode()).hexdigest(), 16) % 1024] += 1
        sonuc.append(vektor)
    return sonuc


# torch gerektiren iki modül import edilmeden yerlerine sahteleri konur
_embed = types.ModuleType("content_creator.modeller.embed")
_embed.vektorle = _sahte_vektorle
_gorsel = types.ModuleType("content_creator.modeller.gorsel")
_gorsel.fotografi_acikla = lambda yol: "TÜR: uygulama"
_gorsel.modeli_bosalt = lambda: None
sys.modules[_embed.__name__] = _embed
sys.modules[_gorsel.__name__] = _gorsel

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from content_creator.altyapi.db import engine  # noqa: E402
from content_creator.api import dosyalar  # noqa: E402
from content_creator.main import app  # noqa: E402
from content_creator.modeller import llm  # noqa: E402
from content_creator.rag import alim  # noqa: E402
from content_creator.rag.arama import parcalari_kaydet  # noqa: E402
from content_creator.rag.ozetle import DosyaOzeti  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def tablolar():
    kok = Path(__file__).parent.parent
    ayar = Config(kok / "alembic.ini")
    ayar.set_main_option("script_location", str(kok / "migrations"))
    command.upgrade(ayar, "head")


@pytest.fixture(autouse=True)
def temiz_veri(tablolar):
    """Her test boş tablolar, bilinen bir stil profili ve iki kaynakla başlar."""
    llm._molada.clear()
    with engine.begin() as b:
        adlar = b.execute(text(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' "
            "AND tablename NOT IN ('alembic_version', 'stil_profili')"
        )).scalars().all()
        b.execute(text(f"TRUNCATE {', '.join(adlar)} RESTART IDENTITY CASCADE"))
        b.execute(text("UPDATE stil_profili SET ton = 'samimi', emoji = 'az', hashtag_sayisi = 2, "
                       "yasakli_ifadeler = ARRAY['devrim niteliğinde']"))
    parcalari_kaydet("rag/arama.py", ["Dosya: rag/arama.py\nDosya özeti: Hibrit arama yapar.\n\nRRF_K = 60"])
    parcalari_kaydet("README.md", ["Dosya: README.md\n\nproje içerik üretir"])


@pytest.fixture
def istemci():
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture
def sahte_llm(monkeypatch):
    """uretim/<modul>.py içindeki uret() yerine verilen fonksiyonu koyar; yapılan çağrıların listesini döndürür.

    cevapla(rol, icerik, sema, kacinci) bir şema nesnesi döndürür; Exception döndürürse hata fırlatılır.
    """
    def kur(modul: str, cevapla) -> list[dict]:
        cagrilar = []

        def uret(rol, icerik, sistem=None, sicaklik=0.7, sema=None, deneme=3):
            cagrilar.append({"rol": rol, "icerik": icerik, "sistem": sistem})
            sonuc = cevapla(rol, icerik, sema, len(cagrilar))
            if isinstance(sonuc, Exception):
                raise sonuc
            return sonuc

        monkeypatch.setattr(importlib.import_module(f"content_creator.uretim.{modul}"), "uret", uret)
        return cagrilar
    return kur


@pytest.fixture
def yukle(istemci, monkeypatch):
    monkeypatch.setattr(dosyalar.s3, "put_object", lambda **k: None)
    monkeypatch.setattr(dosyalar.s3, "delete_object", lambda **k: None)
    monkeypatch.setattr(alim, "dosya_ozetle", lambda kaynak, metin: DosyaOzeti(genel="g", fonksiyonlar=[]))

    def gonder(ad: str, veri: bytes) -> tuple[dict, dict]:
        cevap = istemci.post("/yukle", files={"dosya": (ad, veri)})
        assert cevap.status_code == 201, cevap.text
        return cevap.json(), istemci.get(f"/isler/{cevap.json()['is_id']}").json()
    return gonder

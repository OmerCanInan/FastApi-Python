"""Bozuk dosya ve isteklerde sistem anlaşılır davranmalı: 500 yok, patlayan iş yok."""
import json
from types import SimpleNamespace

import httpx
import psycopg
import pytest

from content_creator.altyapi.db import engine
from content_creator.api import dosyalar
from content_creator.modeller import llm
from content_creator.rag import ajan, alim, arama
from content_creator.rag.ozetle import DosyaOzeti

COK_BUYUK = 10**12
STIL = {"ton": "samimi", "emoji": "az", "hashtag_sayisi": 3, "yasakli_ifadeler": []}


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


@pytest.mark.parametrize("ad, veri", [
    ("iyi.py", b"def f():\n    return 1\n"),
    ("bozuk.py", b"def f(:\n"),
    ("yorum.py", b"# sadece yorum\n"),
    ("bom.py", "\ufeffx = 1\n".encode()),
    ("nul.txt", b"a\x00b"),
    ("bos.txt", b""),
    ("resim.png", b"sahte"),
])
def test_her_dosya_islenir(yukle, ad, veri):
    _, sonuc = yukle(ad, veri)
    assert sonuc["durum"] == "tamamlandi", sonuc["hata"]


@pytest.mark.parametrize("kodlama", ["utf-8", "utf-8-sig", "utf-16", "cp1254"])
def test_turkce_kodlamalar(kodlama):
    assert alim._metne_cevir("ğüşİ".encode(kodlama)) == "ğüşİ"


def test_yukle_ara_sil(istemci, yukle):
    dosya, _ = yukle("not.md", b"# baslik\nmetin")
    assert istemci.post("/yukle", files={"dosya": ("not.md", b"# baslik\nmetin")}).status_code == 409
    assert "yuklenen/not.md" in arama.kaynaklari_listele()
    assert istemci.delete(f"/dosyalar/{dosya['id']}").status_code == 204
    assert "yuklenen/not.md" not in arama.kaynaklari_listele()


@pytest.mark.parametrize("metot, yol, govde", [
    ("GET", f"/icerikler/{COK_BUYUK}", None),
    ("GET", f"/yol-haritalari/{COK_BUYUK}", None),
    ("DELETE", f"/dosyalar/{COK_BUYUK}", None),
    ("GET", "/isler/%00", None),
    ("GET", "/icerikler?limit=0", None),
    ("POST", "/icerikler", {"baslik": "a\x00bc", "platform": "x"}),
    ("POST", "/icerikler", {"baslik": "a\ud800bc", "platform": "x"}),
    ("POST", "/icerikler", {"baslik": "abc", "platform": "tiktok"}),
    ("POST", "/uretim", {"konu": "  a ", "platform": "x"}),
    ("POST", "/stil/ornekler", {"platform": "x", "metin": "kısa"}),
    ("PUT", "/stil", {**STIL, "hashtag_sayisi": 31}),
])
def test_gecersiz_istek_4xx_doner(istemci, metot, yol, govde):
    ek = {} if govde is None else {"content": json.dumps(govde), "headers": {"content-type": "application/json"}}
    assert 400 <= istemci.request(metot, yol, **ek).status_code < 500


@pytest.mark.parametrize("sorgu", ["", "' OR 1=1 --", "a & b | !c", ":*", "ve", "😀"])
def test_arama_garip_sorguda_patlamaz(sorgu):
    arama.ara(sorgu)


def test_kopan_veritabani_baglantisi_yenilenir(istemci):
    assert istemci.get("/stil").status_code == 200
    adres = engine.url.set(drivername="postgresql", database="postgres").render_as_string(hide_password=False)
    with psycopg.connect(adres, autocommit=True) as b:
        b.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = %s", [engine.url.database])
    assert istemci.get("/stil").status_code == 200


def test_sor_ag_hatasinda_503(istemci, monkeypatch):
    def kopuk(**k):
        raise httpx.ConnectError("x")
    monkeypatch.setattr(llm, "client", SimpleNamespace(models=SimpleNamespace(generate_content=kopuk)))
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    assert istemci.post("/sor", json={"soru": "RRF nedir"}).status_code == 503


def test_sor_agent_kaynaklariyla_cevaplar(istemci, monkeypatch):
    arama_cagrisi = SimpleNamespace(name="bilgi_ara", args={"sorgu": "RRF"})
    icerik = ajan.types.Content(role="model", parts=[])
    cevaplar = [
        SimpleNamespace(function_calls=[arama_cagrisi], candidates=[SimpleNamespace(content=icerik)]),
        SimpleNamespace(function_calls=None, text="RRF 60.\nKAYNAKLAR: 1, 99"),
    ]
    monkeypatch.setattr(ajan, "istek_at", lambda *a: cevaplar.pop(0))
    cevap = istemci.post("/sor", json={"soru": "RRF nedir"}).json()
    assert cevap["cevap"] == "RRF 60."
    assert len(cevap["kaynaklar"]) == 1  # olmayan 99 numaralı kaynak atılır
    assert cevap["istek_sayisi"] == 2

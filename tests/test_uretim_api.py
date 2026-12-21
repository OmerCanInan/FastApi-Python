"""POST /uretim, POST /gorseller ve yol haritası uç noktaları (uçtan uca, sahte modellerle)."""
import pytest
from yardimci import IYI_METIN, isi_bekle, iyi_plan, iyi_yazar

from content_creator.altyapi.isler import is_olustur
from content_creator.uretim import gorseller, yol_haritasi
from content_creator.uretim.gorsel_adimi import GorselPromptu

PLAN_ISTEGI = {"sure": "hafta", "platformlar": ["linkedin", "x", "x"], "gorsel": False}


@pytest.fixture
def sahte_gorsel(monkeypatch, sahte_llm):
    monkeypatch.setattr(gorseller, "gorsel_uret", lambda prompt, referanslar, tohum: f"{prompt}{tohum}".encode())
    monkeypatch.setattr(gorseller.s3, "put_object", lambda **k: None)
    sahte_llm("gorsel_adimi", lambda *a: GorselPromptu(prompt="a desk"))


def test_uretim_taslak_kaydeder(istemci, sahte_llm):
    sahte_llm("yazar", iyi_yazar)
    sonuc = isi_bekle(istemci, istemci.post("/uretim", json={"konu": "uzun konu " * 20, "platform": "x"}))
    assert sonuc["durum"] == "tamamlandi"
    icerik = istemci.get(f"/icerikler/{sonuc['sonuc']['icerik_id']}").json()
    assert icerik["metin"] == IYI_METIN
    assert icerik["durum"] == "taslak"
    assert len(icerik["baslik"]) <= 100


def test_uretim_hatasi_ise_yazilir(istemci, sahte_llm):
    sahte_llm("yazar", lambda *a: RuntimeError("günlük kotası doldu"))
    sonuc = isi_bekle(istemci, istemci.post("/uretim", json={"konu": "abc", "platform": "x"}))
    assert sonuc["durum"] == "hata"
    assert "kotası" in sonuc["hata"]
    assert istemci.get("/icerikler").json() == []


def test_gorsel_icerige_baglanir_ve_yenilenir(istemci, sahte_llm, sahte_gorsel):
    sahte_llm("yazar", iyi_yazar)
    sonuc = isi_bekle(istemci, istemci.post("/uretim", json={"konu": "RRF", "platform": "x", "gorsel": True}))
    icerik_id = sonuc["sonuc"]["icerik_id"]
    ilk = istemci.get(f"/icerikler/{icerik_id}").json()["gorsel_id"]
    assert istemci.get("/gorseller").json()[0]["icerik_id"] == icerik_id

    for _ in range(2):  # ikinci seferde birebir aynı görsel çıkar: yeni kayıt açılmaz, id'si kullanılır
        yeni = isi_bekle(istemci, istemci.post("/gorseller", json={"icerik_id": icerik_id, "tohum": 7}))
    assert istemci.get(f"/icerikler/{icerik_id}").json()["gorsel_id"] == yeni["sonuc"]["gorsel_id"] != ilk
    assert len(istemci.get("/gorseller").json()) == 2
    assert istemci.post("/gorseller", json={"icerik_id": 999}).status_code == 404


def test_gorsel_hatasi_metni_kaybettirmez(istemci, sahte_llm, sahte_gorsel, monkeypatch):
    def cok(*a, **k):
        raise RuntimeError("Cloudflare kapalı")
    monkeypatch.setattr(gorseller, "gorsel_uret", cok)
    sahte_llm("yazar", iyi_yazar)
    sonuc = isi_bekle(istemci, istemci.post("/uretim", json={"konu": "RRF", "platform": "x", "gorsel": True}))
    assert sonuc["durum"] == "tamamlandi"
    assert "Cloudflare kapalı" in sonuc["sonuc"]["uyarilar"][0]


def test_yol_haritasi_butun_ogeleri_uretir(istemci, sahte_llm):
    sahte_llm("planlayici", iyi_plan)
    sahte_llm("yazar", iyi_yazar)
    sonuc = isi_bekle(istemci, istemci.post("/yol-haritasi", json=PLAN_ISTEGI))
    assert sonuc["sonuc"]["uretilen"] == 6  # 3 gün x 2 platform (tekrar eden x atıldı)
    ozet = istemci.get("/yol-haritalari").json()[0]
    assert ozet["durum"] == "tamamlandi"
    ogeler = istemci.get(f"/yol-haritalari/{ozet['id']}").json()["ogeler"]
    assert len(ogeler) == 6 and all(o["icerik_id"] for o in ogeler)


def test_ayni_anda_tek_yol_haritasi(istemci):
    is_olustur("yol_haritasi")
    assert istemci.post("/yol-haritasi", json=PLAN_ISTEGI).status_code == 409
    assert istemci.get("/yol-haritalari").json() == []


def test_platformsuz_plan_reddedilir(istemci):
    cevap = istemci.post("/yol-haritasi", json={**PLAN_ISTEGI, "platformlar": []})
    assert cevap.status_code == 422
    assert cevap.json()["detail"][0]["loc"][-1] == "platformlar"


def test_bir_oge_basarisizsa_digerleri_surer(istemci, sahte_llm):
    sahte_llm("planlayici", iyi_plan)
    sahte_llm("yazar", lambda rol, icerik, *a: RuntimeError("x") if "konu 2" in icerik else iyi_yazar(rol, icerik, *a))
    sonuc = isi_bekle(istemci, istemci.post("/yol-haritasi", json=PLAN_ISTEGI))["sonuc"]
    assert sonuc["uretilen"] == 5 and len(sonuc["uyarilar"]) == 1


def test_ust_uste_hatada_kota_harcamayi_birakir(istemci, sahte_llm):
    sahte_llm("planlayici", iyi_plan)
    cagrilar = sahte_llm("yazar", lambda *a: RuntimeError("kota"))
    assert isi_bekle(istemci, istemci.post("/yol-haritasi", json=PLAN_ISTEGI))["durum"] == "hata"
    assert len(cagrilar) == 2
    assert istemci.get("/yol-haritalari").json()[0]["durum"] == "hata"


def test_kayit_acilamazsa_is_takili_kalmaz():
    with pytest.raises(Exception):
        yol_haritasi.yol_haritasi_hazirla("ay", ["x"], False)  # veritabanı bu süreyi reddeder
    yol_haritasi.yol_haritasi_hazirla("gun", ["x"], False)  # ZatenCalisiyor fırlatmamalı
    assert yol_haritasi.yarim_haritalari_kapat() == 1

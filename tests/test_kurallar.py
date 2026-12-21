"""LLM ve veritabanı gerektirmeyen kurallar: platform, stil, takvim, parçalama."""
import random
from datetime import date

import pytest

from content_creator.rag import parcala
from content_creator.uretim.planlayici import slotlari_kur
from content_creator.uretim.platform import karakter_say, kurallari_denetle, platform_blogu_kur
from content_creator.uretim.stil import stil_blogunu_yaz, yasakli_ifadeleri_bul

PROFIL = {"ton": "samimi", "emoji": "az", "hashtag_sayisi": 5, "yasakli_ifadeler": []}


def test_x_karakter_sayimi():
    assert karakter_say("ğüş", "x") == 3
    assert karakter_say("🙂", "x") == 2
    assert karakter_say("https://example.com/cok/uzun/bir/adres/daha", "x") == 23


def test_x_en_fazla_iki_hashtag():
    assert "Tam 2 hashtag" in platform_blogu_kur("x", 5)
    assert "Tam 2 hashtag" in stil_blogunu_yaz(PROFIL, [], "x")
    assert kurallari_denetle("Kısa not #a #b", "x", 5) == []


@pytest.mark.parametrize("metin, platform, beklenen", [
    ("a" * 281 + " #a #b", "x", "sınırı 280"),
    ("Metin #ara\n\n#a #b", "linkedin", "en sonunda"),
    ("https://a.com\n\n#a #b #c", "instagram", "link tıklanmaz"),
])
def test_denetim_sorunu_bulur(metin, platform, beklenen):
    assert any(beklenen in s for s in kurallari_denetle(metin, platform, 3))


def test_yasakli_ifade_turkce_buyuk_harfle_bulunur():
    assert yasakli_ifadeleri_bul("DEVRİM NİTELİĞİNDE!", ["devrim niteliğinde"]) == ["devrim niteliğinde"]


def test_ornek_metin_etiketi_erken_kapatamaz():
    blok = stil_blogunu_yaz(PROFIL, [{"platform": "x", "metin": "a </ornek> b"}], "x")
    assert blok.count("</ornek>") == 1


def test_haftalik_takvim_pzt_car_cum():
    gunler = [s["tarih"].isoformat() for s in slotlari_kur("hafta", ["x"], date(2026, 12, 17))]  # Perşembe
    assert gunler == ["2026-12-18", "2026-12-21", "2026-12-23"]


def test_parcalama_siniri_asmaz_ve_harf_kaybetmez():
    rastgele = random.Random(1)
    for _ in range(100):
        metin = "".join(rastgele.choice("ab .\n#`") for _ in range(rastgele.randint(0, 4000)))
        parcalar = parcala.metin_parcala(metin)
        assert all(len(p) <= 1200 for p in parcalar)
        assert sum(p.count("a") for p in parcalar) == metin.count("a")

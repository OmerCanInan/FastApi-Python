import time
from datetime import date, timedelta

from sqlalchemy import text
from yardimci import iyi_plan, iyi_yazar

from content_creator.altyapi.db import engine
from content_creator.altyapi.isler import son_isler
from content_creator.uretim import zamanlayici

BUGUN = date(2026, 12, 22)


def _plan_ekle(gun_once: int, sure: str = "hafta", durum: str = "tamamlandi", platform: str = "x") -> None:
    with engine.begin() as b:
        b.execute(
            text("INSERT INTO yol_haritalari (sure, platformlar, gorsel, baslangic, durum) "
                 "VALUES (:sure, :platformlar, false, :baslangic, :durum)"),
            {"sure": sure, "platformlar": [platform], "durum": durum,
             "baslangic": BUGUN - timedelta(days=gun_once)},
        )


def test_haftalik_plan_yoksa_calismaz():
    _plan_ekle(20, sure="gun")
    _plan_ekle(20, durum="hata")
    assert zamanlayici.zamani_gelen_plan(BUGUN) is None


def test_yedi_gun_dolunca_kullanicinin_platformlariyla_tekrarlar():
    _plan_ekle(6, platform="linkedin")
    assert zamanlayici.zamani_gelen_plan(BUGUN) is None
    assert zamanlayici.zamani_gelen_plan(BUGUN + timedelta(days=1))["platformlar"] == ["linkedin"]


def test_basarisiz_deneme_ertesi_gune_kalir():
    _plan_ekle(8)
    _plan_ekle(0, durum="hata")
    assert zamanlayici.zamani_gelen_plan(BUGUN) is None
    assert zamanlayici.zamani_gelen_plan(BUGUN + timedelta(days=1)) is not None


def test_zamani_gelince_uretir(sahte_llm):
    sahte_llm("planlayici", iyi_plan)
    sahte_llm("yazar", iyi_yazar)
    _plan_ekle(7)
    assert zamanlayici.haftalik_kontrol(BUGUN) is True
    assert son_isler()[0]["sonuc"]["uretilen"] == 3
    assert zamanlayici.haftalik_kontrol(BUGUN) is False


def test_dongu_hatada_olmez_ve_durdurulabilir(monkeypatch):
    kontroller = []

    def patla():
        kontroller.append(1)
        raise RuntimeError("veritabanı yok")

    monkeypatch.setenv("HAFTALIK_URETIM", "1")
    monkeypatch.setattr(zamanlayici, "ILK_BEKLEME", 0.01)
    monkeypatch.setattr(zamanlayici, "KONTROL_ARALIGI", 0.01)
    monkeypatch.setattr(zamanlayici, "haftalik_kontrol", patla)
    dur = zamanlayici.zamanlayiciyi_baslat()
    son = time.monotonic() + 5
    while len(kontroller) < 3 and time.monotonic() < son:
        time.sleep(0.01)
    dur.set()
    assert len(kontroller) >= 3

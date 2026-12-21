import pytest
from yardimci import IYI_METIN, ONAY, iyi_yazar

from content_creator.uretim.yazar import Elestiri, Taslak, gonderi_yaz


def test_iyi_taslak_ilk_turda_biter(sahte_llm):
    cagrilar = sahte_llm("yazar", iyi_yazar)
    sonuc = gonderi_yaz("RRF arama", "x", kaynak="README.md")
    assert sonuc["metin"] == IYI_METIN
    assert sonuc["uyarilar"] == []
    assert [c["rol"] for c in cagrilar] == ["yazar", "elestirmen"]
    assert sonuc["kaynaklar"][0] == "README.md"  # konunun kaynağı önce gelir
    assert "Tam 2 hashtag" in cagrilar[0]["sistem"]


def test_kod_sorunu_elestirmene_gitmeden_duzeltilir(sahte_llm):
    def cevapla(rol, icerik, sema, kacinci):
        if rol == "elestirmen":
            return ONAY
        return Taslak(metin="DEVRİM NİTELİĞİNDE" if kacinci == 1 else IYI_METIN)

    cagrilar = sahte_llm("yazar", cevapla)
    sonuc = gonderi_yaz("RRF", "x")
    assert sonuc["metin"] == IYI_METIN
    assert [c["rol"] for c in cagrilar] == ["yazar", "yazar", "elestirmen"]
    assert "Yasaklı ifade" in cagrilar[1]["icerik"]


def test_duzelmeyen_taslak_uyariyla_doner(sahte_llm):
    cagrilar = sahte_llm("yazar", lambda *a: Taslak(metin="a" * 400))
    sonuc = gonderi_yaz("RRF", "x")
    assert len(cagrilar) == 3
    assert len(sonuc["uyarilar"]) == 2  # uzunluk + hashtag


def test_elestirmen_hatasi_taslagi_kaybettirmez(sahte_llm):
    sahte_llm("yazar", lambda rol, *a: Taslak(metin=IYI_METIN) if rol == "yazar" else RuntimeError("x"))
    assert gonderi_yaz("RRF", "x")["metin"] == IYI_METIN


def test_duzeltme_turu_cokerse_ilk_taslak_kalir(sahte_llm):
    cevaplar = [Taslak(metin=IYI_METIN), Elestiri(uygun=False, sorunlar=["klişe"]), RuntimeError("kota")]
    sahte_llm("yazar", lambda rol, icerik, sema, kacinci: cevaplar[kacinci - 1])
    sonuc = gonderi_yaz("RRF", "x")
    assert sonuc["metin"] == IYI_METIN
    assert sonuc["uyarilar"] == ["klişe"]


def test_bos_metin_hata_verir(sahte_llm):
    sahte_llm("yazar", lambda *a: Taslak(metin=" "))
    with pytest.raises(ValueError):
        gonderi_yaz("RRF", "x")

"""Gemini istemcisinin hata, kota ve yedek model davranışı (gerçek istek atılmaz)."""
from types import SimpleNamespace

import httpx
import pytest
from yardimci import gemini_hatasi

from content_creator.modeller import llm

GUNLUK_KOTA = gemini_hatasi(429, [{"quotaId": "GenerateRequestsPerDayPerProject"}])


@pytest.fixture
def gemini(monkeypatch):
    """Sırayla verilecek cevapları kurar. Dönen: kullanılan modeller ve beklenen süreler."""
    def kur(*cevaplar):
        kuyruk, modeller, beklemeler = list(cevaplar), [], []

        def generate_content(model, contents, config):
            modeller.append(model)
            cevap = kuyruk.pop(0)
            if isinstance(cevap, Exception):
                raise cevap
            return SimpleNamespace(text=cevap)

        monkeypatch.setattr(llm, "client", SimpleNamespace(models=SimpleNamespace(generate_content=generate_content)))
        monkeypatch.setattr(llm.time, "sleep", beklemeler.append)
        return modeller, beklemeler
    return kur


@pytest.mark.parametrize("hatalar, beklenen", [
    ([gemini_hatasi(504)], ["yazar-model", "hafif-model"]),
    ([httpx.ReadTimeout("t")], ["yazar-model", "hafif-model"]),
    ([GUNLUK_KOTA], ["yazar-model", "hafif-model"]),
    ([gemini_hatasi(503)], ["yazar-model", "yazar-model"]),
    ([gemini_hatasi(503)] * 2, ["yazar-model", "yazar-model", "hafif-model"]),
])
def test_yetisemeyen_model_yerine_yedek(gemini, hatalar, beklenen):
    modeller, _ = gemini(*hatalar, "tamam")
    assert llm.uret("yazar", "x") == "tamam"
    assert modeller == beklenen


def test_mola_bitince_asil_modele_doner(gemini):
    modeller, _ = gemini(gemini_hatasi(504), "a", "b", "c")
    llm.uret("yazar", "x")
    llm.uret("yazar", "x")
    llm._molada.clear()
    llm.uret("yazar", "x")
    assert modeller == ["yazar-model", "hafif-model", "hafif-model", "yazar-model"]


def test_dakikalik_kotada_googlein_dedigi_kadar_bekler(gemini):
    _, beklemeler = gemini(gemini_hatasi(429, [{"retryDelay": "17s"}]), "tamam")
    assert llm.uret("hafif", "x") == "tamam"
    assert beklemeler == [18]


def test_yedegin_de_kotasi_biterse_beklemeden_durur(gemini):
    _, beklemeler = gemini(GUNLUK_KOTA, GUNLUK_KOTA)
    with pytest.raises(RuntimeError, match="günlük"):
        llm.uret("yazar", "x")
    assert beklemeler == []


def test_dusunme_seviyesi_sadece_gemini_3_yazarda(monkeypatch):
    monkeypatch.setitem(llm.LLM_MODELLERI, "yazar", "gemini-3.8-flash")
    assert llm._ayar_kur("yazar", "gemini-3.8-flash", None, 0.7, None).thinking_config.thinking_level == "LOW"
    assert llm._ayar_kur("yazar", "hafif-model", None, 0.7, None).thinking_config is None

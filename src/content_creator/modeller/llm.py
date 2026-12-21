import os
import re
import time

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

load_dotenv()

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(
        timeout=60_000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)

LLM_MODELLERI = {
    "yazar": os.environ["GEMINI_MODEL_YAZAR"],
    "hafif": os.environ["GEMINI_MODEL_HAFIF"],
    "elestirmen": os.environ["GEMINI_MODEL_ELESTIRMEN"],
}

TEKRAR_DENENEBILIR = {429, 500, 502, 503, 504}

# Arka plan işlerinde (uzun gönderi yazma) model 60 saniyeden uzun düşünebiliyor
UZUN_ISTEK = types.HttpOptions(timeout=120_000, retry_options=types.HttpRetryOptions(attempts=1))


def _json_ayikla(metin: str) -> str:
    metin = metin.strip()
    if metin.startswith("```"):
        metin = metin.split("\n", 1)[1]
    if metin.endswith("```"):
        metin = metin[:-3]
    return metin.strip()


def _bekleme_suresi(hata: errors.APIError, deneme_no: int) -> float | None:
    """Tekrar denemeden önce kaç saniye beklenecek? None: beklemek işe yaramaz (günlük kota bitti)."""
    if hata.code != 429:
        return 2 ** deneme_no
    ayrinti = str(hata.details)
    if "PerDay" in ayrinti:
        return None
    # Dakikalık kota: Google kaç saniye sonra denememiz gerektiğini "retryDelay" alanında söylüyor
    eslesme = re.search(r"retryDelay\W+(\d+)", ayrinti)
    return min(max(int(eslesme.group(1)) + 1, 5), 60) if eslesme else 20


def _hata_ozeti(hata: Exception, deneme: int) -> str:
    """Web arayüzünde de görünen kısa mesaj; ayrıntı terminaldeki hata zincirinde kalır."""
    kod = hata.code if isinstance(hata, errors.APIError) else "bağlantı hatası"
    return f"Gemini {deneme} denemede de cevap vermedi ({kod}), biraz sonra tekrar dene"


def uret(rol: str, icerik: str, sistem: str | None = None,
         sicaklik: float = 0.7, sema: type[BaseModel] | None = None,
         deneme: int = 3):
    ayar = types.GenerateContentConfig(
        system_instruction=sistem,
        temperature=sicaklik,
        response_mime_type="application/json" if sema else None,
        response_schema=sema,
        http_options=UZUN_ISTEK,
    )
    son_hata = None
    for i in range(deneme):
        try:
            cevap = client.models.generate_content(
                model=LLM_MODELLERI[rol], contents=icerik, config=ayar
            )
            if not cevap.text:
                sebep = cevap.candidates[0].finish_reason if cevap.candidates else "aday yok"
                raise ValueError(f"Model boş cevap döndü. Sebep: {sebep}")
            if sema is None:
                return cevap.text
            try:
                return sema.model_validate_json(_json_ayikla(cevap.text))
            except ValidationError:
                raise ValueError(f"Cevap şemaya uymadı: {cevap.text!r}")
        except errors.APIError as hata:
            if hata.code not in TEKRAR_DENENEBILIR:
                raise
            son_hata = hata
            bekleme = _bekleme_suresi(hata, i)
            if bekleme is None:
                raise RuntimeError("Gemini günlük kotası doldu, yarın tekrar dene") from hata
        except httpx.TransportError as hata:  # zaman aşımı veya bağlantı kopması
            son_hata = hata
            bekleme = 2 ** i
        if i < deneme - 1:  # son denemeden sonra beklemenin anlamı yok
            time.sleep(bekleme)
    raise RuntimeError(_hata_ozeti(son_hata, deneme)) from son_hata


def istek_at(rol: str, icerik, ayar: types.GenerateContentConfig, deneme: int = 3):
    """Agent isteği. Kullanıcı ekranda beklediği için kota beklemesi uret()'teki gibi uzun değil."""
    son_hata = None
    for i in range(deneme):
        try:
            return client.models.generate_content(
                model=LLM_MODELLERI[rol], contents=icerik, config=ayar
            )
        except errors.APIError as hata:
            if hata.code not in TEKRAR_DENENEBILIR:
                raise
            son_hata = hata
        except httpx.TransportError as hata:  # zaman aşımı veya bağlantı kopması
            son_hata = hata
        if i < deneme - 1:
            time.sleep(2 ** i)
    raise RuntimeError(_hata_ozeti(son_hata, deneme)) from son_hata

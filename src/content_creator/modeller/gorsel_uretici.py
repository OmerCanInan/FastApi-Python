import base64
import io
import os
import time

import httpx
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

HESAP = os.environ["CLOUDFLARE_ACCOUNT_ID"]
TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
MODEL = os.environ["CLOUDFLARE_GORSEL_MODELI"]
ADRES = f"https://api.cloudflare.com/client/v4/accounts/{HESAP}/ai/run/{MODEL}"
TEKRAR_DENENEBILIR = {429, 500, 502, 503, 504}


def _hata_mesaji(yanit: httpx.Response) -> str:
    try:
        hatalar = yanit.json().get("errors", [])
    except ValueError:
        return yanit.text
    return "; ".join(f"{h.get('code')}: {h.get('message')}" for h in hatalar) or yanit.text


def _referans_hazirla(yol: str, sinir: int = 512) -> bytes:
    goruntu = Image.open(yol).convert("RGB")
    goruntu.thumbnail((sinir - 1, sinir - 1))
    tampon = io.BytesIO()
    goruntu.save(tampon, format="JPEG", quality=90)
    return tampon.getvalue()


def gorsel_uret(prompt: str, genislik: int = 1024, yukseklik: int = 1024,
                guidance: float | None = 7.0, referanslar: list[str] | None = None,
                tohum: int | None = None, deneme: int = 3) -> bytes:
    alanlar = {
        "prompt": (None, prompt),
        "width": (None, str(genislik)),
        "height": (None, str(yukseklik)),
    }
    if guidance is not None:
        alanlar["guidance"] = (None, str(guidance))
    if tohum is not None:
        alanlar["seed"] = (None, str(tohum))

    referanslar = referanslar or []
    if len(referanslar) > 4:
        raise ValueError("En fazla 4 referans görsel verilebilir")
    for i, yol in enumerate(referanslar):
        alanlar[f"input_image_{i}"] = (f"referans{i}.jpg", _referans_hazirla(yol), "image/jpeg")

    son_hata = ""
    for i in range(deneme):
        try:
            yanit = httpx.post(
                ADRES, headers={"Authorization": f"Bearer {TOKEN}"}, files=alanlar, timeout=60
            )
        except httpx.TimeoutException:
            son_hata = "zaman aşımı (60 sn)"
            time.sleep(2 ** i)
            continue
        if yanit.status_code == 200:
            return base64.b64decode(yanit.json()["result"]["image"])
        son_hata = f"{yanit.status_code} - {_hata_mesaji(yanit)}"
        if yanit.status_code not in TEKRAR_DENENEBILIR:
            break
        time.sleep(2 ** i)
    raise RuntimeError(f"Görsel üretilemedi: {son_hata}")

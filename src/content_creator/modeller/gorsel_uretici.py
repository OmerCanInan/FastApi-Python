import base64
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

HESAP = os.environ["CLOUDFLARE_ACCOUNT_ID"]
TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]
MODEL = os.environ["CLOUDFLARE_GORSEL_MODELI"]
ADRES = f"https://api.cloudflare.com/client/v4/accounts/{HESAP}/ai/run/{MODEL}"

def gorsel_uret(prompt: str, genislik: int = 1024, yukseklik: int = 1024,
                guidance: float | None = 7.0) -> bytes:
    alanlar = {
        "prompt": (None, prompt),
        "width": (None, str(genislik)),
        "height": (None, str(yukseklik)),
    }
    if guidance is not None:
        alanlar["guidance"] = (None, str(guidance))
    yanit = httpx.post(
        ADRES,
        headers={"Authorization": f"Bearer {TOKEN}"},
        files=alanlar,
        timeout=60,
    )
    yanit.raise_for_status()
    return base64.b64decode(yanit.json()["result"]["image"])
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError

from content_creator.altyapi.isler import yarim_kalanlari_kapat
from content_creator.api import dosyalar, gorseller, icerikler, isler, sor, stil, uretim, yol_haritasi
from content_creator.api.arayuz import arayuzu_ekle
from content_creator.uretim.yol_haritasi import yarim_haritalari_kapat
from content_creator.uretim.zamanlayici import zamanlayiciyi_baslat

# Tarayıcıdaki web arayüzünün hangi adreslerden istek atabileceği (.env: virgülle ayrılmış liste)
CORS_ADRESLERI = [
    a.strip()
    for a in os.environ.get("CORS_ADRESLERI", "http://localhost:5500,http://127.0.0.1:5500").split(",")
    if a.strip()
]


@asynccontextmanager
async def yasam_dongusu(app: FastAPI):
    yarim_kalanlari_kapat()  # önceki çalışmada yarıda kalan işler "hata" olsun
    yarim_haritalari_kapat()
    zamanlayici = zamanlayiciyi_baslat()  # haftalık otomatik üretim
    yield
    zamanlayici.set()


app = FastAPI(title="Content Creator API", lifespan=yasam_dongusu)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ADRESLERI,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(icerikler.router)
app.include_router(dosyalar.router)
app.include_router(sor.router)
app.include_router(isler.router)
app.include_router(gorseller.router)
app.include_router(stil.router)
app.include_router(uretim.router)
app.include_router(yol_haritasi.router)
arayuzu_ekle(app)  # /web


@app.exception_handler(DataError)
@app.exception_handler(UnicodeEncodeError)
def gecersiz_veri(istek: Request, hata: Exception) -> JSONResponse:
    """Veritabanının kabul etmediği değer (ör. NUL karakteri): 500 yerine anlaşılır bir 422."""
    return JSONResponse(status_code=422, content={"detail": "Gönderilen veri geçersiz karakter veya değer içeriyor"})


@app.get("/", tags=["Sağlık"])
def saglik() -> dict:
    return {"durum": "çalışıyor"}

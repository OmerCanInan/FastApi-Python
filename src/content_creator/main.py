import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from content_creator.api import dosyalar, icerikler, sor

# Tarayıcıdaki web arayüzünün hangi adreslerden istek atabileceği (.env: virgülle ayrılmış liste)
CORS_ADRESLERI = [
    a.strip()
    for a in os.environ.get("CORS_ADRESLERI", "http://localhost:5500,http://127.0.0.1:5500").split(",")
    if a.strip()
]

app = FastAPI(title="Content Creator API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ADRESLERI,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(icerikler.router)
app.include_router(dosyalar.router)
app.include_router(sor.router)


@app.get("/", tags=["Sağlık"])
def saglik() -> dict:
    return {"durum": "çalışıyor"}

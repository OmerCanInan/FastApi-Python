"""Web arayüzünü (web/ klasörü) backend'in kendisinden sunar: http://localhost:8000/web

Sayfa ve API aynı adreste olduğu için Live Server'a ve CORS ayarına gerek kalmaz.
"""
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles

WEB_KLASORU = Path(__file__).resolve().parents[3] / "web"

# web/js/ayarlar.js yerine geçer: API adresi, sayfanın açıldığı adresin aynısıdır
AYARLAR_JS = "window.AYARLAR = { API_URL: location.origin, MOCK: false };\n"


class GuncelDosyalar(StaticFiles):
    """Tarayıcı her açılışta dosyanın değişip değişmediğini sorar; git pull sonrası eski sayfa görünmez."""

    def file_response(self, *args, **kwargs) -> Response:
        cevap = super().file_response(*args, **kwargs)
        cevap.headers["Cache-Control"] = "no-cache"
        return cevap


def arayuzu_ekle(app: FastAPI) -> None:
    if not WEB_KLASORU.is_dir():  # sadece paket kurulmuşsa web/ olmayabilir; API yine çalışsın
        return

    @app.get("/web/js/ayarlar.js", include_in_schema=False)  # mount'tan önce: ilk eşleşen kazanır
    def ayarlar() -> Response:
        return Response(AYARLAR_JS, media_type="text/javascript", headers={"Cache-Control": "no-cache"})

    app.mount("/web", GuncelDosyalar(directory=WEB_KLASORU, html=True), name="web")

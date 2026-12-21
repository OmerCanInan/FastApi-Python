"""Birden fazla test dosyasının kullandığı hazır model cevapları."""
from google.genai import errors

from content_creator.uretim.planlayici import PlanCevabi, PlanOgesi
from content_creator.uretim.yazar import Elestiri, Taslak

IYI_METIN = "Hibrit aramada RRF kullandım.\n\n#python #rag"
ONAY = Elestiri(uygun=True, sorunlar=[])


def iyi_yazar(rol, icerik, sema, kacinci):
    return Taslak(metin=IYI_METIN) if rol == "yazar" else ONAY


def iyi_plan(rol, icerik, sema, kacinci):
    slot_sayisi = icerik.split("Aday kaynaklar")[0].count(" - ")
    return PlanCevabi(ogeler=[
        PlanOgesi(slot=i, konu=f"konu {i}", kaynak="README.md") for i in range(1, slot_sayisi + 1)
    ])


def gemini_hatasi(kod: int, ayrinti: list | None = None) -> errors.APIError:
    return errors.APIError(kod, {"error": {"message": "m", "status": "S", "details": ayrinti or []}})


def isi_bekle(istemci, cevap) -> dict:
    """202 cevabındaki işin son hali (TestClient arka plan görevlerini cevaptan önce bitirir)."""
    assert cevap.status_code == 202, cevap.text
    return istemci.get(f"/isler/{cevap.json()['is_id']}").json()

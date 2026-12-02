from fastapi import APIRouter, HTTPException

from content_creator.api.semalar import SoruCevabi, SoruGirdi
from content_creator.rag.cevap import cevapla

router = APIRouter(tags=["Soru"])


@router.post("/sor")
def sor(girdi: SoruGirdi) -> SoruCevabi:
    try:
        sonuc = cevapla(girdi.soru)
    except (RuntimeError, ValueError):
        raise HTTPException(status_code=503, detail="Model şu an cevap veremiyor, biraz sonra dene")
    return SoruCevabi(**sonuc)

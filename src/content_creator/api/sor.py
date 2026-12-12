from fastapi import APIRouter, HTTPException
from google.genai import errors

from content_creator.api.semalar import SoruCevabi, SoruGirdi
from content_creator.rag.ajan import ajan_cevapla

router = APIRouter(tags=["Soru"])


@router.post("/sor")
def sor(girdi: SoruGirdi) -> SoruCevabi:
    try:
        sonuc = ajan_cevapla(girdi.soru)
    except (RuntimeError, ValueError, errors.APIError):
        raise HTTPException(status_code=503, detail="Model şu an cevap veremiyor, biraz sonra dene")
    return SoruCevabi(**sonuc)

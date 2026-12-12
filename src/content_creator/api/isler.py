from fastapi import APIRouter, HTTPException

from content_creator.altyapi.isler import is_getir, son_isler
from content_creator.api.semalar import Is

router = APIRouter(prefix="/isler", tags=["İşler"])


@router.get("")
def isleri_listele() -> list[Is]:
    return [Is(**i) for i in son_isler(20)]


@router.get("/{is_id}")
def is_durumu(is_id: str) -> Is:
    satir = is_getir(is_id)
    if satir is None:
        raise HTTPException(status_code=404, detail="İş bulunamadı")
    return Is(**satir)

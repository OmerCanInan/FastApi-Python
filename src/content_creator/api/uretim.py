from fastapi import APIRouter, BackgroundTasks

from content_creator.altyapi.isler import calistir, is_olustur
from content_creator.api.semalar import IsBasladi, UretimGirdi
from content_creator.uretim.icerik import icerik_uret

router = APIRouter(prefix="/uretim", tags=["Üretim"])


@router.post("", status_code=202)  # 202: istek kabul edildi, iş arka planda sürüyor
def uretim_baslat(girdi: UretimGirdi, arka_plan: BackgroundTasks) -> IsBasladi:
    is_id = is_olustur("uretim")
    arka_plan.add_task(calistir, is_id, icerik_uret, girdi.konu, girdi.platform, girdi.gorsel)
    return IsBasladi(is_id=is_id)

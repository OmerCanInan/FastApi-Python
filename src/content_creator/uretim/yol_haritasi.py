"""Yol haritası (D4): planlayıcının (D1) konu takvimini kaydeder ve her öğe için içerik üretir."""
from datetime import date

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from content_creator.altyapi.db import engine
from content_creator.altyapi.isler import Ilerle, is_olustur
from content_creator.uretim.icerik import icerik_uret
from content_creator.uretim.planlayici import plan_kur

UST_USTE_HATA_SINIRI = 2  # bu kadar öğe art arda başarısızsa (ör. kota bitti) kalanları deneme


class ZatenCalisiyor(Exception):
    """Aynı anda sadece bir yol haritası işi çalışabilir."""


def yol_haritasi_hazirla(sure: str, platformlar: list[str], gorsel: bool,
                         bugun: date | None = None) -> tuple[str, int]:
    """İşi ve boş yol haritası kaydını açar. Dönen: (is_id, yol_haritasi_id)."""
    try:
        # Kayıt önce, iş sonra açılır: iş açılamazsa (çalışan var) kayıt da geri alınır,
        # kayıt açılamazsa ortada sonsuza kadar "bekliyor" kalan bir iş olmaz
        with engine.begin() as b:
            yol_haritasi_id = b.execute(
                text("INSERT INTO yol_haritalari (sure, platformlar, gorsel, baslangic) "
                     "VALUES (:sure, :platformlar, :gorsel, :baslangic) RETURNING id"),
                {"sure": sure, "platformlar": platformlar, "gorsel": gorsel,
                 "baslangic": bugun or date.today()},
            ).scalar_one()
            is_id = is_olustur("yol_haritasi")
    except IntegrityError as hata:
        if "isler_tek_yol_haritasi_idx" in str(hata):
            raise ZatenCalisiyor from None
        raise
    return is_id, yol_haritasi_id


def _durum_yaz(yol_haritasi_id: int, durum: str) -> None:
    with engine.begin() as b:
        b.execute(text("UPDATE yol_haritalari SET durum = :durum WHERE id = :id"),
                  {"durum": durum, "id": yol_haritasi_id})


def _ogeleri_kaydet(yol_haritasi_id: int, plan: list[dict]) -> list[int]:
    with engine.begin() as b:
        return [
            b.execute(
                text("INSERT INTO yol_haritasi_ogeleri (yol_haritasi_id, tarih, platform, konu, kaynak) "
                     "VALUES (:yol_haritasi_id, :tarih, :platform, :konu, :kaynak) RETURNING id"),
                {**oge, "yol_haritasi_id": yol_haritasi_id},
            ).scalar_one()
            for oge in plan
        ]


def _uret(harita: dict, ilerle: Ilerle) -> dict:
    ilerle("Plan yapılıyor", 5)
    plan = plan_kur(harita["sure"], harita["platformlar"], harita["baslangic"])
    oge_idleri = _ogeleri_kaydet(harita["id"], plan)  # içerikler bitmeden de takvim görünür

    uretilen, uyarilar, ust_uste_hata = 0, [], 0
    for sira, (oge_id, oge) in enumerate(zip(oge_idleri, plan, strict=True), start=1):
        yuzde = 10 + 88 * (sira - 1) // len(plan)
        etiket = f"{sira}/{len(plan)} içerik"
        ilerle(f"{etiket} hazırlanıyor", yuzde)
        try:
            sonuc = icerik_uret(
                oge["konu"], oge["platform"], harita["gorsel"],
                # İç adımın adını göster ama yüzdeyi bütün plana göre tut
                ilerle=lambda asama, _, e=etiket, y=yuzde: ilerle(f"{e}: {asama}", y),
                kaynak=oge["kaynak"],
            )
        except Exception as hata:  # bir öğe başarısız olunca diğerleri devam etsin
            uyarilar.append(f"{oge['tarih']} {oge['platform']}: {hata}")
            ust_uste_hata += 1
            if ust_uste_hata >= UST_USTE_HATA_SINIRI:
                break
            continue
        ust_uste_hata = 0
        uretilen += 1
        with engine.begin() as b:
            b.execute(text("UPDATE yol_haritasi_ogeleri SET icerik_id = :icerik_id WHERE id = :id"),
                      {"icerik_id": sonuc["icerik_id"], "id": oge_id})
        uyarilar += [f"{oge['tarih']} {oge['platform']}: {u}" for u in sonuc["uyarilar"]]

    if uretilen == 0:
        raise RuntimeError("Hiç içerik üretilemedi. " + " | ".join(uyarilar))
    return {"yol_haritasi_id": harita["id"], "uretilen": uretilen, "toplam": len(plan), "uyarilar": uyarilar}


def yol_haritasi_gorevi(yol_haritasi_id: int, ilerle: Ilerle) -> dict:
    """Arka plan görevi: planla, sonra sırayla üret."""
    with engine.connect() as b:
        harita = dict(b.execute(
            text("SELECT * FROM yol_haritalari WHERE id = :id"), {"id": yol_haritasi_id}
        ).one()._mapping)
    try:
        sonuc = _uret(harita, ilerle)
    except Exception:
        _durum_yaz(yol_haritasi_id, "hata")
        raise  # calistir() hatayı isler tablosuna yazar
    _durum_yaz(yol_haritasi_id, "tamamlandi")
    return sonuc


def yarim_haritalari_kapat() -> int:
    """Sunucu kapanırken yarıda kalan yol haritalarını hata olarak işaretler (açılışta çağrılır)."""
    with engine.begin() as b:
        return b.execute(
            text("UPDATE yol_haritalari SET durum = 'hata' WHERE durum = 'calisiyor'")
        ).rowcount

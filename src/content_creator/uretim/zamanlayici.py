"""Haftalık otomatik üretim (E2): son haftalık planın üstünden 7 gün geçince aynı ayarlarla yenisini başlatır.

Platformları ve görsel seçimini sistem değil kullanıcı belirler: son başarılı haftalık plan tekrarlanır.
Hiç haftalık plan başlatılmadıysa hiçbir şey yapmaz. Kapatmak için .env: HAFTALIK_URETIM=0
"""
import os
import threading
from datetime import date, timedelta

from sqlalchemy import text

from content_creator.altyapi.db import engine
from content_creator.altyapi.isler import calistir
from content_creator.uretim.yol_haritasi import ZatenCalisiyor, yol_haritasi_gorevi, yol_haritasi_hazirla

ILK_BEKLEME = 60          # açılıştan sonra ilk kontrole kadar (saniye)
KONTROL_ARALIGI = 3600    # sonraki kontroller arası (saniye)


def zamani_gelen_plan(bugun: date) -> dict | None:
    """Tekrarlanacak planı döndürür; zamanı gelmediyse None."""
    with engine.connect() as b:
        # Başarılı sayılan: tamamlanmış ya da yarıda kalsa bile en az bir içerik üretmiş plan
        son = b.execute(text("""
            SELECT platformlar, gorsel, baslangic FROM yol_haritalari h
            WHERE sure = 'hafta' AND (durum = 'tamamlandi' OR EXISTS (
                SELECT 1 FROM yol_haritasi_ogeleri o
                WHERE o.yol_haritasi_id = h.id AND o.icerik_id IS NOT NULL))
            ORDER BY id DESC LIMIT 1
        """)).first()
        if son is None or bugun < son.baslangic + timedelta(days=7):
            return None
        # Bugün zaten denendiyse (başarısız olsa da) yarını bekle: her saat kota harcamasın
        denendi = b.execute(
            text("SELECT EXISTS (SELECT 1 FROM yol_haritalari WHERE sure = 'hafta' AND baslangic = :bugun)"),
            {"bugun": bugun},
        ).scalar()
    return None if denendi else dict(son._mapping)


def haftalik_kontrol(bugun: date | None = None) -> bool:
    """Zamanı geldiyse planı bu iş parçacığında çalıştırır. Dönen: plan başlatıldı mı."""
    bugun = bugun or date.today()
    plan = zamani_gelen_plan(bugun)
    if plan is None:
        return False
    try:
        is_id, yol_haritasi_id = yol_haritasi_hazirla("hafta", plan["platformlar"], plan["gorsel"], bugun)
    except ZatenCalisiyor:
        return False  # kullanıcı şu an elle başlatmış; sonraki kontrolde tekrar bakılır
    print(f"Haftalık otomatik üretim başladı (yol haritası #{yol_haritasi_id})")
    calistir(is_id, yol_haritasi_gorevi, yol_haritasi_id)
    return True


def _dongu(dur: threading.Event) -> None:
    bekleme = ILK_BEKLEME
    while not dur.wait(bekleme):  # dur.set() çağrılınca hemen True döner ve döngü biter
        try:
            haftalik_kontrol()
        except Exception as hata:  # ör. veritabanına ulaşılamadı: döngü ölmesin, sonra tekrar dene
            print(f"Haftalık kontrol başarısız: {hata.__class__.__name__}: {hata}")
        bekleme = KONTROL_ARALIGI


def zamanlayiciyi_baslat() -> threading.Event:
    """Arka plan döngüsünü başlatır; dönen Event'in set() metodu döngüyü durdurur."""
    dur = threading.Event()
    if os.environ.get("HAFTALIK_URETIM", "1") != "0":
        # daemon: sunucu kapanırken bu iş parçacığının bitmesi beklenmez
        threading.Thread(target=_dongu, args=(dur,), daemon=True, name="haftalik-uretim").start()
    return dur

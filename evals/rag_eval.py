import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel

from content_creator.modeller.llm import uret
from content_creator.rag.ajan import ajan_cevapla
from content_creator.rag.cevap import cevapla

YOK = "bilgi tabanında bu bilgi yok"
BEKLEME = 8
SONUC_KLASORU = Path("evals/sonuclar")


class HakemKarari(BaseModel):
    dogru: bool
    gerekce: str


HAKEM_SISTEM = (
    "Sen titiz bir değerlendiricisin. Sana bir soru, beklenen cevap ve modelin cevabı verilecek.\n"
    "Modelin cevabı beklenen cevaptaki temel bilgiyi (sayılar, adlar, kurallar) doğru "
    "içeriyorsa dogru=true, eksik veya yanlışsa dogru=false yaz. "
    "Fazladan doğru bilgi hata sayılmaz.\n"
    "gerekce alanına tek cümlelik Türkçe bir açıklama yaz."
)


def cevap_dogru_mu(soru: str, beklenen: str, cevap: str) -> tuple[bool, str]:
    karar = uret(
        "hafif",
        f"Soru: {soru}\nBeklenen: {beklenen}\nModelin cevabı: {cevap}",
        sistem=HAKEM_SISTEM,
        sicaklik=0.0,
        sema=HakemKarari,
    )
    return karar.dogru, karar.gerekce


def kaynak_dogru_mu(beklenen: str | list[str] | None, kaynaklar: list[str]) -> bool:
    if beklenen is None:
        return not kaynaklar
    if isinstance(beklenen, str):
        beklenen = [beklenen]
    bulunan_dosyalar = {k.split(" #")[0] for k in kaynaklar}
    return all(dosya in bulunan_dosyalar for dosya in beklenen)


def workflow_cevapla(soru: str) -> dict:
    sonuc = cevapla(soru)
    return {**sonuc, "aramalar": [soru], "istek_sayisi": 1}


YONTEMLER = {"workflow": workflow_cevapla, "ajan": ajan_cevapla}


def main() -> None:
    ayrac = argparse.ArgumentParser(description="RAG eval: workflow ile agent'ı aynı sorularda ölçer")
    ayrac.add_argument("--yontem", choices=YONTEMLER, default="workflow")
    ayrac.add_argument("--bekleme", type=float, default=BEKLEME, help="sorular arası bekleme (sn)")
    args = ayrac.parse_args()
    cevapla_fn = YONTEMLER[args.yontem]

    sorular = json.loads(Path("evals/rag_sorular.json").read_text(encoding="utf-8"))
    kayitlar = []

    for i, s in enumerate(sorular, start=1):
        baslangic = time.perf_counter()
        try:
            sonuc = cevapla_fn(s["soru"])
            sure = time.perf_counter() - baslangic
            if s["kaynak"] is None:
                cevap_ok, gerekce = YOK in sonuc["cevap"].lower(), "cevapsız soru"
            else:
                cevap_ok, gerekce = cevap_dogru_mu(s["soru"], s["beklenen"], sonuc["cevap"])
            kaynak_ok = kaynak_dogru_mu(s["kaynak"], sonuc["kaynaklar"])
        except Exception as hata:
            sure = time.perf_counter() - baslangic
            sonuc, cevap_ok, kaynak_ok, gerekce = None, False, False, f"hata: {hata}"

        ok = cevap_ok and kaynak_ok
        kayitlar.append({
            "no": i,
            "soru": s["soru"],
            "dogru": ok,
            "cevap_ok": cevap_ok,
            "kaynak_ok": kaynak_ok,
            "gerekce": gerekce,
            "sure_sn": round(sure, 2),
            "istek_sayisi": sonuc["istek_sayisi"] if sonuc else 0,
            "aramalar": sonuc["aramalar"] if sonuc else [],
            "cevap": sonuc["cevap"] if sonuc else None,
            "kaynaklar": sonuc["kaynaklar"] if sonuc else [],
        })

        print(f"{'✅' if ok else '❌'} {i:2}. {s['soru']}  ({sure:.1f} sn, {kayitlar[-1]['istek_sayisi']} istek)")
        if not ok:
            print(f"     cevap ok: {cevap_ok} | kaynak ok: {kaynak_ok} | {gerekce}")
            if sonuc:
                print(f"     cevap: {sonuc['cevap']}")
                print(f"     kaynaklar: {sonuc['kaynaklar']}")
        time.sleep(args.bekleme)

    gecen = sum(k["dogru"] for k in kayitlar)
    toplam_istek = sum(k["istek_sayisi"] for k in kayitlar)
    ort_sure = sum(k["sure_sn"] for k in kayitlar) / len(kayitlar)
    ozet = {
        "yontem": args.yontem,
        "tarih": datetime.now().isoformat(timespec="seconds"),
        "gecen": gecen,
        "toplam": len(kayitlar),
        "toplam_istek": toplam_istek,
        "ortalama_sure_sn": round(ort_sure, 2),
    }

    SONUC_KLASORU.mkdir(parents=True, exist_ok=True)
    dosya = SONUC_KLASORU / f"{datetime.now():%Y%m%d_%H%M}_{args.yontem}.json"
    dosya.write_text(json.dumps({"ozet": ozet, "sorular": kayitlar}, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nYöntem: {args.yontem}")
    print(f"Sonuç: {gecen}/{len(kayitlar)}  (kapı: {round(len(kayitlar) * 0.8)})")
    print(f"Toplam istek: {toplam_istek}  |  Ortalama süre: {ort_sure:.1f} sn")
    print(f"Kayıt: {dosya}")


if __name__ == "__main__":
    main()

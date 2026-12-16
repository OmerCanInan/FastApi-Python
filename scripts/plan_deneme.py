"""Planlayıcıyı dener. Önce LLM'siz kısmı (slotlar, adaylar) gösterir, sonra 1 Gemini isteğiyle planı kurar.

Kullanım: uv run python scripts/plan_deneme.py --sure hafta --platform linkedin x
          uv run python scripts/plan_deneme.py --sure hafta --platform linkedin --kuru   (LLM çağırmaz)
"""
import argparse
from datetime import date

from content_creator.uretim.planlayici import GUN_ADLARI, adaylari_topla, plan_kur, slotlari_kur

ayrac = argparse.ArgumentParser()
ayrac.add_argument("--sure", choices=["gun", "hafta"], default="hafta")
ayrac.add_argument("--platform", nargs="+", choices=["linkedin", "instagram", "x"], default=["linkedin"])
ayrac.add_argument("--kuru", action="store_true", help="LLM çağırma, sadece slotları ve adayları göster")
args = ayrac.parse_args()

bugun = date.today()
print("Slotlar:")
for i, s in enumerate(slotlari_kur(args.sure, args.platform, bugun), start=1):
    print(f"  {i}. {s['tarih']} {GUN_ADLARI[s['tarih'].weekday()]:<9} {s['platform']}")

print("\nAday kaynaklar (en yeni önce):")
for a in adaylari_topla():
    print(f"  {a['son']:%Y-%m-%d %H:%M}  {a['kaynak']}\n      {a['ozet'][:100]}")

if not args.kuru:
    print("\nPlan:")
    for o in plan_kur(args.sure, args.platform, bugun):
        print(f"  {o['tarih']} {o['platform']:<9} {o['konu']}\n      kaynak: {o['kaynak']}")

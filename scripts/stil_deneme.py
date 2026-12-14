"""Stil talimatının nasıl kurulduğunu gösterir. LLM çağırmaz, kota harcamaz.

Kullanım: uv run python scripts/stil_deneme.py --platform linkedin
"""
import argparse

from content_creator.uretim.stil import ornekleri_sec, stil_blogu_kur, yasakli_ifadeleri_bul

ayrac = argparse.ArgumentParser()
ayrac.add_argument("--platform", choices=["linkedin", "instagram", "x"], default="linkedin")
args = ayrac.parse_args()

secilenler = ornekleri_sec(args.platform)
print(f"Seçilen örnekler ({len(secilenler)}):", [o["platform"] for o in secilenler])
print("=" * 60)
print(stil_blogu_kur(args.platform))
print("=" * 60)

deneme = "Bu güncelleme gerçekten DEVRİM NİTELİĞİNDE oldu, İnanılmaz!"
print("Yasaklı ifade kontrolü:", repr(deneme))
print("  bulunanlar:", yasakli_ifadeleri_bul(deneme))

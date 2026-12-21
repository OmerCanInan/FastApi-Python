"""Tek bir gönderi yazdırır, veritabanına kaydetmez. 2-6 Gemini isteği harcar.

Kullanım: uv run python scripts/yazar_deneme.py --platform linkedin "Hibrit aramada RRF kullanmak"
"""
import argparse

from content_creator.uretim.yazar import gonderi_yaz

ayrac = argparse.ArgumentParser()
ayrac.add_argument("konu")
ayrac.add_argument("--platform", choices=["linkedin", "instagram", "x"], default="linkedin")
args = ayrac.parse_args()

sonuc = gonderi_yaz(args.konu, args.platform, ilerle=lambda asama, yuzde: print(f"  %{yuzde} {asama}"))
print("=" * 60)
print(sonuc["metin"])
print("=" * 60)
print("tur:", sonuc["tur_sayisi"], "| kaynaklar:", sonuc["kaynaklar"])
print("çözülemeyen sorunlar:", sonuc["uyarilar"] or "yok")

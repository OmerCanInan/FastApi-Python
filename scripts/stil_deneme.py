"""Stil talimatının nasıl kurulduğunu gösterir. LLM çağırmaz, kota harcamaz.

Kullanım: uv run python scripts/stil_deneme.py --platform linkedin
"""
import argparse

from content_creator.uretim.platform import karakter_say, kurallari_denetle, platform_blogu_kur
from content_creator.uretim.stil import (
    ornekleri_sec,
    stil_blogu_kur,
    stil_profilini_oku,
    yasakli_ifadeleri_bul,
)

ayrac = argparse.ArgumentParser()
ayrac.add_argument("--platform", choices=["linkedin", "instagram", "x"], default="linkedin")
args = ayrac.parse_args()

secilenler = ornekleri_sec(args.platform)
print(f"Seçilen örnekler ({len(secilenler)}):", [o["platform"] for o in secilenler])
print("=" * 60)
print(stil_blogu_kur(args.platform))
print("=" * 60)
print(platform_blogu_kur(args.platform, stil_profilini_oku()["hashtag_sayisi"]))
print("=" * 60)

deneme = "Bu güncelleme gerçekten DEVRİM NİTELİĞİNDE oldu, İnanılmaz!"
print("Yasaklı ifade kontrolü:", repr(deneme))
print("  bulunanlar:", yasakli_ifadeleri_bul(deneme))

# Platform denetimi örneği: X için bilerek uzun, 1 emoji + 1 link + 4 hashtag içeren metin
x_ornek = (
    "Bugün bir hatayı bulmak için üç saat harcadım; meğer sorun tek satırlık bir yazım hatasıymış 😅 "
    "Öğrendiğim ders: önce logları oku, sonra varsayımlarını sına, en son kodu suçla. "
    "Hata ayıklamayı sistemli yapınca saatler dakikalara iniyor ve kafan çok daha rahat kalıyor. "
    "Notlarımı buraya yazdım: https://example.com/hata-ayiklama "
    "#yazılım #python #hata #öğreniyorum"
)
print("X örnek metin uzunluğu (len):", len(x_ornek))
print("  X sayımı:", karakter_say(x_ornek, "x"))
print("  denetim sorunları:", kurallari_denetle(x_ornek, "x", 3))

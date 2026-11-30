from pathlib import Path

from content_creator.rag.alim import dosyayi_al
from content_creator.rag.alim import GORSEL_UZANTILARI, dosyayi_al, gorselleri_al

gorseller = sorted(p for p in Path("veri").glob("*") if p.suffix.lower() in GORSEL_UZANTILARI)
for kaynak, adet in gorselleri_al(gorseller).items():
    print(f"{adet:3} parça | {kaynak}")
    
dosyalar = [Path("README.md"), *sorted(Path("src").rglob("*.py"))]

for dosya in dosyalar:
    adet = dosyayi_al(dosya)
    durum = f"{adet:3} parça" if adet else "  atlandı"
    print(f"{durum} | {dosya.as_posix()}")

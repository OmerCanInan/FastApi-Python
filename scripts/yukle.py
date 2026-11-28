from pathlib import Path

from content_creator.rag.alim import dosyayi_al

dosyalar = [Path("README.md"), *sorted(Path("src").rglob("*.py"))]

for dosya in dosyalar:
    adet = dosyayi_al(dosya)
    durum = f"{adet:3} parça" if adet else "  atlandı"
    print(f"{durum} | {dosya.as_posix()}")

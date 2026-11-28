import time

import torch

from content_creator.modeller.gorsel import fotografi_acikla, modeli_bosalt

dosyalar = ["veri/battlefieldGameplay.jpg", "veri/SkyScanner.jpg"]

for dosya in dosyalar:
    bas = time.perf_counter()
    cevap = fotografi_acikla(dosya)
    print(f"\n=== {dosya} ({time.perf_counter() - bas:.1f} sn)\n{cevap}")

print(f"\nVRAM: {torch.cuda.memory_allocated() / 1024**2:.0f} MB")
modeli_bosalt()
print(f"Boşaltma sonrası VRAM: {torch.cuda.memory_allocated() / 1024**2:.0f} MB")
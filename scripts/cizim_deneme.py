import time

from content_creator.modeller.gorsel_uretici import gorsel_uret

bas = time.perf_counter()
try:
    gorsel_uret("a small red cube on a white table", genislik=5000)
except RuntimeError as hata:
    print(hata)
print(f"{time.perf_counter() - bas:.1f} sn")

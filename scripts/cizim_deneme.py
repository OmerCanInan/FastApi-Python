import time
from pathlib import Path

from content_creator.modeller.gorsel_uretici import gorsel_uret

prompt = (
    "16-bit pixel art scene from a 2D mobile idle RPG, crisp hard pixel edges, "
    "limited color palette, consistent pixel art style for every element. "
    "A knight in silver armor swings a sword at a green slime on a forest path. "
    "Top corner UI: red heart icon with health bar, gold coin icon. "
    "Sharp detailed background, no blur, no depth of field, no text, no letters."
)

for guidance in [None, 7.0]:
    bas = time.perf_counter()
    resim = gorsel_uret(prompt, guidance=guidance)
    dosya = f"veri/uretilen_g{guidance}.jpg"
    Path(dosya).write_bytes(resim)
    print(f"{dosya} | {time.perf_counter() - bas:.1f} sn")
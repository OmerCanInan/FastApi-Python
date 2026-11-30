from pathlib import Path

from content_creator.modeller.gorsel_uretici import gorsel_uret

promptlar = {
    "ingilizce": (
        "16-bit pixel art scene from a 2D mobile idle RPG, crisp hard pixel edges, "
        "limited color palette, consistent pixel art style for every element. "
        "A knight in silver armor swings a sword at a green slime on a forest path. "
        "Top corner UI: red heart icon with health bar, gold coin icon. "
        "Sharp detailed background, no blur, no depth of field, no text, no letters."
    ),
    "turkce": (
        "2D mobil idle RPG oyunundan 16-bit piksel sanatı sahnesi, keskin ve sert piksel "
        "kenarları, sınırlı renk paleti, her öğede tutarlı piksel sanatı stili. "
        "Gümüş zırhlı bir şövalye, orman yolunda yeşil bir balçık canavarına kılıç sallıyor. "
        "Üst köşede arayüz: can barıyla kırmızı kalp simgesi, altın para simgesi. "
        "Keskin ve detaylı arka plan, bulanıklık yok, alan derinliği yok, yazı yok, harf yok."
    ),
}

for ad, prompt in promptlar.items():
    try:
        Path(f"veri/dil_{ad}.jpg").write_bytes(gorsel_uret(prompt, tohum=42))
        print(f"{ad}: tamam")
    except RuntimeError as hata:
        print(f"{ad}: {hata}")

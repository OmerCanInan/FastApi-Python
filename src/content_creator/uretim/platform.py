"""Platform kurallarını (uzunluk, yapı, hashtag, link) prompt'a çevirir ve üretilen metni kodla denetler.

LLM çağırmaz; saf koddur. Yazar + eleştirmen döngüsü bunu kullanır.
"""
import re

PLATFORM_KURALLARI: dict[str, dict] = {
    "linkedin": {
        "ad": "LinkedIn",
        "sert_sinir": 3000,
        "hedef": "800-1500 karakter",
        "yapi": [
            "İlk 1-2 satır merak uyandıran bir giriş olsun; akışta 'daha fazla' düğmesinden önce sadece bu kısım görünür.",
            "Kısa paragraflar yaz, aralarına boş satır koy.",
        ],
        "hashtag_yeri": "son",
        "link_olur": True,
        "en_fazla_hashtag": None,
    },
    "instagram": {
        "ad": "Instagram",
        "sert_sinir": 2200,
        "hedef": "300-1000 karakter",
        "yapi": [
            "İlk cümle güçlü olsun; önizlemede sadece metnin başı görünür.",
            "Kısa paragraflar yaz, aralarına boş satır koy.",
            "Link kullanma; Instagram açıklamalarında linkler tıklanmaz.",
        ],
        "hashtag_yeri": "son",
        "link_olur": False,
        "en_fazla_hashtag": None,
    },
    "x": {
        "ad": "X",
        "sert_sinir": 280,
        "hedef": "280 karakterin altında",
        "yapi": ["Tek gönderi, tek fikir; gereksiz kelime kullanma."],
        "hashtag_yeri": "serbest",
        "link_olur": True,
        "en_fazla_hashtag": 2,
    },
}

HASHTAG = re.compile(r"#\w+")   # \w Türkçe harfleri de yakalar (Unicode)
LINK = re.compile(r"https?://\S+")

# X'in resmi sayımı: bu kod noktası aralıklarındaki karakterler 1, diğerleri (emoji, CJK) 2 sayılır;
# her link 23 sayılır. Türkçe harfler 1 sayılır. Birleşik emoji dizileri olduğundan fazla
# sayılabilir; bu güvenli taraftır.
X_TEK_AGIRLIKLI = ((0, 4351), (8192, 8205), (8208, 8223), (8242, 8247))
X_LINK_UZUNLUGU = 23


def _kural(platform: str) -> dict:
    try:
        return PLATFORM_KURALLARI[platform]
    except KeyError:
        raise ValueError(f"Bilinmeyen platform: {platform}") from None


def hashtag_sayisi_uygula(platform: str, istenen: int) -> int:
    """Platformun üst sınırını uygular."""
    ust = _kural(platform)["en_fazla_hashtag"]
    # Stil ayarı 5 dese bile X'te en fazla 2: platform kuralı kazanır
    return min(istenen, ust) if ust is not None else istenen


def _x_karakter_agirligi(karakter: str) -> int:
    kod = ord(karakter)
    return 1 if any(alt <= kod <= ust for alt, ust in X_TEK_AGIRLIKLI) else 2


def karakter_say(metin: str, platform: str) -> int:
    """X'te resmi sayım (emoji 2, link 23); diğer platformlarda düz len()."""
    _kural(platform)
    if platform != "x":
        return len(metin)
    linkler = LINK.findall(metin)
    kalan = LINK.sub("", metin)  # linkleri çıkar, her birine sabit 23 ekleriz
    return len(linkler) * X_LINK_UZUNLUGU + sum(_x_karakter_agirligi(k) for k in kalan)


def _hashtag_cumlesi(platform: str, n: int) -> str:
    if n == 0:
        return "Hashtag kullanma."
    if _kural(platform)["hashtag_yeri"] == "son":
        return f"{n} hashtag'i metnin en sonuna, ayrı bir satıra koy."
    return f"Tam {n} hashtag kullan; cümle içinde veya sonda olabilir."  # denetim de tam n bekliyor


def platform_blogu_kur(platform: str, hashtag_sayisi: int) -> str:
    """Yazar modelinin talimatına eklenecek platform kuralları bölümü."""
    kural = _kural(platform)
    n = hashtag_sayisi_uygula(platform, hashtag_sayisi)
    if platform == "x":
        uzunluk = f"Uzunluk: {kural['hedef']} kal (emoji 2, link 23 karakter sayılır)."
    else:
        uzunluk = f"Uzunluk: {kural['hedef']} hedefle; kesin sınır {kural['sert_sinir']} karakter."
    satirlar = [f"PLATFORM KURALLARI ({kural['ad']}):", f"- {uzunluk}"]
    satirlar += [f"- {s}" for s in kural["yapi"]]
    satirlar.append(f"- Hashtag: {_hashtag_cumlesi(platform, n)}")
    return "\n".join(satirlar)


def kurallari_denetle(metin: str, platform: str, hashtag_sayisi: int) -> list[str]:
    """Üretilen metni kodla denetler; sorun yoksa boş liste döner."""
    kural = _kural(platform)
    ad = kural["ad"]
    n = hashtag_sayisi_uygula(platform, hashtag_sayisi)
    sorunlar = []

    sayi = karakter_say(metin, platform)
    if sayi > kural["sert_sinir"]:
        ek = " (X sayımıyla)" if platform == "x" else ""
        sorunlar.append(f"Metin {sayi} karakter{ek}; {ad} sınırı {kural['sert_sinir']}.")

    hashtagler = HASHTAG.findall(metin)
    if len(hashtagler) != n:
        sorunlar.append(f"{len(hashtagler)} hashtag var, {n} olmalı.")

    if not kural["link_olur"] and LINK.search(metin):
        sorunlar.append(f"{ad} açıklamalarında link tıklanmaz; linki çıkar.")

    if kural["hashtag_yeri"] == "son" and hashtagler:
        satirlar = [s for s in metin.splitlines() if s.strip()]
        if any(HASHTAG.search(s) for s in satirlar[:-1]):  # son satır hariç hepsi
            sorunlar.append("Hashtag'ler metnin en sonunda, ayrı bir satırda olmalı.")

    return sorunlar

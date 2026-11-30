from content_creator.rag.cevap import cevapla

sorular = [
    "Hangi ekran görüntüsünde araç kiralama seçeneği var?",
    "Oyun ekran görüntüsünde hangi yazılar görünüyor?",
    "Skyscanner ekranında yapay zekâ ile ilgili bir özellik var mı?",
]

for soru in sorular:
    sonuc = cevapla(soru)
    print(f"\n? {soru}\n  {sonuc['cevap']}")
    for k in sonuc["kaynaklar"]:
        print(f"  ↳ {k}")
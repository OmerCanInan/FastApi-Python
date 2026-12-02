from content_creator.rag.ajan import ajan_cevapla

SORULAR = [
    "Hibrit aramada RRF sabiti kaç?",
    "Merhaba, nasılsın?",
    "Parçalara eklenen açıklamalar hangi dosyada üretiliyor ve hangi dosyada parçalara ekleniyor?",
]

for soru in SORULAR * 2:
    sonuc = ajan_cevapla(soru)
    print("SORU:", soru)
    print("  aramalar:", sonuc["aramalar"])
    print("  cevap:", sonuc["cevap"])
    print("  kaynaklar:", sonuc["kaynaklar"])
    print("  istek sayısı:", sonuc["istek_sayisi"])
    print()

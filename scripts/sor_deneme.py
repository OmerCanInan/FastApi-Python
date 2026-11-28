from content_creator.rag.arama import ara

sorular = [
    "İçerikler listelenirken varsayılan olarak kaç kayıt geliyor, en fazla kaç tane istenebilir?",
    "Metinleri vektöre çevirmek için hangi model kullanılıyor ve vektörler kaç boyutlu?",
]

for soru in sorular:
    print(f"\n? {soru}")
    for s in ara(soru, k=5):
        print(f"  {s['puan']:.4f} | {s['kaynak']} #{s['sira']}")
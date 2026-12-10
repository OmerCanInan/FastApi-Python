# AI Content Creator · Web arayüzü (düz HTML/CSS/JS)

React, npm veya derleme yok. Dosyalar tarayıcıda doğrudan çalışıyor.

## Çalıştırma

`index.html` dosyasına çift tıklaman yeterli. VS Code'da **Live Server** eklentisiyle de açabilirsin (sağ tık → Open with Live Server).

## Ayarlar

`js/ayarlar.js`:

- `API_URL`: backend adresi (varsayılan `http://localhost:8000`)
- `MOCK`: `true` iken sahte veri kullanılır, backend gerekmez. Gerçek backend'e geçmek için `false` yap.

Gerçek backend'e bağlanırken sayfayı Live Server ile aç (`http://127.0.0.1:5500`), backend'in `CORS_ADRESLERI` ayarına da bu adresi ekle.

Sahte veriler tarayıcıda saklanıyor. Baştan başlamak için konsola: `localStorage.removeItem('acc_mock_veri')`

## Klasör yapısı

```
index.html, yol-haritasi.html, icerikler.html, uretim.html,
dosyalar.html, sor.html, gorseller.html, stil.html   → 8 ekran
css/stil.css          → bütün stiller
js/ayarlar.js         → API adresi ve mock ayarı
js/metinler.js        → arayüzdeki bütün Türkçe metinler
js/api.js             → 24 uç noktanın istekleri ve hata çözme
js/mock.js            → sahte backend
js/ortak.js           → ortak yardımcılar (rozetler, durum kutuları, iş takibi, menü)
js/sayfalar/*.js      → her ekranın kendi kodu
```

## Denemek için

- Bilgi Tabanına Sor ekranında içinde `503` geçen bir soru sorarsan "Model meşgul" hatasını görürsün.
- Aynı dosyayı iki kez yüklersen "Bu dosya zaten yüklü" bilgisi çıkar.
- Uzun bir iş (yol haritası, üretim) çalışırken sayfayı yenilersen takip kaldığı yerden devam eder.

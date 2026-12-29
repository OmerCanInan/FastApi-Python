# AI Content Creator

Yüklediğin dosya, kod ve ekran görüntülerinden öğrenip **senin üslubunla sosyal medya içeriği (metin + görsel) üreten** bir sistem.
İstersen bir haftalık yol haritası çıkarır ve bunu her hafta kendiliğinden tekrarlar.
Kendi bilgisayarında, kendi API anahtarlarınla çalışır (self-hosted). Bütçe sıfır: ücretsiz katmanlar ve açık kaynak modeller.

> **Durum:** Planlanan ilk sürümün (MVP) kodu tamamlandı: bilgi tabanı, agent ile soru-cevap, içerik ve görsel üretimi, yol haritası, haftalık otomatik üretim ve web arayüzü.
> RAG eval: agent 19/23, sabit akış 17/23. Testler her push'ta GitHub Actions'ta çalışır.

---

## Mimari

```
Kaynaklar (kod, metin, PDF, Word, ekran görüntüleri)
   │  yerelde: bge-m3 embedding, Qwen3-VL-2B (4-bit) görüntü açıklama
   ▼
Neon Postgres (pgvector + tsvector)  ◄──►  FastAPI backend  ◄──  web arayüzü (/web)
                                             │        ▲
                                             │        └── uygulama içi haftalık zamanlayıcı
                                             ▼
         Gemini (metin) · Cloudflare Workers AI (görsel) · Neon Object Storage (dosyalar)
```

Kişiselleştirme iki katmanlı, model eğitimi yok:
**RAG** (bilgi: ne söylenecek) → **stil profili + few-shot** (ses: nasıl söylenecek, arayüzden ayarlanır).

---

## Özellikler

### API

| Metot | Endpoint | Ne yapar |
|---|---|---|
| `GET` | `/` | Sağlık kontrolü |
| `POST` | `/yukle` | Dosyayı kaydeder ve arka planda bilgi tabanına işler: kod, metin, PDF, Word (.docx), görsel. Aynı dosya tekrar gelirse `409` |
| `GET` | `/dosyalar` | Yüklenen dosyaların listesi |
| `GET` | `/dosyalar/{id}/link?sure=` | Dosya için süreli imzalı link (60–3600 sn) |
| `DELETE` | `/dosyalar/{id}` | Dosyayı, depodaki kopyasını ve bilgi tabanındaki parçalarını siler |
| `POST` | `/sor` | Agent bilgi tabanında arar, kaynaklı cevap döner. Model cevap veremezse `503` |
| `POST` | `/uretim` | Konu + platformdan tek gönderi üretir (arka plan işi) → `202 {is_id}` |
| `POST` | `/yol-haritasi` | 1 günlük / 1 haftalık (Pzt, Çar, Cum) plan yapar ve içerikleri üretir → `202 {is_id}`, çalışan varsa `409` |
| `GET` | `/yol-haritalari`, `/yol-haritalari/{id}` | Yol haritaları; tekil istekte gün gün öğeler |
| `GET`, `POST` | `/icerikler` | İçerikleri listeler (`?platform=&durum=&limit=`) veya elle ekler |
| `GET`, `PATCH`, `DELETE` | `/icerikler/{id}` | Tek içerik: getir, metnini / durumunu değiştir, sil |
| `GET`, `POST` | `/gorseller` | Üretilen görseller; içerik için yeni görsel (arka plan işi) |
| `GET` | `/isler`, `/isler/{id}` | Arka plan işlerinin durumu ve ilerlemesi |
| `GET`, `PUT` | `/stil` | Ton, emoji, hashtag sayısı, yasaklı ifadeler |
| `GET`, `POST` | `/stil/ornekler` | Üslup için kullanıcının kendi örnek gönderileri |
| `DELETE` | `/stil/ornekler/{id}` | Örnek gönderiyi siler |

Swagger arayüzü: `http://localhost:8000/docs`

### RAG

```
Yükleme:  dosya → parçala (markdown / AST) → Gemini fonksiyon açıklaması + dosya özeti → bge-m3 → Neon
Arama:    sorgu → anlam araması (pgvector) + kelime araması (tsvector) → RRF → en iyi 5 parça
Soru:     soru → agent (Gemini) → en fazla 5 tur, gerektikçe arama → cevap + kaynaklar
```

- Kod dosyaları AST ile fonksiyon / sınıf bazında bölünür; her parçaya dosya özeti ve fonksiyon açıklaması eklenir.
- Cevap modeli sadece verilen parçaları kullanır; cevap yoksa "Bilgi tabanında bu bilgi yok." der.
- Kalite 23 soruluk bir eval setiyle ölçülür (`evals/rag_eval.py`, hakem model + kaynak kontrolü).

### İçerik üretimi

```
konu → bilgi tabanı parçaları + stil talimatı + platform kuralları → yazar model
     → kod denetimi (uzunluk, hashtag, yasaklı ifade) → eleştirmen model → en fazla 3 tur → taslak (+ görsel)
```

Haftalık otomatik üretim: uygulama açıkken, son başarılı haftalık planın üstünden 7 gün geçince aynı platformlarla yenisi başlar.
Hiç haftalık plan başlatılmadıysa çalışmaz; `.env`'de `HAFTALIK_URETIM=0` ile kapatılır.

### Görüntü

Ekran görüntüleri yerelde Qwen3-VL-2B (4-bit, ~1.6 GB VRAM) ile açıklanır: tür, ekrandaki yazılar (çevrilmeden), öğeler ve sahne.
4 GB VRAM'e iki model birlikte sığmadığı için modeller sırayla yüklenir ve iş bitince bellekten çıkarılır.

### Görsel üretim

Cloudflare Workers AI üzerinde `flux-2-klein-4b` (günde ~95 görsel ücretsiz kotayla). Referans görsel (en fazla 4) ile mevcut bir ekran görüntüsünün stilinde yeni sahne ya da düzenleme yapılabilir.
Üretilen görseller Neon Object Storage'a (`uretilen/`) kaydedilir; prompt, seed ve model `uretilen_gorseller` tablosunda tutulur, böylece her görsel tekrar üretilebilir.

---

## Kurulum

Python kurmak istemiyorsan [Docker ile çalıştırma](#docker-ile-çalıştırma) bölümüne geç.

Gereksinimler: Python 3.12, [uv](https://docs.astral.sh/uv/), bir [Neon](https://neon.com) projesi (Postgres + Object Storage bucket'ı), Gemini API anahtarı, Cloudflare hesabı (Workers AI token'ı).
Ekran görüntüsü işlemek için CUDA destekli bir NVIDIA GPU gerekir (torch, `pyproject.toml`'daki cu132 deposundan kurulur).

```powershell
git clone https://github.com/OmerCanInan/FastApi-Python.git
cd FastApi-Python
uv sync
```

`.env.example` dosyasını `.env` olarak kopyala ve kendi anahtarlarınla doldur (`.env` GitHub'a gitmez):

```powershell
cp .env.example .env
```

Anahtarlar ve model adları `.env`'den okunur; değiştirdikten sonra sunucuyu yeniden başlat. Stil ayarları ise web arayüzünden yapılır.
Hesabında kullanılabilen Gemini modellerini görmek için: `uv run python scripts/model_listesi.py`

Tabloları Alembic ile oluştur (bu adım atlanırsa sunucu açılmaz):

```powershell
uv run alembic upgrade head
```

---

## Çalıştırma

```powershell
uv run fastapi dev src/content_creator/main.py   # web → http://localhost:8000/web , API → http://localhost:8000/docs
uv run python scripts/yukle.py                   # isteğe bağlı: bu projenin kendisini bilgi tabanına ekler (README + src + veri/)
uv run python evals/rag_eval.py --yontem ajan    # RAG kalitesini ölç (23 soru, Gemini kotası harcar)
```

İlk kullanım, web arayüzünde:

1. **Dosyalar:** projelerini anlatan dosyaları yükle.
2. **Stil:** tonu seç ve daha önce **kendi yazdığın** birkaç gönderiyi örnek olarak ekle.
3. **Ana sayfa:** konuyu yaz, platformu seç, üret. Ya da **Yol Haritası**'ndan bir haftalık plan başlat.

bge-m3 modeli ilk kullanımda iner (~2 GB). İndikten sonra `.env`'de `HF_HUB_OFFLINE=1` yapabilirsin.

### Testler

Testler her çalıştırmada tabloları **boşaltır**; bu yüzden `.env`'deki veritabanını kullanmaz, bilgisayarındaki geçici bir Postgres'i ister (uzak adresleri reddeder). Yapay zekâ modelleri sahtedir, kota harcanmaz.

```powershell
docker run -d --rm --name test-db -e POSTGRES_PASSWORD=test -e POSTGRES_DB=test -p 5433:5432 pgvector/pgvector:pg16
$env:TEST_DATABASE_URL = "postgresql://postgres:test@localhost:5433/test"
uv run --with pytest pytest
docker stop test-db
```

Aynı testler her push ve PR'da GitHub Actions'ta kendiliğinden çalışır (`.github/workflows/testler.yml`).

### Geliştirme notları

Paket kurarken (`uv sync`, `uv add`) sunucuyu kapat; yoksa dosya izleyici `.venv` değişikliklerinde sunucuyu yeniden başlatmaya çalışır.

Şema değişikliği (SQL Editor'de elle `CREATE` / `ALTER` yapılmaz):

```powershell
uv run alembic revision -m "aciklama"   # yeni migration dosyası
uv run alembic upgrade head             # DB'yi son sürüme taşı
uv run alembic downgrade -1             # bir adım geri al
uv run alembic current                  # DB hangi sürümde
uv run alembic history                  # migration zinciri
```

---

## Klasör yapısı

```
FastApi-Python/
├── pyproject.toml, uv.lock          # bağımlılıklar
├── alembic.ini                      # Alembic ayarları (bağlantı adresi .env'den gelir)
├── migrations/                      # şema değişiklikleri (Alembic)
├── docs/
│   ├── sistem_akisi.drawio          # bileşenler arası akış
│   └── fonksiyon_haritasi.drawio    # dosya dosya fonksiyon görevleri
├── Dockerfile, docker-compose.yml   # Docker kurulumu
├── .github/workflows/testler.yml    # her push ve PR'da testler
├── tests/                           # pytest testleri (sahte modeller, yerel Postgres)
├── evals/                           # RAG kalite ölçümü: sorular ve hakem
├── web/                             # web arayüzü (düz HTML/CSS/JS)
├── .env.example                     # gerekli ayarların listesi (kopyala → .env)
├── scripts/                         # elle çalıştırılan araçlar: yukle, model_listesi, *_deneme
├── src/content_creator/
│   ├── main.py                      # FastAPI app, router'ları birleştirir
│   ├── api/                         # KAPI: endpoint'ler ve Pydantic şemaları
│   │   ├── semalar.py               # istek / cevap biçimleri
│   │   ├── dosyalar.py, sor.py, icerikler.py, gorseller.py
│   │   ├── uretim.py, yol_haritasi.py, isler.py, stil.py
│   │   └── arayuz.py                # web/ klasörünü /web adresinde sunar
│   ├── rag/                         # BEYİN: bilgi tabanı mantığı
│   │   ├── alim.py                  # dosya → parça → Neon
│   │   ├── belge.py                 # PDF ve Word'den metin çıkarma
│   │   ├── parcala.py               # markdown / boyut / AST ile bölme
│   │   ├── ozetle.py                # Gemini ile fonksiyon açıklamaları
│   │   ├── arama.py                 # anlam + kelime araması, RRF
│   │   ├── ajan.py                  # /sor: araç kullanan agent döngüsü
│   │   └── cevap.py                 # sabit akışlı cevap (eval karşılaştırması için)
│   ├── uretim/                      # ÜRETİM: içerik ve görsel üretimi
│   │   ├── planlayici.py            # konu takvimi
│   │   ├── stil.py, platform.py     # yazara verilen talimatlar ve kod denetimi
│   │   ├── yazar.py                 # yazar + eleştirmen döngüsü
│   │   ├── icerik.py                # gönderiyi üret ve kaydet
│   │   ├── gorsel_adimi.py          # içerikten görsel prompt'u, görseli içeriğe bağlama
│   │   ├── gorseller.py             # görsel üret → depoya ve DB'ye kaydet
│   │   ├── yol_haritasi.py          # plan + bütün öğelerin üretimi
│   │   └── zamanlayici.py           # haftalık otomatik üretim
│   ├── modeller/                    # ARAÇLAR: yapay zekâ modelleri
│   │   ├── llm.py                   # Gemini
│   │   ├── embed.py                 # bge-m3
│   │   ├── gorsel.py                # Qwen3-VL (4-bit, GPU) görüntü okuma
│   │   └── gorsel_uretici.py        # Cloudflare flux-2-klein-4b görsel üretme
│   └── altyapi/                     # TEMEL: veritabanı, depo ve işler
│       ├── db.py                    # SQLAlchemy engine (Neon)
│       ├── isler.py                 # arka plan işleri ve ilerleme takibi
│       └── depo.py                  # boto3 istemcisi (Neon Object Storage, S3 uyumlu)
└── veri/                            # yerel veriler (GitHub'a gitmez)
```

Bağımlılık yönü tek taraflı: `main` → `api` → `rag` / `uretim` → `modeller` → `altyapi`. Alttaki katmanlar üsttekileri import etmez.

---

## Teknolojiler

| Alan | Kullanılan |
|---|---|
| Dil, paket yönetimi | Python 3.12, uv |
| Backend | FastAPI, Pydantic, Uvicorn |
| Veritabanı | PostgreSQL (Neon), SQLAlchemy Core, psycopg, Alembic |
| Arama | pgvector (HNSW), tsvector (GIN), RRF ile hibrit arama |
| Dosya deposu | Neon Object Storage (S3 uyumlu), boto3, presigned URL |
| LLM | Gemini API (google-genai), yapılandırılmış çıktı, retry + timeout |
| Yerel modeller | bge-m3 (sentence-transformers), Qwen3-VL-2B (transformers, bitsandbytes 4-bit), PyTorch + CUDA 13.2 |
| Görsel üretim | Cloudflare Workers AI (flux-2-klein-4b), httpx, Pillow |
| Belge okuma | pypdf, python-docx |
| Web arayüzü | Düz HTML, CSS, JavaScript (derleme adımı yok) |
| Test ve dağıtım | pytest, GitHub Actions, Docker |

---

## Yapılanlar ve sıradakiler

- [x] Bilgi tabanı: hibrit arama, kod / metin / PDF / Word / ekran görüntüsü işleme
- [x] Agent ile kaynaklı soru-cevap ve eval seti
- [x] Stil profili (few-shot) ve platform kuralları
- [x] Yazar + eleştirmen döngüsü, görsel üretimi
- [x] Yol haritası ve haftalık otomatik üretim
- [x] Web arayüzü, Docker, testler, GitHub Actions
- [ ] Proje zip'i yükleme, değişmeyen dosyaları yeniden işlememe
- [ ] Giriş sistemi, dosya boyutu sınırı, loglama, yedekleme
- [ ] Art arda 2 hafta müdahalesiz çalışma gözlemi

> **Güvenlik:** Henüz giriş sistemi yok. Uygulamayı kendi bilgisayarında çalıştır, internete veya ortak ağa açma.

---

## Notlar

- `.env` ve `veri/` asla commit edilmez.
- SQL sorguları her zaman `:parametre` yer tutucularıyla yazılır (SQL injection koruması).
- Şema değişiklikleri sadece Alembic migration'ı ile yapılır; migration ve ilgili kod aynı commit'e girer.
- Fotoğraflar dış servislere gönderilmez; yerelde açıklanır ve Gemini'ye sadece bu açıklama metni gider. Kod dosyaları özetlenmek için, yüklediğin metin ve belgelerin ilgili parçaları da soru cevaplarken ve içerik üretirken Gemini'ye gönderilir.
- Commit mesajları İngilizce ve Conventional Commits formatında (`feat:`, `fix:`, `refactor:`, `docs:`, `chore:`, `build:`).

---

## Docker ile çalıştırma

Gereksinim: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows'ta WSL2 ile). Python veya uv kurmaya gerek yok.

```powershell
Copy-Item .env.example .env     # anahtarları doldur (Docker da bu dosyayı okur)
docker compose build            # imajı oluştur (ilk sefer ~10-15 dk, torch iniyor)
docker compose run --rm api alembic upgrade head   # tabloları oluştur (sunucudan önce)
docker compose up -d            # web → http://localhost:8000/web , API → http://localhost:8000/docs
```

| Komut | Ne yapar |
|---|---|
| `docker compose ps` | Container çalışıyor mu |
| `docker compose logs -f api` | Sunucu loglarını canlı izle |
| `docker compose down` | Durdur (model cache silinmez) |
| `docker compose up -d --build` | Kod değiştiyse imajı yenileyip yeniden başlat |
| `docker compose run --rm api alembic upgrade head` | Güncellemeden sonra tabloları son sürüme taşı |

- `.env` imaja **girmez** (`.dockerignore`), sadece çalışırken okunur. `.env`'i değiştirdiysen: `docker compose up -d --force-recreate`
- `.env`'de `HF_HUB_OFFLINE=0` olmalı: bge-m3 modeli ilk kullanımda iner (~2 GB) ve `hf-cache` volume'unda saklanır.
- Varsayılan olarak CPU'da çalışır.

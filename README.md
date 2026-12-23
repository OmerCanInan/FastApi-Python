# AI Content Creator

Yüklediğin dosya, proje ve fotoğraflardan öğrenip **her hafta kendi kendine içerik paketi üreten** bir sistem.
Kendi bilgisayarında, kendi API anahtarlarınla çalışır (self-hosted). Bütçe sıfır: ücretsiz katmanlar ve açık kaynak modeller.

> **Durum:** Faz 1 (eğitim) · Hafta 4 (görüntü) tamamlandı, RAG eval 19/23 · Sırada Hafta 5 (agent'lar, testler, Docker).

---

## Hedef mimari

```
Kaynaklar (kod, metin, oyun / uygulama ekran görüntüleri)
   │  dizüstü (RTX 3050, 4 GB): bge-m3 embedding, Qwen3-VL-2B (4-bit) görüntü açıklama
   ▼
Neon (Postgres + pgvector + tsvector)  ◄──►  FastAPI backend  ◄──  web arayüzü (stil ayarları)
   ▲                                              │
   │                                              ▼
GitHub Actions (haftalık cron) ──► Gemini (metin) · Cloudflare Workers AI (görsel) · Neon Object Storage
```

Kişiselleştirme iki katmanlı, model eğitimi yok:
**RAG** (bilgi: ne söylenecek) → **stil profili + few-shot** (ses: nasıl söylenecek, arayüzden ayarlanır).

---

## Şu an çalışan kısım

### API

| Metot | Endpoint | Ne yapar |
|---|---|---|
| `GET` | `/` | Sağlık kontrolü |
| `POST` | `/icerikler` | İçerik oluşturur (Pydantic doğrulama, `adet` 1–10, `durum` = `taslak`) → `201` |
| `GET` | `/icerikler?platform=&limit=` | İçerikleri listeler (`limit` 1–100, varsayılan 10) |
| `GET` | `/icerikler/{id}` | Tek içerik, yoksa `404` |
| `POST` | `/yukle` | Dosyayı depoya, metadata'yı Postgres'e yazar (tek transaction). Aynı hash tekrar gelirse `409`. Arka planda bilgi tabanına işler: kod, metin, PDF, Word (.docx), görsel |
| `GET` | `/dosyalar` | Yüklenen dosyaların listesi |
| `GET` | `/dosyalar/{id}/link?sure=` | Dosya için süreli imzalı link (60–3600 sn) |
| `POST` | `/sor` | Bilgi tabanına soru sorar, kaynaklı cevap döner. Model cevap veremezse `503` |
| `POST` | `/uretim` | Konu + platformdan tek gönderi üretir (arka plan işi) → `202 {is_id}` |
| `POST` | `/yol-haritasi` | 1 günlük / 1 haftalık (Pzt, Çar, Cum) plan yapar ve içerikleri üretir → `202 {is_id}`, çalışan varsa `409` |
| `GET` | `/yol-haritalari`, `/yol-haritalari/{id}` | Yol haritaları; tekil istekte gün gün öğeler |
| `GET`, `POST` | `/gorseller` | Üretilen görseller; içerik için yeni görsel (arka plan işi) |
| `GET` | `/isler`, `/isler/{id}` | Arka plan işlerinin durumu ve ilerlemesi |
| `GET`, `PUT` | `/stil` | Ton, emoji, hashtag sayısı, yasaklı ifadeler |
| `GET`, `POST`, `DELETE` | `/stil/ornekler` | Üslup için kullanıcının kendi örnek gönderileri |

Swagger arayüzü: `http://127.0.0.1:8000/docs`

### RAG

```
Yükleme:  dosya → parçala (markdown / AST) → Gemini fonksiyon açıklaması + dosya özeti → bge-m3 → Neon
Soru:     soru → anlam araması (pgvector) + kelime araması (tsvector) → RRF → Gemini → cevap + kaynaklar
```

- Kod dosyaları AST ile fonksiyon / sınıf bazında bölünür; her parçaya dosya özeti ve fonksiyon açıklaması eklenir.
- Cevap modeli sadece verilen parçaları kullanır; cevap yoksa "Bilgi tabanında bu bilgi yok." der.
- Kalite 20 soruluk bir eval setiyle ölçülür (`scripts/eval.py`, hakem model + kaynak kontrolü).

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

Gereksinimler: Python 3.12, [uv](https://docs.astral.sh/uv/), bir [Neon](https://neon.com) projesi (Postgres + Object Storage bucket'ı), Gemini API anahtarı, Cloudflare hesabı (Workers AI token'ı).
Görüntü modeli için CUDA destekli bir NVIDIA GPU (torch, `pyproject.toml`'daki cu132 deposundan kurulur).

```powershell
git clone https://github.com/OmerCanInan/FastApi-Python.git
cd FastApi-Python
uv sync
```

`.env.example` dosyasını `.env` olarak kopyala ve kendi anahtarlarınla doldur (`.env` GitHub'a gitmez):

```powershell
cp .env.example .env
```

Anahtarlar ve model adları `.env`'den okunur; değiştirdikten sonra sunucuyu yeniden başlat. Stil ayarları ise arayüzden yapılır (Hafta 7).

Tabloları Alembic ile oluştur:

```powershell
uv run alembic upgrade head
```

---

## Çalıştırma

```powershell
uv run fastapi dev src/content_creator/main.py   # web → http://localhost:8000/web , API → http://localhost:8000/docs
uv run scripts/yukle.py                          # bilgi tabanını doldur (README + src + veri/ görüntüleri)
uv run scripts/eval.py                           # RAG kalitesini ölç (23 soru)
```

### Testler

Testler her çalıştırmada tabloları **boşaltır**; bu yüzden `.env`'deki veritabanını kullanmaz, bilgisayarındaki geçici bir Postgres'i ister (uzak adresleri reddeder). Yapay zekâ modelleri sahtedir, kota harcanmaz.

```powershell
docker run -d --rm --name test-db -e POSTGRES_PASSWORD=test -e POSTGRES_DB=test -p 5433:5432 pgvector/pgvector:pg16
$env:TEST_DATABASE_URL = "postgresql://postgres:test@localhost:5433/test"
uv run --with pytest pytest
docker stop test-db
```

Aynı testler her push ve PR'da GitHub Actions'ta kendiliğinden çalışır (`.github/workflows/testler.yml`).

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
├── .env.example                     # gerekli ayarların listesi (kopyala → .env)
├── scripts/                         # elle çalıştırılan araçlar: yukle, eval, model_listesi
├── src/content_creator/
│   ├── main.py                      # FastAPI app, router'ları birleştirir
│   ├── api/                         # KAPI: endpoint'ler ve Pydantic şemaları
│   │   ├── semalar.py
│   │   ├── icerikler.py             # /icerikler
│   │   ├── dosyalar.py              # /yukle, /dosyalar, /link
│   │   └── sor.py                   # /sor (RAG)
│   ├── rag/                         # BEYİN: bilgi tabanı mantığı
│   │   ├── alim.py                  # dosya → parça → Neon
│   │   ├── parcala.py               # markdown / boyut / AST ile bölme
│   │   ├── ozetle.py                # Gemini ile fonksiyon açıklamaları
│   │   ├── arama.py                 # anlam + kelime araması, RRF
│   │   └── cevap.py                 # kaynaklı cevap üretimi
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
│   └── altyapi/                     # TEMEL: veritabanı ve depo
│       ├── db.py                    # SQLAlchemy engine (Neon)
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
| Planlanan | Agent'lar, GitHub Actions, Docker, pytest, stil profili (few-shot), web arayüzü |

---

## Yol haritası

**Faz 1: Eğitim**
- [x] **H1:** Ortam, Python temelleri, Git/GitHub. Mini proje: klasör tarayıcı
- [x] **H2:** HTTP, async, FastAPI, PostgreSQL, nesne depolama, Alembic. Kapı: Swagger'dan yükle, DB'de gör, linkle aç
- [x] **H3:** LLM, Gemini, embedding, pgvector, hibrit arama, RAG. Kapı: 20 soruda ≥16 doğru ve kaynaklı (17/20)
- [x] **H4:** Vision (Qwen3-VL), görüntüleri RAG'e bağlama, görsel üretim (Cloudflare flux-2-klein-4b). LoRA yerine few-shot stil kararı
- [ ] **H5:** Ajanlar, MCP, GitHub Actions cron, Docker, pytest, eval, güvenlik

**Faz 2: Production**
- [ ] **H6–H10:** Kaynak alımı → bilgi tabanı ve stil profili → üretim motoru → otonomi ve web arayüzü → sertleştirme. Kapı: art arda 2 hafta sıfır müdahale

---

## Notlar

- `.env` ve `veri/` asla commit edilmez.
- SQL sorguları her zaman `:parametre` yer tutucularıyla yazılır (SQL injection koruması).
- Şema değişiklikleri sadece Alembic migration'ı ile yapılır; migration ve ilgili kod aynı commit'e girer.
- Fotoğraflar dış servislere gönderilmez; yerelde açıklanır ve Gemini'ye sadece bu açıklama metni gider. Kod dosyaları özetlenmek için Gemini'ye gönderilir.
- Commit mesajları İngilizce ve Conventional Commits formatında (`feat:`, `fix:`, `refactor:`, `docs:`, `chore:`, `build:`).

---

## Docker ile çalıştırma

Gereksinim: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows'ta WSL2 ile). Python veya uv kurmaya gerek yok.

```powershell
Copy-Item .env.example .env     # anahtarları doldur (Docker da bu dosyayı okur)
docker compose build            # imajı oluştur (ilk sefer ~10-15 dk, torch iniyor)
docker compose up -d            # web → http://localhost:8000/web , API → http://localhost:8000/docs
```

| Komut | Ne yapar |
|---|---|
| `docker compose ps` | Container çalışıyor mu |
| `docker compose logs -f api` | Sunucu loglarını canlı izle |
| `docker compose down` | Durdur (model cache silinmez) |
| `docker compose up -d --build` | Kod değiştiyse imajı yenileyip yeniden başlat |
| `docker compose run --rm api alembic upgrade head` | Migration'ları Docker içinden çalıştır |

- `.env` imaja **girmez** (`.dockerignore`), sadece çalışırken okunur. `.env`'i değiştirdiysen: `docker compose up -d --force-recreate`
- bge-m3 modeli ilk `/sor` isteğinde iner (~2 GB) ve `hf-cache` volume'unda saklanır.
- Varsayılan olarak CPU'da çalışır.
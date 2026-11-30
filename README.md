# AI Content Creator

Yüklediğim dosya, proje ve fotoğraflardan öğrenip **her hafta kendi kendine içerik paketi üreten** bir sistem.
Bütçe sıfır: ücretsiz katmanlar, açık kaynak modeller ve kendi donanımım.

> **Durum:** Faz 1 (eğitim) · Hafta 3 (LLM + RAG) tamamlandı, RAG eval 17/20 · Hafta 4 (görüntü) devam ediyor.

---

## Hedef mimari

```
Kaynaklar (kod, metin, oyun / uygulama ekran görüntüleri)
   │  dizüstü (RTX 3050, 4 GB): bge-m3 embedding, Qwen3-VL-2B (4-bit) görüntü açıklama
   ▼
Neon (Postgres + pgvector + tsvector)  ◄──►  FastAPI backend  ◄──  tek kullanıcılı web arayüzü
   ▲                                              │
   │                                              ▼
GitHub Actions (haftalık cron) ──► Gemini (metin) · görsel üretim API'si · Neon Object Storage (dosyalar)
```

Kişisel model üç katmanlı, sıfırdan eğitim yok:
**RAG** (bilgi) → **stil profili + few-shot** (ses) → yeterli veri birikince **LoRA** (stil).

---

## Şu an çalışan kısım

### API

| Metot | Endpoint | Ne yapar |
|---|---|---|
| `GET` | `/` | Sağlık kontrolü |
| `POST` | `/icerikler` | İçerik oluşturur (Pydantic doğrulama, `adet` 1–10, `durum` = `taslak`) → `201` |
| `GET` | `/icerikler?platform=&limit=` | İçerikleri listeler (`limit` 1–100, varsayılan 10) |
| `GET` | `/icerikler/{id}` | Tek içerik, yoksa `404` |
| `POST` | `/yukle` | Dosyayı depoya, metadata'yı Postgres'e yazar (tek transaction). Aynı hash tekrar gelirse `409` |
| `GET` | `/dosyalar` | Yüklenen dosyaların listesi |
| `GET` | `/dosyalar/{id}/link?sure=` | Dosya için süreli imzalı link (60–3600 sn) |
| `POST` | `/sor` | Bilgi tabanına soru sorar, kaynaklı cevap döner. Model cevap veremezse `503` |

Swagger arayüzü: `http://127.0.0.1:8000/docs`

### RAG

```
Yükleme:  dosya → parçala (markdown / AST) → Gemini fonksiyon açıklaması + dosya özeti → bge-m3 → Neon
Soru:     soru → anlam araması (pgvector) + kelime araması (tsvector) → RRF → Gemini → cevap + kaynaklar
```

- Kod dosyaları AST ile fonksiyon / sınıf bazında bölünür; her parçaya dosya özeti ve fonksiyon açıklaması eklenir.
- Cevap modeli sadece verilen parçaları kullanır; cevap yoksa "Bilgi tabanında bu bilgi yok." der.
- Kalite 20 soruluk bir eval setiyle ölçülür (`scripts/eval.py`, hakem model + kaynak kontrolü).

### Görüntü

Ekran görüntüleri yerelde Qwen3-VL-2B (4-bit, ~1.6 GB VRAM) ile açıklanır: tür, ekrandaki yazılar (çevrilmeden), öğeler ve sahne.
4 GB VRAM'e iki model birlikte sığmadığı için modeller sırayla yüklenir ve iş bitince bellekten çıkarılır.

---

## Kurulum

Gereksinimler: Python 3.12, [uv](https://docs.astral.sh/uv/), bir [Neon](https://neon.com) projesi (Postgres + Object Storage bucket'ı), Gemini API anahtarı.
Görüntü modeli için CUDA destekli bir NVIDIA GPU (torch, `pyproject.toml`'daki cu132 deposundan kurulur).

```powershell
git clone https://github.com/OmerCanInan/FastApi-Python.git
cd FastApi-Python
uv sync
```

Proje kökünde bir `.env` dosyası oluştur (GitHub'a gitmez):

```
DATABASE_URL=postgresql://kullanici:sifre@host/neondb?sslmode=require
S3_ENDPOINT=https://<branch>.storage.<bolge>.neon.tech
S3_REGION=bolge
S3_BUCKET=bucket-adi
S3_ACCESS_KEY=erisim-anahtari
S3_SECRET_KEY=gizli-anahtar
GEMINI_API_KEY=api-anahtari
GEMINI_MODEL_YAZAR=model-adi
GEMINI_MODEL_HAFIF=model-adi
GEMINI_MODEL_ELESTIRMEN=model-adi
HF_HUB_OFFLINE=1        # modeller bir kez indirildikten sonra
```

Tabloları Alembic ile oluştur:

```powershell
uv run alembic upgrade head
```

---

## Çalıştırma

```powershell
uv run fastapi dev src/content_creator/main.py   # API sunucusu → http://127.0.0.1:8000/docs
uv run scripts/yukle.py                          # bilgi tabanını doldur (README + src)
uv run scripts/eval.py                           # RAG kalitesini ölç (20 soru)
```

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
├── docs/mimari.drawio               # sistem akış şeması
├── scripts/                         # elle çalıştırılan araçlar: yukle, eval, denemeler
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
│   ├── modeller/                    # ARAÇLAR: yapay zekâ modelleri
│   │   ├── llm.py                   # Gemini
│   │   ├── embed.py                 # bge-m3
│   │   └── gorsel.py                # Qwen3-VL (4-bit, GPU)
│   └── altyapi/                     # TEMEL: veritabanı ve depo
│       ├── db.py                    # SQLAlchemy engine (Neon)
│       └── depo.py                  # boto3 istemcisi (Neon Object Storage, S3 uyumlu)
└── veri/                            # yerel veriler (GitHub'a gitmez)
```

Bağımlılık yönü tek taraflı: `main` → `api` → `rag` → `modeller` → `altyapi`. Alttaki katmanlar üsttekileri import etmez.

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
| Planlanan | Görsel üretim, LoRA, agent'lar, GitHub Actions, Docker, pytest |

---

## Yol haritası

**Faz 1: Eğitim**
- [x] **H1:** Ortam, Python temelleri, Git/GitHub. Mini proje: klasör tarayıcı
- [x] **H2:** HTTP, async, FastAPI, PostgreSQL, nesne depolama, Alembic. Kapı: Swagger'dan yükle, DB'de gör, linkle aç
- [x] **H3:** LLM, Gemini, embedding, pgvector, hibrit arama, RAG. Kapı: 20 soruda ≥16 doğru ve kaynaklı (17/20)
- [ ] **H4:** Vision (✅ Qwen3-VL), fotoğrafları RAG'e bağlama, görsel üretim, LoRA/QLoRA, TTS/ffmpeg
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

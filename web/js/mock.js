// Sahte backend. AYARLAR.MOCK true iken api.js istekleri buraya yönlendiriyor.
// Cevaplar rehberdeki JSON örneklerine uyuyor. Sayfalar ayrı HTML dosyaları olduğu için
// veriler localStorage'da tutuluyor; sayfa değişince kaybolmasın diye.
// Sıfırlamak için konsola: localStorage.removeItem('acc_mock_veri')

const MOCK = (() => {
  const ANAHTAR = 'acc_mock_veri';
  const PLATFORMLAR = ['linkedin', 'instagram', 'x'];

  function sahteGorsel(tohum, yazi) {
    const r1 = Math.abs(tohum) % 360;
    const r2 = (r1 + 45) % 360;
    const temiz = String(yazi).replace(/[<>&"']/g, '').slice(0, 36);
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450" viewBox="0 0 800 450">
      <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="hsl(${r1},72%,26%)"/><stop offset="100%" stop-color="hsl(${r2},76%,44%)"/>
      </linearGradient></defs>
      <rect width="800" height="450" fill="url(#g)"/>
      <circle cx="${140 + (tohum % 500)}" cy="${120 + (tohum % 200)}" r="120" fill="rgba(255,255,255,0.08)"/>
      <text x="72" y="110" fill="rgba(255,255,255,0.75)" font-family="system-ui,sans-serif" font-size="16" font-weight="600">FLUX.2 klein · Tohum #${tohum}</text>
      <text x="72" y="235" fill="#fff" font-family="system-ui,sans-serif" font-size="30" font-weight="700">${temiz}</text>
    </svg>`;
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }

  function taslakMetin(konu, platform) {
    if (platform === 'x') {
      return `${konu} üzerine çalışırken en kritik nokta sade bir mimari kurmak oldu. #yazilim #ai`;
    }
    if (platform === 'instagram') {
      return `${konu}\n\nGeliştirme sürecimizden küçük bir not: kendi verinden öğrenen yerel araçlar işi çok hızlandırıyor.\n\n#teknoloji #gelistirici #ai`;
    }
    return `${konu}\n\nSon güncellemede bu modülü bilgi tabanıyla doğrudan bağladık. Kendi dosyalarından ve stil profilinden öğrenerek taslak üretmek artık çok daha hızlı.\n\n#fastapi #yapayzeka #yazilim`;
  }

  function baslangicVerisi() {
    return {
      sonId: 100,
      dosyalar: [
        { id: 1, ad: 'README.md', tur: 'text/markdown', boyut: 8420, hash: '4a1b9c82d1', yuklenme: '2026-11-29T09:30:00Z', depo_anahtari: 'yuklenenler/4a1b9c82d1' },
        { id: 2, ad: 'gorsel_uretici.py', tur: 'text/x-python', boyut: 14350, hash: '7c2e19f0a4', yuklenme: '2026-11-30T11:15:00Z', depo_anahtari: 'yuklenenler/7c2e19f0a4' },
        { id: 3, ad: 'SkyScanner.jpg', tur: 'image/jpeg', boyut: 184233, hash: '9f2c84a1e1', yuklenme: '2026-11-30T10:12:00Z', depo_anahtari: 'yuklenenler/9f2c84a1e1' },
      ],
      gorseller: [
        { id: 5, icerik_id: 21, prompt: 'A minimalist dark dashboard showing reference image pipeline, teal and navy accents', tohum: 184467, model: 'flux-2-klein-4b', boyut: 412880, olusturma: '2026-12-01T09:00:00Z', link: sahteGorsel(184467, 'Referans Resim Desteği') },
        { id: 6, icerik_id: 22, prompt: 'Abstract vector diagram of hybrid search with Reciprocal Rank Fusion', tohum: 932104, model: 'flux-2-klein-4b', boyut: 389120, olusturma: '2026-12-01T14:20:00Z', link: sahteGorsel(932104, 'Hibrit Aramada RRF') },
      ],
      icerikler: [
        { id: 21, baslik: 'Görsel üretime referans resim desteği', platform: 'linkedin', adet: 1, olusturma: '2026-12-02T08:15:00Z', durum: 'taslak', gorsel_id: 5,
          metin: 'Bu hafta projeye referans görsel desteğini ekledik.\n\nArtık bir ekran görüntüsü yüklediğinizde model sıfırdan çizmiyor, yüklediğiniz görselin yapısını referans alıyor.\n\n#yapayzeka #python #fastapi' },
        { id: 22, baslik: 'Hibrit aramada RRF neden işe yarıyor', platform: 'x', adet: 1, olusturma: '2026-12-02T10:30:00Z', durum: 'onaylandi', gorsel_id: 6,
          metin: 'Vektör araması anlamı yakalar ama bazen tam dosya adını kaçırır. BM25 tam tersi. RRF ikisini tek skorda birleştirince RAG kalitesi ciddi artıyor. #rag #pgvector' },
        { id: 23, baslik: 'FastAPI ile ilk API', platform: 'instagram', adet: 1, olusturma: '2026-12-01T16:45:00Z', durum: 'yayinlandi', gorsel_id: null,
          metin: 'Kendi bilgisayarında çalışan bir içerik stüdyosu kurmak düşündüğünden sade: FastAPI + pgvector + MinIO.\n\n#yazilim #fastapi #selfhosted' },
      ],
      yolHaritalari: [
        { id: 4, sure: 'hafta', baslangic: '2026-12-07', durum: 'tamamlandi', olusturma: '2026-12-02T08:00:00Z',
          ogeler: [
            { tarih: '2026-12-07', platform: 'linkedin', konu: 'Görsel üretime referans resim desteği', icerik_id: 21 },
            { tarih: '2026-12-08', platform: 'x', konu: 'Hibrit aramada RRF neden işe yarıyor', icerik_id: 22 },
          ] },
      ],
      isler: [
        { is_id: 'done91', tur: 'yol_haritasi', durum: 'tamamlandi', asama: 'Tamamlandı (2 içerik üretildi)', ilerleme: 100, sonuc: { yol_haritasi_id: 4 }, hata: null },
      ],
      takipler: {},
      stil: { ton: 'samimi', emoji: 'az', hashtag_sayisi: 3, yasakli_ifadeler: ['devrim niteliğinde', 'oyun değiştirici'] },
      ornekler: [
        { id: 1, platform: 'linkedin', olusturma: '2026-11-28T12:00:00Z',
          metin: 'Geçen hafta kendi projem için küçük bir RAG denemesi yaptım. En büyük farkı chunk boyutunu küçültüp RRF eklediğimizde gördük.' },
        { id: 2, platform: 'x', olusturma: '2026-11-29T15:10:00Z',
          metin: 'Büyük modeller her sorunu çözmüyor; veriyi doğru parçalamak ve temiz bir prompt şablonu kurmak çoğu zaman işin %80’i.' },
      ],
    };
  }

  function yukle() {
    try {
      const kayit = localStorage.getItem(ANAHTAR);
      if (kayit) return JSON.parse(kayit);
    } catch {
      // bozuk kayıt varsa baştan başla
    }
    return baslangicVerisi();
  }

  const v = yukle();
  const kaydet = () => localStorage.setItem(ANAHTAR, JSON.stringify(v));
  const yeniId = () => ++v.sonId;
  const isIdUret = () => Math.random().toString(36).slice(2, 8);
  const simdi = () => new Date().toISOString();
  const rastgeleTohum = () => Math.floor(100000 + Math.random() * 899999);
  const bekle = (ms) => new Promise((r) => setTimeout(r, ms));

  const cevap = (status, veri = null) => ({ status, veri });
  const bulunamadi = (ne) => cevap(404, { detail: `${ne} bulunamadı` });
  const dogrulama = (alan, msg) => cevap(422, { detail: [{ loc: ['body', alan], msg, type: 'value_error' }] });

  function gorselEkle(icerikId, prompt, yazi, tohum) {
    const id = yeniId();
    const t = tohum ?? rastgeleTohum();
    v.gorseller.unshift({ id, icerik_id: icerikId, prompt, tohum: t, model: 'flux-2-klein-4b', boyut: 400000, olusturma: simdi(), link: sahteGorsel(t, yazi) });
    return id;
  }

  // Her sorguda işi bir adım ilerletiyoruz; 2-3 sorguda bitiyor.
  function isIlerlet(is) {
    const tk = v.takipler[is.is_id];
    if (!tk || is.durum === 'tamamlandi' || is.durum === 'hata') return;
    tk.sayac += 1;
    const p = tk.veri;

    if (tk.tur === 'yol_haritasi') {
      const gunSayisi = p.sure === 'gun' ? 1 : 7;
      const toplam = gunSayisi * p.platformlar.length;
      if (tk.sayac === 1) {
        Object.assign(is, { durum: 'calisiyor', asama: 'Plan yapılıyor', ilerleme: 25 });
      } else if (tk.sayac === 2) {
        Object.assign(is, { durum: 'calisiyor', asama: `${Math.ceil(toplam / 2)}/${toplam} içerik yazılıyor`, ilerleme: 55 });
      } else if (tk.sayac === 3 && p.gorsel) {
        Object.assign(is, { durum: 'calisiyor', asama: 'Görseller üretiliyor', ilerleme: 85 });
      } else {
        const ogeler = [];
        for (let g = 0; g < gunSayisi; g++) {
          const tarih = new Date(Date.now() + g * 86400000).toISOString().slice(0, 10);
          for (const platform of p.platformlar) {
            const konu = g === 0 ? `Bilgi tabanındaki son güncelleme (${platform})` : `Gün ${g + 1}: ${platform.toUpperCase()} teknik paylaşım`;
            const icerikId = yeniId();
            const gorselId = p.gorsel ? gorselEkle(icerikId, `Minimalist tech visual for: ${konu}`, konu) : null;
            v.icerikler.unshift({ id: icerikId, baslik: konu, platform, adet: 1, olusturma: simdi(), durum: 'taslak', metin: taslakMetin(konu, platform), gorsel_id: gorselId });
            ogeler.push({ tarih, platform, konu, icerik_id: icerikId });
          }
        }
        const yhId = yeniId();
        v.yolHaritalari.unshift({ id: yhId, sure: p.sure, baslangic: ogeler[0].tarih, durum: 'tamamlandi', olusturma: simdi(), ogeler });
        Object.assign(is, { durum: 'tamamlandi', asama: `Tamamlandı (${ogeler.length} içerik üretildi)`, ilerleme: 100, sonuc: { yol_haritasi_id: yhId } });
        delete v.takipler[is.is_id];
      }
    } else if (tk.tur === 'uretim') {
      if (tk.sayac === 1) {
        Object.assign(is, { durum: 'calisiyor', asama: 'Stil profili ile metin yazılıyor', ilerleme: 55 });
      } else {
        const icerikId = yeniId();
        const gorselId = p.gorsel ? gorselEkle(icerikId, `Editorial visual for "${p.konu}"`, p.konu) : null;
        v.icerikler.unshift({ id: icerikId, baslik: p.konu.slice(0, 100), platform: p.platform, adet: 1, olusturma: simdi(), durum: 'taslak', metin: taslakMetin(p.konu, p.platform), gorsel_id: gorselId });
        Object.assign(is, { durum: 'tamamlandi', asama: 'İçerik hazır', ilerleme: 100, sonuc: { icerik_id: icerikId } });
        delete v.takipler[is.is_id];
      }
    } else if (tk.tur === 'gorsel') {
      if (tk.sayac === 1) {
        Object.assign(is, { durum: 'calisiyor', asama: 'FLUX.2 klein ile görsel oluşturuluyor', ilerleme: 60 });
      } else {
        const icerik = v.icerikler.find((i) => i.id === p.icerik_id);
        const yazi = icerik ? icerik.baslik : `İçerik #${p.icerik_id}`;
        const gorselId = gorselEkle(p.icerik_id, `Studio card for: ${yazi}`, yazi, p.tohum);
        if (icerik) icerik.gorsel_id = gorselId;
        Object.assign(is, { durum: 'tamamlandi', asama: 'Görsel üretildi', ilerleme: 100, sonuc: { gorsel_id: gorselId } });
        delete v.takipler[is.is_id];
      }
    }
  }

  function isBaslat(tur, asama, veri) {
    const is_id = isIdUret();
    v.isler.unshift({ is_id, tur, durum: 'bekliyor', asama, ilerleme: 10, sonuc: null, hata: null });
    v.takipler[is_id] = { tur, sayac: 0, veri };
    return cevap(202, { is_id });
  }

  // [metot, yol kalıbı, işleyici]
  const rotalar = [
    ['GET', /^\/$/, () => cevap(200, { durum: 'çalışıyor' })],

    ['POST', /^\/yukle$/, (m, g) => {
      const dosya = g && g.get('dosya');
      if (!(dosya instanceof File)) return dogrulama('dosya', 'Dosya alanı zorunludur.');
      if (v.dosyalar.some((d) => d.ad.toLowerCase() === dosya.name.toLowerCase() && d.boyut === dosya.size)) {
        return cevap(409, { detail: 'Bu dosya zaten yüklenmiş' });
      }
      const hash = Math.random().toString(16).slice(2, 12);
      const yeni = { id: yeniId(), ad: dosya.name, tur: dosya.type || null, boyut: dosya.size, hash, yuklenme: simdi(), depo_anahtari: `yuklenenler/${hash}` };
      v.dosyalar.unshift(yeni);
      return cevap(201, yeni);
    }],
    ['GET', /^\/dosyalar$/, () => cevap(200, v.dosyalar)],
    ['GET', /^\/dosyalar\/(\d+)\/link$/, (m, g, q) => {
      const d = v.dosyalar.find((x) => x.id === Number(m[1]));
      if (!d) return bulunamadi('Dosya');
      const sure = Math.min(3600, Math.max(60, Number(q.get('sure')) || 300));
      return cevap(200, { link: `http://localhost:9000/content-creator/${d.depo_anahtari}?X-Amz-Expires=${sure}`, gecerlilik_sn: sure });
    }],
    ['DELETE', /^\/dosyalar\/(\d+)$/, (m) => {
      const i = v.dosyalar.findIndex((x) => x.id === Number(m[1]));
      if (i === -1) return bulunamadi('Dosya');
      v.dosyalar.splice(i, 1);
      return cevap(204);
    }],

    ['POST', /^\/sor$/, (m, g) => {
      const soru = ((g && g.soru) || '').trim();
      if (soru.length < 2) return dogrulama('soru', 'Soru en az 2 karakter olmalıdır.');
      // 503 ekranını denemek için soruya "503" yaz
      if (soru.includes('503')) return cevap(503, { detail: 'Model meşgul, biraz sonra dene' });
      if (soru.toLowerCase().includes('görsel')) {
        return cevap(200, { cevap: 'Görsel üretiminde Cloudflare Workers AI üzerindeki FLUX.2 klein (flux-2-klein-4b) modeli kullanılıyor. Tohum verilirse aynı görsel tekrar üretilebiliyor.', kaynaklar: ['src/content_creator/modeller/gorsel_uretici.py', 'README.md'] });
      }
      return cevap(200, { cevap: `"${soru}" için özet: Sistem pgvector hibrit aramasıyla (RRF) ilgili parçaları bulup cevabı onlardan üretiyor.`, kaynaklar: v.dosyalar.slice(0, 2).map((d) => d.ad) });
    }],

    ['POST', /^\/yol-haritasi$/, (m, g) => {
      if (!g || !Array.isArray(g.platformlar) || g.platformlar.length === 0) return dogrulama('platformlar', 'En az bir platform seçilmelidir.');
      if (v.isler.some((i) => i.tur === 'yol_haritasi' && (i.durum === 'bekliyor' || i.durum === 'calisiyor'))) {
        return cevap(409, { detail: 'Zaten çalışan bir yol haritası planı var' });
      }
      return isBaslat('yol_haritasi', 'Plan yapılıyor', { sure: g.sure === 'gun' ? 'gun' : 'hafta', platformlar: g.platformlar, gorsel: Boolean(g.gorsel) });
    }],
    ['GET', /^\/yol-haritalari$/, () => cevap(200, v.yolHaritalari.map(({ ogeler, ...ozet }) => ozet))],
    ['GET', /^\/yol-haritalari\/(\d+)$/, (m) => {
      const y = v.yolHaritalari.find((x) => x.id === Number(m[1]));
      return y ? cevap(200, y) : bulunamadi('Yol haritası');
    }],

    ['POST', /^\/uretim$/, (m, g) => {
      const konu = ((g && g.konu) || '').trim();
      if (konu.length < 3) return dogrulama('konu', 'Konu en az 3 karakter olmalıdır.');
      if (!PLATFORMLAR.includes(g.platform)) return dogrulama('platform', 'Geçerli bir platform seçin.');
      return isBaslat('uretim', 'Bilgi tabanı taranıyor', { konu, platform: g.platform, gorsel: Boolean(g.gorsel) });
    }],

    ['GET', /^\/isler$/, () => cevap(200, v.isler.slice(0, 20))],
    ['GET', /^\/isler\/([\w-]+)$/, (m) => {
      const is = v.isler.find((x) => x.is_id === m[1]);
      if (!is) return bulunamadi('İş');
      isIlerlet(is);
      return cevap(200, is);
    }],

    ['POST', /^\/icerikler$/, (m, g) => {
      const baslik = ((g && g.baslik) || '').trim();
      if (baslik.length < 3 || baslik.length > 100) return dogrulama('baslik', 'Başlık 3–100 karakter arasında olmalıdır.');
      if (!PLATFORMLAR.includes(g.platform)) return dogrulama('platform', 'Platform linkedin, instagram veya x olmalıdır.');
      const adet = Number(g.adet ?? 1);
      if (!Number.isInteger(adet) || adet < 1 || adet > 10) return dogrulama('adet', 'Adet 1–10 arasında olmalıdır.');
      const yeni = { id: yeniId(), baslik, platform: g.platform, adet, olusturma: simdi(), durum: 'taslak', metin: null, gorsel_id: null };
      v.icerikler.unshift(yeni);
      return cevap(201, yeni);
    }],
    ['GET', /^\/icerikler$/, (m, g, q) => {
      let liste = v.icerikler;
      if (q.get('platform')) liste = liste.filter((i) => i.platform === q.get('platform'));
      if (q.get('durum')) liste = liste.filter((i) => i.durum === q.get('durum'));
      const limit = Math.min(100, Math.max(1, Number(q.get('limit')) || 100));
      return cevap(200, liste.slice(0, limit));
    }],
    ['GET', /^\/icerikler\/(\d+)$/, (m) => {
      const i = v.icerikler.find((x) => x.id === Number(m[1]));
      return i ? cevap(200, i) : bulunamadi('İçerik');
    }],
    ['PATCH', /^\/icerikler\/(\d+)$/, (m, g) => {
      const i = v.icerikler.find((x) => x.id === Number(m[1]));
      if (!i) return bulunamadi('İçerik');
      if (g.metin !== undefined) i.metin = g.metin;
      if (g.durum) i.durum = g.durum;
      return cevap(200, i);
    }],
    ['DELETE', /^\/icerikler\/(\d+)$/, (m) => {
      const idx = v.icerikler.findIndex((x) => x.id === Number(m[1]));
      if (idx === -1) return bulunamadi('İçerik');
      v.icerikler.splice(idx, 1);
      return cevap(204);
    }],

    ['GET', /^\/gorseller$/, () => cevap(200, v.gorseller)],
    ['POST', /^\/gorseller$/, (m, g) => {
      if (!v.icerikler.some((i) => i.id === g.icerik_id)) return bulunamadi('İçerik');
      return isBaslat('gorsel', 'Görsel kuyruğa alındı', { icerik_id: g.icerik_id, tohum: g.tohum ?? null });
    }],

    ['GET', /^\/stil$/, () => cevap(200, v.stil)],
    ['PUT', /^\/stil$/, (m, g) => {
      const n = Number(g.hashtag_sayisi);
      if (!Number.isInteger(n) || n < 0 || n > 30) return dogrulama('hashtag_sayisi', 'Hashtag sayısı 0–30 arasında olmalıdır.');
      v.stil = { ton: g.ton, emoji: g.emoji, hashtag_sayisi: n, yasakli_ifadeler: g.yasakli_ifadeler || [] };
      return cevap(200, v.stil);
    }],
    ['GET', /^\/stil\/ornekler$/, () => cevap(200, v.ornekler)],
    ['POST', /^\/stil\/ornekler$/, (m, g) => {
      const metin = ((g && g.metin) || '').trim();
      if (metin.length < 50 || metin.length > 3000) return dogrulama('metin', 'Örnek gönderi metni 50–3000 karakter arasında olmalıdır.');
      if (!PLATFORMLAR.includes(g.platform)) return dogrulama('platform', 'Geçerli bir platform seçin.');
      const yeni = { id: yeniId(), platform: g.platform, metin, olusturma: simdi() };
      v.ornekler.unshift(yeni);
      return cevap(201, yeni);
    }],
    ['DELETE', /^\/stil\/ornekler\/(\d+)$/, (m) => {
      const idx = v.ornekler.findIndex((x) => x.id === Number(m[1]));
      if (idx === -1) return bulunamadi('Örnek');
      v.ornekler.splice(idx, 1);
      return cevap(204);
    }],
  ];

  async function istek(metot, tamYol, govde) {
    // gerçek bir sunucu gibi biraz beklet
    await bekle(metot === 'POST' && tamYol === '/sor' ? 700 : 200);
    const [yol, sorgu = ''] = tamYol.split('?');
    for (const [rMetot, kalip, isleyici] of rotalar) {
      if (rMetot !== metot) continue;
      const eslesme = yol.match(kalip);
      if (!eslesme) continue;
      const sonuc = isleyici(eslesme, govde, new URLSearchParams(sorgu));
      kaydet();
      // gerçek API gibi kopya dön, sayfa veriyi değiştirse de depo bozulmasın
      return { status: sonuc.status, veri: sonuc.veri === null ? null : JSON.parse(JSON.stringify(sonuc.veri)) };
    }
    return cevap(404, { detail: 'Not Found' });
  }

  return { istek };
})();

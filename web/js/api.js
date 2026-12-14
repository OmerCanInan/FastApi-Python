// Backend'e giden bütün istekler buradan geçiyor.
// Giriş (login) eklenince token header'ı sadece basliklar() fonksiyonuna eklenecek.

const API_URL = (window.AYARLAR.API_URL || 'http://localhost:8000').replace(/\/+$/, '');

class ApiHatasi extends Error {
  constructor(status, mesaj, alanHatalari = {}) {
    super(mesaj);
    this.status = status;
    this.alanHatalari = alanHatalari;
    // 0 = bağlantı yok, 5xx = sunucu hatası. İkisinde de "Tekrar dene" gösteriyoruz.
    this.sunucuHatasi = status === 0 || status >= 500;
    // FastAPI tanımlı olmayan route için {"detail": "Not Found"} döner (Planlı endpoint).
    this.planliEksik = status === 404 && mesaj === 'Not Found';
  }
}

function basliklar(formMu) {
  const h = {};
  if (!formMu) h['Content-Type'] = 'application/json';
  return h;
}

// API'nin hata cevabını tek biçime çeviriyor.
// 404/409/503: {"detail": "Türkçe mesaj"}
// 422: {"detail": [{"loc": [..., "alan"], "msg": "..."}]}
function hataCoz(status, veri) {
  if (veri && typeof veri.detail === 'string') {
    return new ApiHatasi(status, veri.detail);
  }
  if (veri && Array.isArray(veri.detail)) {
    const alanlar = {};
    for (const oge of veri.detail) {
      if (oge && Array.isArray(oge.loc) && oge.loc.length > 0) {
        const alan = String(oge.loc[oge.loc.length - 1]);
        if (!alanlar[alan]) alanlar[alan] = oge.msg;
      }
    }
    return new ApiHatasi(status, t('app.validationError'), alanlar);
  }
  return new ApiHatasi(status, t('app.unexpectedError'));
}

async function istek(metot, yol, govde) {
  const formMu = govde instanceof FormData;

  if (window.AYARLAR.MOCK) {
    const cevap = await MOCK.istek(metot, yol, govde);
    if (cevap.status >= 400) throw hataCoz(cevap.status, cevap.veri);
    return cevap.veri;
  }

  let yanit;
  try {
    yanit = await fetch(API_URL + yol, {
      method: metot,
      headers: basliklar(formMu),
      body: govde === undefined ? undefined : formMu ? govde : JSON.stringify(govde),
    });
  } catch {
    throw new ApiHatasi(0, t('app.networkError'));
  }

  if (!yanit.ok) {
    let veri = null;
    try {
      veri = await yanit.json();
    } catch {
      // gövde JSON değilse genel mesaj gösterilecek
    }
    throw hataCoz(yanit.status, veri);
  }
  if (yanit.status === 204) return null;
  return yanit.json();
}

function sorguYap(parametreler) {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(parametreler)) {
    if (v !== undefined && v !== null && v !== '') q.set(k, String(v));
  }
  const s = q.toString();
  return s ? '?' + s : '';
}

// 24 uç noktanın hepsi
const api = {
  saglik: () => istek('GET', '/'),

  dosyaYukle: (dosya) => {
    const form = new FormData();
    form.append('dosya', dosya);
    return istek('POST', '/yukle', form);
  },
  dosyalar: () => istek('GET', '/dosyalar'),
  dosyaLinki: (id, sure = 300) => istek('GET', `/dosyalar/${id}/link?sure=${sure}`),
  dosyaSil: (id) => istek('DELETE', `/dosyalar/${id}`),

  sor: (soru) => istek('POST', '/sor', { soru }),

  yolHaritasiBaslat: (govde) => istek('POST', '/yol-haritasi', govde),
  yolHaritalari: () => istek('GET', '/yol-haritalari'),
  yolHaritasi: (id) => istek('GET', `/yol-haritalari/${id}`),

  uretimBaslat: (govde) => istek('POST', '/uretim', govde),

  isler: () => istek('GET', '/isler'),
  is: (isId) => istek('GET', `/isler/${isId}`),

  icerikEkle: (govde) => istek('POST', '/icerikler', govde),
  icerikler: (filtre = {}) => istek('GET', '/icerikler' + sorguYap(filtre)),
  icerik: (id) => istek('GET', `/icerikler/${id}`),
  icerikGuncelle: (id, govde) => istek('PATCH', `/icerikler/${id}`, govde),
  icerikSil: (id) => istek('DELETE', `/icerikler/${id}`),

  gorseller: () => istek('GET', '/gorseller'),
  gorselUret: (icerikId, tohum = null) => istek('POST', '/gorseller', { icerik_id: icerikId, tohum }),

  stil: () => istek('GET', '/stil'),
  stilKaydet: (govde) => istek('PUT', '/stil', govde),
  ornekler: () => istek('GET', '/stil/ornekler'),
  ornekEkle: (govde) => istek('POST', '/stil/ornekler', govde),
  ornekSil: (id) => istek('DELETE', `/stil/ornekler/${id}`),
};

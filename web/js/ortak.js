// Bütün sayfaların kullandığı yardımcılar: metinler, tarih biçimi, rozetler,
// yükleniyor/boş/hata kutuları, iş takibi ve sayfanın üst menüsü.

// ---------- Metinler ----------
function t(anahtar) {
  let deger = window.METINLER;
  for (const parca of anahtar.split('.')) {
    if (deger && typeof deger === 'object' && parca in deger) deger = deger[parca];
    else return anahtar;
  }
  return typeof deger === 'string' ? deger : anahtar;
}

// ---------- Element oluşturma ----------
// el('div', { class: 'kutu' }, 'metin', baskaElement)
// Metinler textContent ile ekleniyor, API'den gelen yazı HTML olarak çalışmıyor.
function el(etiket, ozellikler = {}, ...cocuklar) {
  const e = document.createElement(etiket);
  for (const [k, v] of Object.entries(ozellikler || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on') && typeof v === 'function') e.addEventListener(k.slice(2), v);
    else if (k === 'style' && typeof v === 'object') Object.assign(e.style, v);
    else if (k === 'value' || (k in e && k !== 'list' && typeof v !== 'string')) e[k] = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of cocuklar.flat(Infinity)) {
    if (c === null || c === undefined || c === false) continue;
    e.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return e;
}

function temizleVeEkle(kap, ...cocuklar) {
  kap.replaceChildren();
  for (const c of cocuklar.flat(Infinity)) if (c) kap.append(c);
}

const sorguParametresi = (ad) => new URLSearchParams(location.search).get(ad);

// ---------- Biçimlendirme ----------
const PLATFORM_SINIRLARI = { x: 280, linkedin: 3000, instagram: 2200 };

// API tarihleri UTC geliyor, İstanbul saatiyle gösteriyoruz
function tarihSaat(iso) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return new Intl.DateTimeFormat('tr-TR', {
    timeZone: 'Europe/Istanbul',
    year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  }).format(d);
}

function kisaGun(gun) {
  const d = new Date(gun + 'T00:00:00Z');
  if (Number.isNaN(d.getTime())) return gun;
  return new Intl.DateTimeFormat('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'short', weekday: 'short' }).format(d);
}

function boyut(bayt) {
  if (bayt < 1024) return bayt + ' B';
  if (bayt < 1024 * 1024) return (bayt / 1024).toFixed(1) + ' KB';
  return (bayt / (1024 * 1024)).toFixed(2) + ' MB';
}

// ---------- Küçük bileşenler ----------
const platformRozeti = (p) => el('span', { class: `rozet rozet-${p}` }, t(`platforms.${p}`));
const durumRozeti = (d) => el('span', { class: `rozet rozet-${d}` }, t(`statuses.${d}`));

function kopyalaButonu(metin) {
  const b = el('button', { type: 'button', class: 'btn btn-kucuk', disabled: !metin }, t('app.copy'));
  b.addEventListener('click', async () => {
    await navigator.clipboard.writeText(metin);
    b.textContent = t('app.copied');
    setTimeout(() => (b.textContent = t('app.copy')), 1800);
  });
  return b;
}

function iskelet(satir = 3) {
  const kap = el('div', { class: 'alt-alta', 'aria-busy': 'true' });
  for (let i = 0; i < satir; i++) kap.append(el('div', { class: 'iskelet' }));
  return kap;
}

function bosDurum(mesaj, butonYazisi, tikla) {
  return el('div', { class: 'bos-durum' },
    el('div', {}, mesaj),
    butonYazisi && tikla ? el('button', { type: 'button', class: 'btn btn-ana', onclick: tikla }, butonYazisi) : null,
  );
}

const planliEksik = (hata) => hata instanceof ApiHatasi && hata.planliEksik;

// tekrarDene verilirse ve hata 5xx/bağlantı hatasıysa buton çıkar
function hataKutusu(hata, tekrarDene, planliMesaj) {
  if (planliEksik(hata)) return bilgiKutusu(planliMesaj || t('app.plannedEndpoint'));
  const mesaj = hata instanceof Error ? hata.message : String(hata);
  const buton = tekrarDene && (!(hata instanceof ApiHatasi) || hata.sunucuHatasi)
    ? el('button', { type: 'button', class: 'btn btn-kucuk', onclick: tekrarDene }, t('app.retry'))
    : null;
  return el('div', { class: 'uyari uyari-hata', role: 'alert' }, el('span', {}, mesaj), buton);
}

const bilgiKutusu = (mesaj, tur = 'bilgi') => el('div', { class: `uyari uyari-${tur}` }, mesaj);

// 1 saniyeden kısa sürerse iskelet hiç görünmesin
async function yukleniyorGoster(kap, is, satir = 3) {
  const zamanlayici = setTimeout(() => temizleVeEkle(kap, iskelet(satir)), 1000);
  try {
    return await is;
  } finally {
    clearTimeout(zamanlayici);
  }
}

function onizlemeKarti(icerik, gorsel) {
  const metin = icerik.metin || '';
  const sinir = PLATFORM_SINIRLARI[icerik.platform] || 3000;
  const asildi = metin.length > sinir;
  return el('div', { class: 'onizleme-kutu' },
    el('div', { class: 'satir arasi-acik' },
      el('div', { class: 'satir' }, platformRozeti(icerik.platform), el('span', { class: 'soluk' }, tarihSaat(icerik.olusturma))),
      kopyalaButonu(metin),
    ),
    el('strong', {}, icerik.baslik),
    el('div', { style: { whiteSpace: 'pre-wrap' } }, metin || el('span', { class: 'soluk' }, t('icerikler.noTextYet'))),
    gorsel ? el('img', { class: 'onizleme-resim', src: gorsel.link, alt: gorsel.prompt }) : null,
    el('div', { class: 'satir arasi-acik', style: { color: asildi ? 'var(--danger)' : 'var(--text-muted)', fontSize: '12.5px' } },
      el('span', {}, `${t('icerikler.charCount')}: ${metin.length} / ${sinir}`),
      asildi ? el('strong', {}, t('icerikler.charLimitExceeded')) : null,
    ),
  );
}

function isKarti(is, baslik) {
  const aktif = is.durum === 'bekliyor' || is.durum === 'calisiyor';
  const yuzde = Math.min(100, Math.max(0, is.ilerleme));
  return el('div', { class: 'is-karti alt-alta', style: { gap: '8px' } },
    el('div', { class: 'satir arasi-acik' },
      el('div', { class: 'satir' },
        aktif ? el('span', { class: 'donen' }) : null,
        el('strong', {}, baslik || t(`jobTypes.${is.tur}`)),
        el('span', { class: 'soluk' }, '#' + is.is_id),
      ),
      durumRozeti(is.durum),
    ),
    el('div', { class: 'satir arasi-acik' }, el('span', { class: 'soluk' }, is.asama), el('span', { class: 'soluk', style: { fontWeight: '600' } }, `%${is.ilerleme}`)),
    el('div', { class: 'ilerleme-cubuk' }, el('div', { class: 'ilerleme-dolgu', style: { width: yuzde + '%' } })),
    aktif ? el('div', { class: 'soluk' }, t('app.cannotCancelJob')) : null,
    is.durum === 'hata' && is.hata ? el('div', { class: 'uyari uyari-hata' }, is.hata) : null,
  );
}

// ---------- Form hataları (422) ----------
// Inputların name'i API alan adıyla aynı; hata gelen alanı kırmızı yapıp altına mesaj yazıyoruz.
function formHatalariniTemizle(form) {
  form.querySelectorAll('.hatali').forEach((g) => g.classList.remove('hatali'));
  form.querySelectorAll('.hata-yazisi').forEach((y) => y.remove());
}

function formHatalariniGoster(form, alanHatalari) {
  formHatalariniTemizle(form);
  for (const [alan, mesaj] of Object.entries(alanHatalari || {})) {
    const girdi = form.querySelector(`[name="${alan}"]`);
    if (!girdi) continue;
    girdi.classList.add('hatali');
    girdi.closest('.alan')?.append(el('span', { class: 'hata-yazisi' }, mesaj));
  }
  return Object.keys(alanHatalari || {}).length > 0;
}

// ---------- Uzun iş takibi ----------
// İşin id'si localStorage'da duruyor; sayfa yenilense de takip kaldığı yerden devam ediyor.
// Bağlantı bir anlığına koparsa hemen bırakmıyoruz, 3 hata üst üste gelirse bırakıyoruz.
function isTakibi({ anahtar, tur, guncellendi, bitti }) {
  let zamanlayici = null;
  let hataSayisi = 0;

  function birak() {
    localStorage.removeItem(anahtar);
    clearTimeout(zamanlayici);
  }

  async function sorgula(isId) {
    try {
      const is = await api.is(isId);
      hataSayisi = 0;
      guncellendi(is, null);
      if (is.durum === 'tamamlandi') {
        birak();
        if (bitti) bitti(is);
        return;
      }
      if (is.durum === 'hata') {
        birak();
        return;
      }
    } catch (hata) {
      hataSayisi += 1;
      if ((hata instanceof ApiHatasi && hata.status === 404) || hataSayisi >= 3) {
        birak();
        guncellendi(null, hata.message || 'İş durumu alınamadı');
        return;
      }
    }
    zamanlayici = setTimeout(() => sorgula(isId), 2000);
  }

  function baslat(isId) {
    clearTimeout(zamanlayici);
    localStorage.setItem(anahtar, isId);
    guncellendi({ is_id: isId, tur, durum: 'bekliyor', asama: 'İş başlatıldı...', ilerleme: 5, sonuc: null, hata: null }, null);
    sorgula(isId);
  }

  // sayfa açılınca yarım kalmış iş varsa devam et
  const kalan = localStorage.getItem(anahtar);
  if (kalan) sorgula(kalan);

  return { baslat, calisiyorMu: () => localStorage.getItem(anahtar) !== null };
}

// ---------- Sayfa düzeni ----------
const MENU = [
  ['index.html', 'nav.panel'],
  ['yol-haritasi.html', 'nav.yolHaritasi'],
  ['icerikler.html', 'nav.icerikler'],
  ['uretim.html', 'nav.uretim'],
  ['dosyalar.html', 'nav.dosyalar'],
  ['sor.html', 'nav.sor'],
  ['gorseller.html', 'nav.gorseller'],
  ['stil.html', 'nav.stil'],
];

// Her sayfa bunu çağırıyor; içeriğin konacağı kutuyu döner.
function sayfaKur(aktifSayfa, baslikAnahtari, aciklamaAnahtari, ...sagButonlar) {
  document.title = `${t(baslikAnahtari)} · ${t('app.name')}`;
  const durumYazisi = el('span', {}, '...');
  const durumNokta = el('span', { class: 'durum-nokta' });

  const menu = el('nav', { class: 'menu' },
    MENU.map(([dosya, anahtar]) => el('a', { href: dosya, class: dosya === aktifSayfa ? 'active' : null }, t(anahtar))),
  );

  const ust = el('header', { class: 'ust-bar' },
    el('div', { class: 'ust-baslik' },
      el('div', { class: 'satir' },
        el('a', { href: 'index.html', class: 'marka' }, t('app.name')),
        el('span', { class: 'soluk' }, t('app.subtitle')),
      ),
      el('div', { class: 'durum-hap', title: API_URL },
        durumNokta,
        el('span', {}, window.AYARLAR.MOCK ? t('app.mockBadge') : t('app.liveBadge')),
        el('span', {}, '·'),
        durumYazisi,
      ),
    ),
    menu,
  );

  const icerik = el('div', { class: 'alt-alta' });
  const sinirMetni = Object.entries(PLATFORM_SINIRLARI)
    .map(([p, s]) => `${t(`platforms.${p}`)} ${s}`)
    .join(' · ');
  const sinirlar = el('footer', { class: 'alt-bilgi' },
    el('span', {}, `Platform karakter sınırları: ${sinirMetni}`),
    el('span', {}, API_URL),
  );

  const baslikAlani = el('div', { class: 'baslik-alani' },
    el('div', {}, el('h1', {}, t(baslikAnahtari)), el('p', {}, t(aciklamaAnahtari))),
    sagButonlar.length ? el('div', { class: 'satir' }, sagButonlar) : null,
  );

  document.getElementById('uygulama').replaceChildren(
    el('div', { class: 'sayfa' }, ust, el('main', { class: 'alt-alta' }, baslikAlani, icerik), sinirlar),
  );

  api.saglik()
    .then((c) => {
      const acik = c.durum === 'çalışıyor';
      durumYazisi.textContent = acik ? t('app.backendStatusOnline') : t('app.backendStatusOffline');
      durumNokta.className = 'durum-nokta ' + (acik ? 'acik' : 'kapali');
    })
    .catch(() => {
      durumYazisi.textContent = t('app.backendStatusOffline');
      durumNokta.className = 'durum-nokta kapali';
    });

  return icerik;
}

// Basit modal; kapat() fonksiyonu döner
function modalAc(baslik, ...govde) {
  const arka = el('div', { class: 'modal-arkaplan' });
  const kapat = () => arka.remove();
  arka.addEventListener('click', (e) => e.target === arka && kapat());
  arka.append(el('div', { class: 'modal-kutu alt-alta' },
    el('div', { class: 'satir arasi-acik' },
      el('h2', { style: { margin: 0 } }, baslik),
      el('button', { type: 'button', class: 'btn btn-kucuk', onclick: kapat }, t('app.close')),
    ),
    govde,
  ));
  document.body.append(arka);
  return kapat;
}

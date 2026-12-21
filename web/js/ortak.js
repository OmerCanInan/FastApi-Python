// Bütün sayfaların kullandığı yardımcılar: metinler, tarih biçimi, rozetler,
// yükleniyor/boş/hata kutuları, iş takibi, sol menü ve sohbet düzeni.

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
  if (e.classList.contains('alan')) etiketiBagla(e);
  return e;
}

// .alan içindeki label'ı altındaki girdiye bağlar (yazıya tıklayınca girdi seçilsin, ekran okuyucu adını okusun)
let sonGirdiNo = 0;
function etiketiBagla(alan) {
  const etiket = alan.querySelector(':scope > label');
  const girdi = alan.querySelector('input, select, textarea');
  if (!etiket || !girdi || etiket.contains(girdi) || girdi.type === 'checkbox') return;
  if (!girdi.id) girdi.id = 'girdi-' + ++sonGirdiNo;
  etiket.htmlFor = girdi.id;
}

// ---------- İkonlar ----------
// Hepsi aynı çizgi kalınlığında, dışarıdan dosya yüklenmiyor
const IKONLAR = {
  menu: '<path d="M4 7h16M4 12h16M4 17h10"/>',
  kapat: '<path d="M6 6l12 12M18 6L6 18"/>',
  gonder: '<path d="M12 19V5M6 11l6-6 6 6"/>',
  yeni: '<path d="M12 5v14M5 12h14"/>',
  icerikler: '<path d="M6 4h12v16H6zM9 9h6M9 13h6"/>',
  takvim: '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
  gorsel: '<path d="M4 5h16v14H4zM4 16l5-5 4 4 2-2 5 5"/><circle cx="15.5" cy="9" r="1.2"/>',
  dosya: '<path d="M4 6h6l2 2h8v11H4z"/>',
  soru: '<path d="M4 5h16v11H11l-4 4v-4H4z"/>',
  stil: '<path d="M5 19l1-4L16 5l3 3L9 18zM14 7l3 3"/>',
  panel: '<path d="M5 20v-7M12 20V4M19 20v-10"/>',
};
function ikon(ad) {
  const kap = document.createElement('template');
  kap.innerHTML = `<svg class="ikon" viewBox="0 0 24 24" aria-hidden="true">${IKONLAR[ad]}</svg>`;
  return kap.content.firstChild;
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

// İş bitti ama bakılması gereken noktalar var (ör. görsel üretilemedi, metin sınırı aşıyor)
function uyariListesi(is) {
  const uyarilar = (is.sonuc && is.sonuc.uyarilar) || [];
  if (!uyarilar.length) return null;
  return el('div', { class: 'uyari uyari-dikkat', role: 'status' },
    el('div', {}, el('strong', {}, t('app.warningsTitle')), el('ul', {}, uyarilar.map((u) => el('li', {}, u)))));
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
    uyariListesi(is),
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
// Ana ekran sohbet kutusu. Geri kalan her şey sol üstteki menüde.
const MENU = [
  ['index.html', 'nav.yeni', 'yeni'],
  null,
  ['icerikler.html', 'nav.icerikler', 'icerikler'],
  ['yol-haritasi.html', 'nav.yolHaritasi', 'takvim'],
  ['gorseller.html', 'nav.gorseller', 'gorsel'],
  null,
  ['dosyalar.html', 'nav.dosyalar', 'dosya'],
  ['sor.html', 'nav.sor', 'soru'],
  ['stil.html', 'nav.stil', 'stil'],
  null,
  ['panel.html', 'nav.panel', 'panel'],
];

function menuKur(aktifSayfa) {
  const durumNokta = el('span', { class: 'durum-nokta' });
  const durumYazisi = el('span', {}, t('app.backendChecking'));

  const menu = el('dialog', { class: 'menu', id: 'menu', 'aria-label': t('nav.menu') },
    el('div', { class: 'menu-ust' },
      el('button', { type: 'button', class: 'ikon-btn', 'aria-label': t('nav.menuClose'), onclick: () => menu.close() }, ikon('kapat')),
      el('span', { class: 'marka' }, t('app.name')),
    ),
    el('nav', {}, MENU.map((oge) => {
      if (!oge) return el('div', { class: 'menu-bosluk' });
      const [dosya, anahtar, ikonAdi] = oge;
      return el('a', { href: dosya, 'aria-current': dosya === aktifSayfa ? 'page' : null }, ikon(ikonAdi), t(anahtar));
    })),
    el('div', { class: 'menu-alt', title: API_URL },
      durumNokta,
      el('span', {}, durumYazisi, window.AYARLAR.MOCK ? ` · ${t('app.mockBadge')}` : null),
    ),
  );
  // menünün dışına tıklayınca kapansın (Esc'i dialog kendisi hallediyor)
  menu.addEventListener('click', (e) => e.target === menu && menu.close());

  api.saglik()
    .then((c) => c.durum === 'çalışıyor')
    .catch(() => false)
    .then((acik) => {
      durumYazisi.textContent = t(acik ? 'app.backendStatusOnline' : 'app.backendStatusOffline');
      durumNokta.classList.add(acik ? 'acik' : 'kapali');
    });

  return menu;
}

function cerceveKur(aktifSayfa, baslik, ana) {
  document.title = `${baslik} · ${t('app.name')}`;
  const menu = menuKur(aktifSayfa);
  const ust = el('header', { class: 'ust-bar' },
    el('button', { type: 'button', class: 'menu-btn', 'aria-haspopup': 'dialog', 'aria-controls': 'menu', onclick: () => menu.showModal() },
      ikon('menu'), t('nav.menu')),
    aktifSayfa === 'index.html' ? null : el('a', { href: 'index.html', class: 'menu-btn' }, ikon('yeni'), t('nav.yeni')),
  );
  document.getElementById('uygulama').replaceChildren(ust, ana, menu);
}

// Menüdeki sayfalar bunu çağırıyor; içeriğin konacağı kutuyu döner.
function sayfaKur(aktifSayfa, baslikAnahtari, aciklamaAnahtari, ...sagButonlar) {
  const icerik = el('div', { class: 'alt-alta' });
  cerceveKur(aktifSayfa, t(baslikAnahtari), el('main', { class: 'sayfa' },
    el('div', { class: 'baslik-alani' },
      el('div', {}, el('h1', {}, t(baslikAnahtari)), el('p', {}, t(aciklamaAnahtari))),
      sagButonlar.length ? el('div', { class: 'satir' }, sagButonlar) : null,
    ),
    icerik,
  ));
  return icerik;
}

// Sohbet ekranları (içerik üret, dosyalara sor). Boşken kutu ekranın ortasında,
// ilk mesajdan sonra altta duruyor ve konuşma üstünde akıyor.
function sohbetKur(aktifSayfa, { baslik, girdiAdi, girdiEtiketi, ornek, gonderYazisi, araclar = [], altinda = null, gonder }) {
  const girdi = el('textarea', { class: 'yaz-girdi', name: girdiAdi, rows: 2, placeholder: ornek, 'aria-label': girdiEtiketi });
  const gonderBtn = el('button', { type: 'submit', class: 'yaz-gonder', 'aria-label': gonderYazisi, title: gonderYazisi }, ikon('gonder'));
  const form = el('form', { class: 'yaz' },
    el('div', { class: 'alan' }, girdi),
    el('div', { class: 'yaz-alt' }, el('div', { class: 'yaz-araclar' }, araclar), gonderBtn),
  );
  const akis = el('div', { class: 'akis', 'aria-live': 'polite' });
  const karsilama = el('h1', { class: 'karsilama' }, baslik);
  const ana = el('main', { class: 'sohbet bos' }, karsilama, akis, el('div', { class: 'yaz-yuva' }, form, altinda));

  const boyutla = () => {
    girdi.style.height = 'auto';
    girdi.style.height = girdi.scrollHeight + 'px';
  };
  girdi.addEventListener('input', boyutla);
  // Enter gönderir, Shift+Enter alt satıra geçer
  girdi.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' || e.shiftKey || e.isComposing) return;
    e.preventDefault();
    if (!gonderBtn.disabled) form.requestSubmit();
  });
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const yazi = girdi.value.trim();
    formHatalariniTemizle(form);
    if (yazi) gonder(yazi);
    else girdi.focus();
  });

  cerceveKur(aktifSayfa, baslik, ana);
  girdi.focus({ preventScroll: true });

  const sonaKaydir = () => requestAnimationFrame(() => window.scrollTo({ top: document.body.scrollHeight }));
  return {
    form,
    girdi,
    sonaKaydir,
    mesgul: (evet) => { gonderBtn.disabled = evet; },
    yaz: (yazi) => { girdi.value = yazi; boyutla(); },
    // Kullanıcının mesajını ekler, cevabın konacağı boş kutuyu döner
    turEkle: (soru, ekBilgi) => {
      karsilama.className = 'gizli-baslik';
      ana.classList.remove('bos');
      const cevap = el('div', { class: 'cevap' });
      const tur = el('section', { class: 'tur' },
        el('div', { class: 'mesaj-kullanici' }, soru, ekBilgi ? el('div', { class: 'soluk' }, ekBilgi) : null), cevap);
      akis.append(tur);
      sonaKaydir();
      return cevap;
    },
    // Uzun cevapta ekranı sona değil, sorunun başına getirir ki metin baştan okunsun
    basaKaydir: (cevap) => requestAnimationFrame(() => cevap.parentElement.scrollIntoView({ block: 'start' })),
    turSil: (cevap) => {
      cevap.parentElement.remove();
      if (akis.children.length) return;
      karsilama.className = 'karsilama';
      ana.classList.add('bos');
    },
  };
}

// Basit modal; kapat() fonksiyonu döner
function modalAc(baslik, ...govde) {
  const modal = el('dialog', { class: 'modal', 'aria-label': baslik });
  const kapat = () => modal.close();
  modal.addEventListener('close', () => modal.remove());
  modal.addEventListener('click', (e) => e.target === modal && kapat());
  modal.append(el('div', { class: 'modal-kutu alt-alta' },
    el('div', { class: 'satir arasi-acik' },
      el('h2', {}, baslik),
      el('button', { type: 'button', class: 'ikon-btn', 'aria-label': t('app.close'), onclick: kapat }, ikon('kapat')),
    ),
    govde,
  ));
  document.body.append(modal);
  modal.showModal();
  return kapat;
}

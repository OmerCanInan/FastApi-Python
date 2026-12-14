// Stil profili: ton/emoji/hashtag/yasaklı ifadeler + kullanıcının örnek gönderileri

const govde = sayfaKur('stil.html', 'stil.title', 'stil.description');

let yasakliIfadeler = [];

// ---- Ayarlar formu ----
const secim = (ad, degerler, grup) =>
  el('select', { class: 'girdi', name: ad }, degerler.map((d) => el('option', { value: d }, t(`stil.${grup}.${d}`))));

const ayarMesaji = el('div');
const yasakliListe = el('div', { class: 'satir' });
const yasakliGirdi = el('input', { class: 'girdi', placeholder: t('stil.bannedPlaceholder'), style: { flex: '1' } });
const kaydetBtn = el('button', { type: 'submit', class: 'btn btn-ana' }, t('app.save'));

const ayarFormu = el('form', { class: 'kutu alt-alta' },
  el('h2', {}, t('stil.settingsTitle')),
  el('div', { class: 'alan' }, el('label', {}, t('stil.toneLabel')), secim('ton', ['samimi', 'resmi', 'teknik'], 'tones')),
  el('div', { class: 'alan' }, el('label', {}, t('stil.emojiLabel')), secim('emoji', ['yok', 'az', 'cok'], 'emojis')),
  el('div', { class: 'alan' }, el('label', {}, t('stil.hashtagLabel')),
    el('input', { class: 'girdi', name: 'hashtag_sayisi', type: 'number', min: '0', max: '30' })),
  el('div', { class: 'alan' },
    el('label', {}, t('stil.bannedLabel')),
    el('div', { class: 'satir' }, yasakliGirdi,
      el('button', { type: 'button', class: 'btn', onclick: yasakliEkle }, t('stil.addBannedButton'))),
    yasakliListe),
  ayarMesaji,
  el('div', {}, kaydetBtn),
);

function yasakliCiz() {
  temizleVeEkle(yasakliListe, yasakliIfadeler.map((ifade) =>
    el('span', { class: 'etiket' }, ifade,
      el('button', {
        type: 'button', class: 'etiket-sil', title: t('app.delete'),
        onclick: () => {
          yasakliIfadeler = yasakliIfadeler.filter((x) => x !== ifade);
          yasakliCiz();
        },
      }, '×'))));
}

function yasakliEkle() {
  const ifade = yasakliGirdi.value.trim();
  if (ifade && !yasakliIfadeler.includes(ifade)) yasakliIfadeler.push(ifade);
  yasakliGirdi.value = '';
  yasakliCiz();
}

// Enter'a basınca form gönderilmesin, ifade eklensin
yasakliGirdi.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') {
    e.preventDefault();
    yasakliEkle();
  }
});

ayarFormu.addEventListener('submit', async (e) => {
  e.preventDefault();
  ayarMesaji.replaceChildren();
  formHatalariniTemizle(ayarFormu);
  kaydetBtn.disabled = true;
  kaydetBtn.textContent = t('app.saving');
  try {
    const profil = await api.stilKaydet({
      ton: ayarFormu.ton.value,
      emoji: ayarFormu.emoji.value,
      hashtag_sayisi: Number(ayarFormu.hashtag_sayisi.value),
      yasakli_ifadeler: yasakliIfadeler,
    });
    profiliDoldur(profil);
    ayarMesaji.append(bilgiKutusu(t('stil.savedSuccess'), 'basari'));
  } catch (hata) {
    if (!formHatalariniGoster(ayarFormu, hata.alanHatalari)) ayarMesaji.append(hataKutusu(hata));
  } finally {
    kaydetBtn.disabled = false;
    kaydetBtn.textContent = t('app.save');
  }
});

function profiliDoldur(p) {
  ayarFormu.ton.value = p.ton;
  ayarFormu.emoji.value = p.emoji;
  ayarFormu.hashtag_sayisi.value = p.hashtag_sayisi;
  yasakliIfadeler = [...p.yasakli_ifadeler];
  yasakliCiz();
}

// ---- Örnek gönderiler ----
const ornekMesaji = el('div');
const ornekListesi = el('div', { class: 'alt-alta' });
const sayac = el('span', { class: 'soluk' }, '0 / 3000');
const ornekMetni = el('textarea', { class: 'girdi', name: 'metin', rows: 5, placeholder: t('stil.exampleTextPlaceholder') });
ornekMetni.addEventListener('input', () => (sayac.textContent = `${ornekMetni.value.length} / 3000`));

const ornekFormu = el('form', { class: 'alt-alta' },
  el('div', { class: 'alan' }, el('label', {}, t('stil.examplePlatformLabel')),
    el('select', { class: 'girdi', name: 'platform' }, ['linkedin', 'instagram', 'x'].map((p) => el('option', { value: p }, t(`platforms.${p}`))))),
  el('div', { class: 'alan' }, el('label', {}, t('stil.exampleTextLabel')), ornekMetni, sayac),
  ornekMesaji,
  el('div', {}, el('button', { type: 'submit', class: 'btn btn-ana' }, t('stil.addExampleButton'))),
);

ornekFormu.addEventListener('submit', async (e) => {
  e.preventDefault();
  ornekMesaji.replaceChildren();
  formHatalariniTemizle(ornekFormu);
  try {
    await api.ornekEkle({ platform: ornekFormu.platform.value, metin: ornekMetni.value });
    ornekMetni.value = '';
    sayac.textContent = '0 / 3000';
    ornekleriYukle();
  } catch (hata) {
    if (!formHatalariniGoster(ornekFormu, hata.alanHatalari)) ornekMesaji.append(hataKutusu(hata));
  }
});

async function ornekSil(id) {
  try {
    await api.ornekSil(id);
    ornekleriYukle();
  } catch (hata) {
    ornekMesaji.replaceChildren(hataKutusu(hata));
  }
}

async function ornekleriYukle() {
  try {
    const ornekler = await yukleniyorGoster(ornekListesi, api.ornekler());
    if (!ornekler.length) {
      temizleVeEkle(ornekListesi, bosDurum(t('stil.emptyExamples'), t('stil.addExampleButton'), () => ornekMetni.focus()));
      return;
    }
    temizleVeEkle(ornekListesi, ornekler.map((o) => el('div', { class: 'ornek-oge alt-alta', style: { gap: '8px' } },
      el('div', { class: 'satir arasi-acik' },
        el('div', { class: 'satir' }, platformRozeti(o.platform), el('span', { class: 'soluk' }, tarihSaat(o.olusturma))),
        el('button', { type: 'button', class: 'btn btn-kucuk btn-sil', onclick: () => ornekSil(o.id) }, t('app.delete')),
      ),
      el('div', { style: { whiteSpace: 'pre-wrap' } }, o.metin),
    )));
  } catch (hata) {
    temizleVeEkle(ornekListesi, hataKutusu(hata, ornekleriYukle));
  }
}

async function profiliYukle() {
  try {
    profiliDoldur(await api.stil());
  } catch (hata) {
    temizleVeEkle(ayarMesaji, hataKutusu(hata, profiliYukle));
  }
}

temizleVeEkle(govde,
  el('div', { class: 'yan-yana' },
    el('div', { class: 'sutun-dar' }, ayarFormu),
    el('div', { class: 'kutu alt-alta sutun' },
      el('h2', {}, t('stil.examplesTitle')),
      el('div', { class: 'soluk' }, t('stil.examplesHint')),
      ornekFormu,
      el('div', { class: 'ayirici' }),
      ornekListesi,
    ),
  ),
);
profiliYukle();
ornekleriYukle();

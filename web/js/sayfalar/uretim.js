// Tek içerik üret: konu + platform → POST /uretim → iş bitince içeriğe link

const govde = sayfaKur('uretim.html', 'uretim.title', 'uretim.description');

const mesajAlani = el('div');
const sonucAlani = el('div', { class: 'kutu alt-alta' }, bosDurum(t('uretim.emptyHint')));
const gonderBtn = el('button', { type: 'submit', class: 'btn btn-ana' }, t('uretim.submitButton'));

const form = el('form', { class: 'kutu alt-alta' },
  el('div', { class: 'alan' }, el('label', {}, t('uretim.topicLabel')),
    el('textarea', { class: 'girdi', name: 'konu', rows: 4, placeholder: t('uretim.topicPlaceholder') })),
  el('div', { class: 'alan' }, el('label', {}, t('uretim.platformLabel')),
    el('select', { class: 'girdi', name: 'platform' }, ['linkedin', 'instagram', 'x'].map((p) => el('option', { value: p }, t(`platforms.${p}`))))),
  el('label', { class: 'satir', style: { gap: '6px' } }, el('input', { type: 'checkbox', name: 'gorsel', checked: true }), t('uretim.imageToggle')),
  el('div', {}, gonderBtn),
);

const takip = isTakibi({
  anahtar: 'acc_aktif_is_uretim',
  tur: 'uretim',
  guncellendi: (is, hataMesaji) => {
    gonderBtn.disabled = Boolean(is && (is.durum === 'bekliyor' || is.durum === 'calisiyor'));
    if (hataMesaji) return temizleVeEkle(sonucAlani, hataKutusu(hataMesaji));
    temizleVeEkle(sonucAlani, isKarti(is, t('uretim.jobRunningTitle')));
  },
  bitti: (is) => {
    const icerikId = is.sonuc && is.sonuc.icerik_id;
    sonucAlani.append(
      bilgiKutusu(t('uretim.resultReady'), 'basari'),
      icerikId ? el('div', {}, el('a', { href: `icerikler.html?id=${icerikId}`, class: 'btn btn-ana' }, t('uretim.openContent'))) : null,
    );
  },
});

async function uretimiBaslat() {
  formHatalariniTemizle(form);
  mesajAlani.replaceChildren();
  gonderBtn.disabled = true;
  try {
    const cevap = await api.uretimBaslat({
      konu: form.konu.value,
      platform: form.platform.value,
      gorsel: form.gorsel.checked,
    });
    takip.baslat(cevap.is_id);
  } catch (hata) {
    gonderBtn.disabled = false;
    if (!formHatalariniGoster(form, hata.alanHatalari)) mesajAlani.append(hataKutusu(hata, uretimiBaslat, t('uretim.plannedNotice')));
  }
}

form.addEventListener('submit', (e) => {
  e.preventDefault();
  uretimiBaslat();
});

temizleVeEkle(govde, mesajAlani, el('div', { class: 'yan-yana' }, form, sonucAlani));
gonderBtn.disabled = takip.calisiyorMu();

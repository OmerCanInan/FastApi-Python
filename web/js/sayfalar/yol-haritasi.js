// Yol haritası: 1 gün / 1 hafta plan başlat, geçmiş planlar, seçili planın gün gün takvimi

const govde = sayfaKur('yol-haritasi.html', 'yolHaritasi.title', 'yolHaritasi.description');

let sure = 'hafta';
let seciliId = Number(sorguParametresi('id')) || null;

// ---- Form ----
const ipucu = el('div', { class: 'soluk' }, t('yolHaritasi.durationWeekHint'));
const haftaBtn = el('button', { type: 'button', class: 'btn btn-ana' }, t('yolHaritasi.durationWeek'));
const gunBtn = el('button', { type: 'button', class: 'btn' }, t('yolHaritasi.durationDay'));

function sureSec(yeni) {
  sure = yeni;
  haftaBtn.className = 'btn' + (sure === 'hafta' ? ' btn-ana' : '');
  gunBtn.className = 'btn' + (sure === 'gun' ? ' btn-ana' : '');
  ipucu.textContent = t(sure === 'hafta' ? 'yolHaritasi.durationWeekHint' : 'yolHaritasi.durationDayHint');
}
haftaBtn.addEventListener('click', () => sureSec('hafta'));
gunBtn.addEventListener('click', () => sureSec('gun'));

const platformKutulari = ['linkedin', 'instagram', 'x'].map((p) =>
  el('label', { class: 'satir', style: { gap: '6px' } },
    el('input', { type: 'checkbox', value: p, checked: p !== 'instagram' }), t(`platforms.${p}`)));
const gorselKutusu = el('input', { type: 'checkbox', checked: true });
const baslatBtn = el('button', { type: 'submit', class: 'btn btn-ana' }, t('yolHaritasi.startButton'));
const formMesaji = el('div');
const isAlani = el('div');

const form = el('form', { class: 'kutu alt-alta' },
  el('h2', {}, t('yolHaritasi.formTitle')),
  el('div', { class: 'alan' }, el('label', {}, t('yolHaritasi.durationLabel')), el('div', { class: 'satir' }, haftaBtn, gunBtn), ipucu),
  el('div', { class: 'alan' },
    el('label', {}, t('yolHaritasi.platformsLabel')),
    el('div', { class: 'satir', name: 'platformlar' }, platformKutulari)),
  el('label', { class: 'satir', style: { gap: '6px' } }, gorselKutusu, t('yolHaritasi.imageToggle')),
  formMesaji,
  el('div', {}, baslatBtn),
);

const takip = isTakibi({
  anahtar: 'acc_aktif_is_yol_haritasi',
  tur: 'yol_haritasi',
  guncellendi: (is, hataMesaji) => {
    baslatBtn.disabled = Boolean(is && (is.durum === 'bekliyor' || is.durum === 'calisiyor'));
    if (hataMesaji) return temizleVeEkle(isAlani, hataKutusu(hataMesaji));
    temizleVeEkle(isAlani, isKarti(is, t('yolHaritasi.activeJobTitle')));
  },
  bitti: (is) => {
    baslatBtn.disabled = false;
    seciliId = is.sonuc && is.sonuc.yol_haritasi_id;
    planlariYukle();
  },
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  formHatalariniTemizle(form);
  formMesaji.replaceChildren();
  const platformlar = platformKutulari.map((l) => l.querySelector('input')).filter((i) => i.checked).map((i) => i.value);
  baslatBtn.disabled = true;
  try {
    const cevap = await api.yolHaritasiBaslat({ sure, platformlar, gorsel: gorselKutusu.checked });
    takip.baslat(cevap.is_id);
  } catch (hata) {
    baslatBtn.disabled = false;
    if (!formHatalariniGoster(form, hata.alanHatalari)) formMesaji.append(hataKutusu(hata, null, t('yolHaritasi.plannedNotice')));
  }
});

// ---- Geçmiş planlar ve takvim ----
const gecmisAlani = el('div', { class: 'alt-alta', style: { gap: '6px' } });
const takvimAlani = el('div', { class: 'kutu alt-alta' });

async function planlariYukle() {
  try {
    const planlar = await yukleniyorGoster(gecmisAlani, api.yolHaritalari());
    if (!planlar.length) {
      temizleVeEkle(gecmisAlani, bosDurum(t('yolHaritasi.emptyTitle'), t('yolHaritasi.emptyAction'), () => form.querySelector('button[type=submit]').focus()));
      temizleVeEkle(takvimAlani, el('div', { class: 'soluk' }, t('yolHaritasi.selectPlanHint')));
      return;
    }
    if (!seciliId) seciliId = planlar[0].id;
    temizleVeEkle(gecmisAlani, planlar.map((p) =>
      el('button', {
        type: 'button',
        class: 'plan-oge' + (p.id === seciliId ? ' secili' : ''),
        onclick: () => {
          seciliId = p.id;
          history.replaceState(null, '', `?id=${p.id}`);
          planlariYukle();
        },
      },
        el('div', { class: 'alt-alta', style: { gap: '2px' } },
          el('strong', {}, `#${p.id} · ${p.sure === 'hafta' ? '1 Hafta' : '1 Gün'} (${kisaGun(p.baslangic)})`),
          el('span', { class: 'soluk' }, tarihSaat(p.olusturma))),
        durumRozeti(p.durum),
      )));
    takvimYukle(seciliId);
  } catch (hata) {
    temizleVeEkle(gecmisAlani, hataKutusu(hata, planlariYukle, t('yolHaritasi.plannedNotice')));
    if (planliEksik(hata)) {
      temizleVeEkle(takvimAlani, el('div', { class: 'soluk' }, t('yolHaritasi.selectPlanHint')));
    }
  }
}

async function takvimYukle(id) {
  try {
    const plan = await yukleniyorGoster(takvimAlani, api.yolHaritasi(id));
    // öğeleri güne göre grupla
    const gunler = {};
    for (const oge of plan.ogeler) (gunler[oge.tarih] = gunler[oge.tarih] || []).push(oge);

    temizleVeEkle(takvimAlani,
      el('h2', {}, `${t('yolHaritasi.calendarTitle')} · #${plan.id}`),
      Object.keys(gunler).sort().map((gun) =>
        el('div', { class: 'takvim-gun alt-alta', style: { gap: '4px' } },
          el('div', { class: 'takvim-gun-baslik' }, kisaGun(gun)),
          gunler[gun].map((oge) => el('div', { class: 'liste-oge' },
            el('div', { class: 'satir' }, platformRozeti(oge.platform), el('span', {}, oge.konu)),
            oge.icerik_id ? el('a', { href: `icerikler.html?id=${oge.icerik_id}`, class: 'btn btn-hayalet btn-kucuk' }, t('yolHaritasi.goToContent')) : null,
          )),
        )),
    );
  } catch (hata) {
    temizleVeEkle(takvimAlani, hataKutusu(hata, () => takvimYukle(id)));
  }
}

temizleVeEkle(govde,
  isAlani,
  el('div', { class: 'yan-yana' },
    el('div', { class: 'sutun-dar alt-alta' }, form, el('div', { class: 'kutu alt-alta' }, el('h2', {}, t('yolHaritasi.historyTitle')), gecmisAlani)),
    el('div', { class: 'sutun' }, takvimAlani),
  ),
);
baslatBtn.disabled = takip.calisiyorMu();
planlariYukle();

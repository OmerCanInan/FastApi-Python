// Ana ekran: sohbet kutusuna konuyu yaz → POST /uretim → iş bitince içerik sohbetin içinde çıkar

const KONU_ANAHTARI = 'acc_aktif_is_uretim_konu';

const platformSecimi = el('div', { class: 'secenekler', role: 'radiogroup', 'aria-label': t('uretim.platformLabel') },
  ['linkedin', 'instagram', 'x'].map((p, i) =>
    el('label', {}, el('input', { type: 'radio', name: 'platform', value: p, checked: i === 0 }), el('span', {}, t(`platforms.${p}`)))));
const gorselSecimi = el('label', { class: 'anahtar' },
  el('input', { type: 'checkbox', name: 'gorsel', checked: true }), t('uretim.imageToggle'));
const bekleyenler = el('div', { class: 'yaz-notu' });

const sohbet = sohbetKur('index.html', {
  baslik: t('uretim.title'),
  girdiAdi: 'konu',
  girdiEtiketi: t('uretim.topicLabel'),
  ornek: t('uretim.topicPlaceholder'),
  gonderYazisi: t('uretim.submitButton'),
  araclar: [platformSecimi, gorselSecimi],
  altinda: bekleyenler,
  gonder: (konu) => uret({ konu, platform: sohbet.form.platform.value, gorsel: sohbet.form.gorsel.checked }),
});

let cevap = null; // çalışan işin sohbetteki kutusu

const istekOzeti = (i) => t(`platforms.${i.platform}`) + (i.gorsel ? `, ${t('uretim.withImage')}` : '');

function ilerlemeGoster(is) {
  temizleVeEkle(cevap, el('div', { class: 'ilerleme' },
    el('div', { class: 'satir arasi-acik' }, el('span', {}, is.asama), el('span', { class: 'soluk' }, `%${is.ilerleme}`)),
    el('div', { class: 'ilerleme-cubuk' }, el('div', { class: 'ilerleme-dolgu', style: { width: Math.min(100, Math.max(0, is.ilerleme)) + '%' } })),
  ));
}

const takip = isTakibi({
  anahtar: 'acc_aktif_is_uretim',
  tur: 'uretim',
  guncellendi: (is, hataMesaji) => {
    const aktif = Boolean(is && (is.durum === 'bekliyor' || is.durum === 'calisiyor'));
    sohbet.mesgul(aktif);
    if (hataMesaji) temizleVeEkle(cevap, hataKutusu(hataMesaji));
    else if (is.durum === 'hata') temizleVeEkle(cevap, hataKutusu(is.hata || t('app.unexpectedError')));
    else ilerlemeGoster(is);
  },
  bitti: (is) => sonucuGoster(cevap, is),
});

async function uret(istek) {
  const kutu = sohbet.turEkle(istek.konu, istekOzeti(istek));
  cevap = kutu;
  sohbet.yaz('');
  sohbet.mesgul(true);
  ilerlemeGoster({ asama: t('app.loading'), ilerleme: 0 });
  try {
    const c = await api.uretimBaslat(istek);
    localStorage.setItem(KONU_ANAHTARI, JSON.stringify(istek));
    takip.baslat(c.is_id);
  } catch (hata) {
    sohbet.mesgul(false);
    if (formHatalariniGoster(sohbet.form, hata.alanHatalari)) {
      // konu kabul edilmedi: yazıyı kutuya geri koy, kullanıcı düzeltsin
      sohbet.turSil(kutu);
      sohbet.yaz(istek.konu);
      sohbet.girdi.focus();
      return;
    }
    temizleVeEkle(kutu, hataKutusu(hata, () => {
      if (takip.calisiyorMu()) return;
      sohbet.turSil(kutu);
      uret(istek);
    }, t('uretim.plannedNotice')));
  }
}

async function sonucuGoster(kutu, is) {
  const icerikId = is.sonuc && is.sonuc.icerik_id;
  if (!icerikId) return temizleVeEkle(kutu, hataKutusu(t('app.unexpectedError')));
  try {
    const [icerik, gorseller] = await Promise.all([api.icerik(icerikId), api.gorseller().catch(() => [])]);
    const gorsel = gorseller.find((g) => g.id === icerik.gorsel_id) || null;
    const mesaj = el('div');
    const onayBtn = el('button', { type: 'button', class: 'btn btn-ana' }, t('icerikler.approveButton'));
    onayBtn.addEventListener('click', async () => {
      onayBtn.disabled = true;
      mesaj.replaceChildren();
      try {
        await api.icerikGuncelle(icerikId, { durum: 'onaylandi' });
        onayBtn.replaceWith(durumRozeti('onaylandi'));
        bekleyenleriYaz();
      } catch (hata) {
        onayBtn.disabled = false;
        mesaj.append(hataKutusu(hata));
      }
    });
    temizleVeEkle(kutu,
      uyariListesi(is),
      onizlemeKarti(icerik, gorsel),
      el('div', { class: 'satir' },
        icerik.durum === 'taslak' ? onayBtn : durumRozeti(icerik.durum),
        el('a', { href: `icerikler.html?id=${icerikId}`, class: 'btn' }, t('uretim.openContent')),
      ),
      mesaj,
    );
    sohbet.basaKaydir(kutu);
    bekleyenleriYaz();
  } catch (hata) {
    temizleVeEkle(kutu, hataKutusu(hata, () => sonucuGoster(kutu, is)));
  }
}

// Kutunun altındaki küçük hatırlatma. Alınamazsa sessizce boş kalıyor, ana işi engellemesin.
async function bekleyenleriYaz() {
  try {
    const { length } = await api.icerikler({ durum: 'taslak', limit: 100 });
    temizleVeEkle(bekleyenler, length
      ? el('a', { href: 'icerikler.html?durum=taslak' }, `${length === 100 ? '100+' : length} ${t('uretim.pendingDrafts')}`)
      : null);
  } catch {
    bekleyenler.replaceChildren();
  }
}

// Sayfa iş bitmeden yenilendiyse konuşmayı kaldığı yerden göster
if (takip.calisiyorMu()) {
  let istek = null;
  try {
    istek = JSON.parse(localStorage.getItem(KONU_ANAHTARI));
  } catch {
    // kayıt bozuksa sadece ilerleme gösterilir
  }
  cevap = sohbet.turEkle(istek ? istek.konu : t('jobTypes.uretim'), istek ? istekOzeti(istek) : null);
  sohbet.mesgul(true);
  ilerlemeGoster({ asama: t('app.loading'), ilerleme: 0 });
}
bekleyenleriYaz();

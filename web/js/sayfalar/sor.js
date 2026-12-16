// Bilgi tabanına sor: soru-cevap, cevabın altında kaynak dosyalar

const ornekSorular = el('div', { class: 'yaz-notu ornekler' }, ['sor.sampleQuestion1', 'sor.sampleQuestion2'].map((k) =>
  el('button', { type: 'button', class: 'btn btn-hayalet btn-kucuk', onclick: () => sor(t(k)) }, t(k))));

const sohbet = sohbetKur('sor.html', {
  baslik: t('sor.emptyTitle'),
  girdiAdi: 'soru',
  girdiEtiketi: t('sor.title'),
  ornek: t('sor.inputPlaceholder'),
  gonderYazisi: t('sor.sendButton'),
  araclar: [el('span', { class: 'soluk' }, t('sor.description'))],
  altinda: ornekSorular,
  gonder: sor,
});

async function sor(soru) {
  formHatalariniTemizle(sohbet.form);
  const kutu = sohbet.turEkle(soru);
  sohbet.yaz('');
  sohbet.mesgul(true);
  ornekSorular.hidden = true;
  temizleVeEkle(kutu, el('div', { class: 'satir soluk' }, el('span', { class: 'donen' }), t('app.loading')));

  try {
    const c = await api.sor(soru);
    temizleVeEkle(kutu,
      el('div', { class: 'cevap-metni' }, c.cevap),
      c.kaynaklar && c.kaynaklar.length
        ? el('div', { class: 'satir' },
            el('span', { class: 'soluk' }, t('sor.sourcesTitle')),
            c.kaynaklar.map((k) => el('span', { class: 'etiket' }, k)))
        : null,
    );
    sohbet.basaKaydir(kutu);
  } catch (hata) {
    if (formHatalariniGoster(sohbet.form, hata.alanHatalari)) {
      sohbet.turSil(kutu);
      sohbet.yaz(soru);
      sohbet.girdi.focus();
    } else {
      // 503: model meşgul, aynı soruyu tekrar sormak için buton
      temizleVeEkle(kutu, hataKutusu(hata.status === 503 ? t('sor.busyFallback') : hata, () => {
        sohbet.turSil(kutu);
        sor(soru);
      }));
    }
  } finally {
    sohbet.mesgul(false);
  }
}

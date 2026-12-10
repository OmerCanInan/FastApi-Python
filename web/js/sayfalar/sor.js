// Bilgi tabanına sor: sohbet gibi soru-cevap, cevabın altında kaynak dosyalar

const govde = sayfaKur('sor.html', 'sor.title', 'sor.description');

const sohbet = el('div', { class: 'alt-alta' });
const soruGirdisi = el('input', { class: 'girdi', name: 'soru', placeholder: t('sor.inputPlaceholder'), style: { flex: '1' } });
const sorBtn = el('button', { type: 'submit', class: 'btn btn-ana' }, t('sor.sendButton'));
const form = el('form', { class: 'kutu alt-alta' },
  el('div', { class: 'alan' }, el('div', { class: 'satir' }, soruGirdisi, sorBtn)),
);

function bosSohbet() {
  temizleVeEkle(sohbet, el('div', { class: 'bos-durum' },
    el('strong', {}, t('sor.emptyTitle')),
    el('div', { class: 'soluk' }, t('sor.emptySubtitle')),
    el('div', { class: 'satir' }, ['sor.sampleQuestion1', 'sor.sampleQuestion2'].map((k) =>
      el('button', { type: 'button', class: 'btn btn-kucuk', onclick: () => sor(t(k)) }, t(k)))),
  ));
}

async function sor(soru) {
  soru = soru.trim();
  if (!soru) return;
  if (sohbet.querySelector('.bos-durum')) sohbet.replaceChildren();
  formHatalariniTemizle(form);
  soruGirdisi.value = '';
  sorBtn.disabled = true;

  const bekliyor = el('div', { class: 'satir soluk' }, el('span', { class: 'donen' }), t('app.loading'));
  sohbet.append(
    el('div', { class: 'kutu', style: { alignSelf: 'flex-end', background: '#eff6ff' } }, soru),
    bekliyor,
  );

  try {
    const c = await api.sor(soru);
    bekliyor.replaceWith(el('div', { class: 'kutu alt-alta' },
      el('div', { style: { whiteSpace: 'pre-wrap' } }, c.cevap),
      c.kaynaklar && c.kaynaklar.length
        ? el('div', { class: 'alt-alta', style: { gap: '4px' } },
            el('span', { class: 'soluk' }, t('sor.sourcesTitle')),
            el('div', { class: 'satir' }, c.kaynaklar.map((k) => el('span', { class: 'etiket' }, k))))
        : null,
    ));
  } catch (hata) {
    if (formHatalariniGoster(form, hata.alanHatalari)) {
      bekliyor.remove();
    } else {
      // 503: model meşgul, aynı soruyu tekrar sormak için buton
      const mesaj = hata.status === 503 ? t('sor.busyFallback') : hata;
      const kutu = hataKutusu(mesaj, () => {
        kutu.remove();
        sohbet.lastElementChild && sohbet.lastElementChild.remove();
        sor(soru);
      });
      bekliyor.replaceWith(kutu);
    }
  } finally {
    sorBtn.disabled = false;
  }
}

form.addEventListener('submit', (e) => {
  e.preventDefault();
  sor(soruGirdisi.value);
});

temizleVeEkle(govde, sohbet, form);
bosSohbet();

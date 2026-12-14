// Görseller: galeri, prompt/tohum/model bilgisi, aynı ya da yeni tohumla yeniden üretim

const govde = sayfaKur('gorseller.html', 'gorseller.title', 'gorseller.description');

const isAlani = el('div');
const mesajAlani = el('div');
const galeri = el('div', { class: 'galeri' });

const takip = isTakibi({
  anahtar: 'acc_aktif_is_galeri',
  tur: 'gorsel',
  guncellendi: (is, hataMesaji) => {
    if (hataMesaji) return temizleVeEkle(isAlani, hataKutusu(hataMesaji));
    temizleVeEkle(isAlani, isKarti(is, t('gorseller.jobRunningTitle')));
  },
  bitti: () => yukle(),
});

async function yenidenUret(icerikId, tohum) {
  mesajAlani.replaceChildren();
  if (takip.calisiyorMu()) return;
  try {
    const c = await api.gorselUret(icerikId, tohum);
    takip.baslat(c.is_id);
  } catch (hata) {
    mesajAlani.append(hataKutusu(hata, null, t('gorseller.plannedGenerateNotice')));
  }
}

const bilgi = (anahtar, deger) => el('span', { class: 'soluk' }, `${t(anahtar)}: ${deger}`);

async function yukle() {
  try {
    const gorseller = await yukleniyorGoster(galeri, api.gorseller(), 3);
    if (!gorseller.length) {
      temizleVeEkle(galeri, bosDurum(t('gorseller.emptyTitle'), t('gorseller.emptyAction'), () => (location.href = 'uretim.html')));
      return;
    }
    temizleVeEkle(galeri, gorseller.map((g) => el('div', { class: 'kutu alt-alta', style: { gap: '12px' } },
      el('img', { class: 'onizleme-resim', src: g.link, alt: g.prompt, loading: 'lazy' }),
      el('div', { style: { fontSize: '13.5px' } }, g.prompt),
      el('div', { class: 'satir arasi-acik' },
        el('span', { class: 'soluk' }, tarihSaat(g.olusturma)),
        g.icerik_id != null
          ? el('a', { href: `icerikler.html?id=${g.icerik_id}`, class: 'btn btn-hayalet btn-kucuk' }, `${t('gorseller.contentIdLabel')} #${g.icerik_id}`)
          : null,
      ),
      el('div', { class: 'satir', style: { gap: '8px 14px' } },
        bilgi('gorseller.seedLabel', g.tohum),
        bilgi('gorseller.modelLabel', g.model),
        bilgi('gorseller.sizeLabel', boyut(g.boyut)),
      ),
      g.icerik_id != null
        ? el('div', { class: 'satir' },
            el('button', { type: 'button', class: 'btn btn-kucuk', onclick: () => yenidenUret(g.icerik_id, g.tohum) }, t('gorseller.regenSameSeed')),
            el('button', { type: 'button', class: 'btn btn-kucuk', onclick: () => yenidenUret(g.icerik_id, null) }, t('gorseller.regenNewSeed')),
          )
        : null,
    )));
  } catch (hata) {
    temizleVeEkle(galeri, hataKutusu(hata, yukle));
  }
}

temizleVeEkle(govde, isAlani, mesajAlani, galeri);
yukle();

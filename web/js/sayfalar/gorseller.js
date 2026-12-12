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
    mesajAlani.append(hataKutusu(hata));
  }
}

const bilgi = (anahtar, deger) => el('div', {}, el('span', { class: 'soluk' }, t(anahtar) + ': '), el('strong', {}, deger));

async function yukle() {
  try {
    const gorseller = await yukleniyorGoster(galeri, api.gorseller(), 3);
    if (!gorseller.length) {
      temizleVeEkle(galeri, bosDurum(t('gorseller.emptyTitle'), t('gorseller.emptyAction'), () => (location.href = 'uretim.html')));
      return;
    }
    temizleVeEkle(galeri, gorseller.map((g) => el('div', { class: 'kutu alt-alta' },
      el('img', { class: 'onizleme-resim', src: g.link, alt: g.prompt, loading: 'lazy' }),
      el('div', { class: 'soluk' }, tarihSaat(g.olusturma)),
      el('div', {}, el('span', { class: 'soluk' }, t('gorseller.promptLabel') + ': '), g.prompt),
      el('div', { class: 'satir' },
        bilgi('gorseller.seedLabel', g.tohum),
        bilgi('gorseller.modelLabel', g.model),
        bilgi('gorseller.sizeLabel', boyut(g.boyut)),
      ),
      el('div', { class: 'satir' },
        el('a', { href: `icerikler.html?id=${g.icerik_id}`, class: 'btn btn-kucuk' }, `${t('gorseller.contentIdLabel')} #${g.icerik_id}`),
        el('button', { type: 'button', class: 'btn btn-kucuk', onclick: () => yenidenUret(g.icerik_id, g.tohum) }, t('gorseller.regenSameSeed')),
        el('button', { type: 'button', class: 'btn btn-kucuk', onclick: () => yenidenUret(g.icerik_id, null) }, t('gorseller.regenNewSeed')),
      ),
    )));
  } catch (hata) {
    temizleVeEkle(galeri, hataKutusu(hata, yukle));
  }
}

temizleVeEkle(govde, isAlani, mesajAlani, galeri);
yukle();

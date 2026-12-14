// Dosyalar: sürükle-bırak yükleme, liste, süreli indirme linki, silme

const govde = sayfaKur('dosyalar.html', 'dosyalar.title', 'dosyalar.description');

const mesajAlani = el('div', { class: 'alt-alta' });
const isAlani = el('div');
const listeAlani = el('div');
const dosyaSecici = el('input', { type: 'file', multiple: true, class: 'gizli' });

const takip = isTakibi({
  anahtar: 'acc_aktif_is_dosya',
  tur: 'dosya_isleme',
  guncellendi: (is, hataMesaji) => {
    if (hataMesaji) return temizleVeEkle(isAlani, hataKutusu(hataMesaji));
    temizleVeEkle(isAlani, isKarti(is));
  },
});

const birakAlani = el('div', { class: 'birak-alani', tabindex: '0' },
  el('strong', {}, t('dosyalar.dropzoneTitle')),
  el('div', { class: 'soluk' }, t('dosyalar.dropzoneSubtitle')),
);
birakAlani.addEventListener('click', () => dosyaSecici.click());
birakAlani.addEventListener('keydown', (e) => (e.key === 'Enter' || e.key === ' ') && dosyaSecici.click());
birakAlani.addEventListener('dragover', (e) => {
  e.preventDefault();
  birakAlani.classList.add('aktif');
});
birakAlani.addEventListener('dragleave', () => birakAlani.classList.remove('aktif'));
birakAlani.addEventListener('drop', (e) => {
  e.preventDefault();
  birakAlani.classList.remove('aktif');
  yukleHepsi(e.dataTransfer.files);
});
dosyaSecici.addEventListener('change', () => {
  yukleHepsi(dosyaSecici.files);
  dosyaSecici.value = '';
});

async function yukleHepsi(dosyalar) {
  mesajAlani.replaceChildren();
  for (const dosya of dosyalar) {
    const bekliyor = bilgiKutusu(`${dosya.name}: ${t('dosyalar.uploading')}`);
    mesajAlani.append(bekliyor);
    try {
      const yuklenen = await api.dosyaYukle(dosya);
      bekliyor.replaceWith(bilgiKutusu(`${dosya.name}: ${t('dosyalar.uploadSuccess')}`, 'basari'));
      if (yuklenen && yuklenen.is_id) takip.baslat(yuklenen.is_id);
    } catch (hata) {
      // 409 hata değil, bilgi olarak gösteriliyor
      bekliyor.replaceWith(hata.status === 409
        ? bilgiKutusu(`${dosya.name}: ${t('dosyalar.duplicateInfo')}`)
        : hataKutusu(`${dosya.name}: ${hata.message}`));
    }
  }
  listeyiYukle();
}

function linkModali(dosya) {
  const sonuc = el('div', { class: 'alt-alta' });
  const sureGirdisi = el('input', { class: 'girdi', name: 'sure', type: 'number', min: '60', max: '3600', value: '300' });
  const form = el('form', { class: 'alt-alta' },
    el('div', { class: 'soluk' }, dosya.ad),
    el('div', { class: 'alan' }, el('label', {}, t('dosyalar.linkDurationLabel')), sureGirdisi),
    el('div', {}, el('button', { type: 'submit', class: 'btn btn-ana' }, t('dosyalar.createLinkButton'))),
    sonuc,
  );
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const sure = Math.min(3600, Math.max(60, Number(sureGirdisi.value) || 300));
    try {
      const c = await api.dosyaLinki(dosya.id, sure);
      temizleVeEkle(sonuc,
        el('input', { class: 'girdi', readonly: true, value: c.link }),
        el('div', { class: 'satir' },
          el('span', { class: 'soluk' }, `${t('dosyalar.validFor')}: ${c.gecerlilik_sn} ${t('dosyalar.seconds')}`),
          kopyalaButonu(c.link),
          el('a', { href: c.link, target: '_blank', rel: 'noopener', class: 'btn btn-kucuk' }, t('dosyalar.openLink')),
        ));
    } catch (hata) {
      temizleVeEkle(sonuc, hataKutusu(hata));
    }
  });
  modalAc(t('dosyalar.linkModalTitle'), form);
}

async function sil(dosya) {
  if (!confirm(t('dosyalar.deleteConfirm'))) return;
  try {
    await api.dosyaSil(dosya.id);
    listeyiYukle();
  } catch (hata) {
    mesajAlani.replaceChildren(hataKutusu(hata));
  }
}

async function listeyiYukle() {
  try {
    const dosyalar = await yukleniyorGoster(listeAlani, api.dosyalar(), 4);
    if (!dosyalar.length) {
      temizleVeEkle(listeAlani, bosDurum(t('dosyalar.emptyTitle'), t('dosyalar.emptyAction'), () => dosyaSecici.click()));
      return;
    }
    temizleVeEkle(listeAlani, el('div', { class: 'kutu tablo-sar' },
      el('table', {},
        el('thead', {}, el('tr', {},
          ['tableName', 'tableType', 'tableSize', 'tableUploadedAt', 'tableActions'].map((k) => el('th', {}, t(`dosyalar.${k}`))))),
        el('tbody', {}, dosyalar.map((d) => el('tr', {},
          el('td', {}, el('strong', {}, d.ad)),
          el('td', { class: 'soluk' }, d.tur || '—'),
          el('td', {}, boyut(d.boyut)),
          el('td', { class: 'soluk' }, tarihSaat(d.yuklenme)),
          el('td', {}, el('div', { class: 'satir' },
            el('button', { type: 'button', class: 'btn btn-hayalet btn-kucuk', onclick: () => linkModali(d) }, t('dosyalar.getLinkButton')),
            el('button', { type: 'button', class: 'btn btn-kucuk btn-sil', onclick: () => sil(d) }, t('app.delete')),
          )),
        ))),
      )));
  } catch (hata) {
    temizleVeEkle(listeAlani, hataKutusu(hata, listeyiYukle));
  }
}

temizleVeEkle(govde, birakAlani, dosyaSecici, mesajAlani, isAlani, listeAlani);
listeyiYukle();

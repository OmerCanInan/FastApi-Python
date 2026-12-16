// İçerikler: liste + filtre + elle ekleme. Adreste ?id= varsa tek içeriğin detayı açılıyor.

const detayId = Number(sorguParametresi('id')) || null;

if (detayId) detaySayfasi(detayId);
else listeSayfasi();

// ================= LİSTE =================
function listeSayfasi() {
  const govde = sayfaKur('icerikler.html', 'icerikler.title', 'icerikler.description',
    el('button', { type: 'button', class: 'btn btn-ana', onclick: elleEkleModali }, t('icerikler.newManualButton')),
  );

  const secenek = (deger, yazi, secili) => el('option', { value: deger, selected: deger === secili }, yazi);
  const platformSec = el('select', { class: 'girdi' },
    secenek('', t('platforms.all')), ['linkedin', 'instagram', 'x'].map((p) => secenek(p, t(`platforms.${p}`), sorguParametresi('platform'))));
  const durumSec = el('select', { class: 'girdi' },
    secenek('', t('statuses.all')), ['taslak', 'onaylandi', 'yayinlandi'].map((d) => secenek(d, t(`statuses.${d}`), sorguParametresi('durum'))));

  const listeAlani = el('div', { class: 'alt-alta' });

  // filtreyi adrese de yazıyoruz, panelden gelen ?durum=taslak linki çalışsın
  function filtreDegisti() {
    const q = new URLSearchParams();
    if (platformSec.value) q.set('platform', platformSec.value);
    if (durumSec.value) q.set('durum', durumSec.value);
    history.replaceState(null, '', q.toString() ? '?' + q : location.pathname);
    yukle();
  }
  platformSec.addEventListener('change', filtreDegisti);
  durumSec.addEventListener('change', filtreDegisti);

  async function yukle() {
    try {
      const liste = await yukleniyorGoster(listeAlani,
        api.icerikler({ platform: platformSec.value, durum: durumSec.value, limit: 100 }), 4);
      if (!liste.length) {
        const filtreli = platformSec.value || durumSec.value;
        temizleVeEkle(listeAlani, filtreli
          ? bosDurum(t('icerikler.emptyFiltered'))
          : bosDurum(t('icerikler.emptyTitle'), t('icerikler.emptyAction'), () => (location.href = 'dosyalar.html')));
        return;
      }
      temizleVeEkle(listeAlani, el('div', { class: 'kutu tablo-sar' },
        el('table', {},
          el('thead', {}, el('tr', {}, ['Başlık', 'Platform', 'Durum', 'Oluşturma', ''].map((b) => el('th', {}, b)))),
          el('tbody', {}, liste.map((i) => el('tr', {},
            el('td', {}, el('a', { href: `icerikler.html?id=${i.id}`, class: 'satir-linki' }, i.baslik)),
            el('td', {}, platformRozeti(i.platform)),
            el('td', {}, durumRozeti(i.durum)),
            el('td', { class: 'soluk' }, tarihSaat(i.olusturma)),
            el('td', {}, el('a', { href: `icerikler.html?id=${i.id}`, class: 'btn btn-hayalet btn-kucuk' }, t('app.edit'))),
          ))),
        )));
    } catch (hata) {
      temizleVeEkle(listeAlani, hataKutusu(hata, yukle));
    }
  }

  function elleEkleModali() {
    const mesaj = el('div');
    const kaydetBtn = el('button', { type: 'submit', class: 'btn btn-ana' }, t('app.create'));
    const form = el('form', { class: 'alt-alta' },
      el('div', { class: 'alan' }, el('label', {}, t('icerikler.fieldTitle')),
        el('input', { class: 'girdi', name: 'baslik', placeholder: t('icerikler.fieldTitlePlaceholder') })),
      el('div', { class: 'alan' }, el('label', {}, t('icerikler.fieldPlatform')),
        el('select', { class: 'girdi', name: 'platform' }, ['linkedin', 'instagram', 'x'].map((p) => el('option', { value: p }, t(`platforms.${p}`))))),
      el('div', { class: 'alan' }, el('label', {}, t('icerikler.fieldCount')),
        el('input', { class: 'girdi', name: 'adet', type: 'number', min: '1', max: '10', value: '1' })),
      mesaj,
      el('div', { class: 'satir' }, kaydetBtn),
    );
    const kapat = modalAc(t('icerikler.manualModalTitle'), form);

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      mesaj.replaceChildren();
      kaydetBtn.disabled = true;
      try {
        const yeni = await api.icerikEkle({
          baslik: form.baslik.value,
          platform: form.platform.value,
          adet: Number(form.adet.value),
        });
        kapat();
        location.href = `icerikler.html?id=${yeni.id}`;
      } catch (hata) {
        if (!formHatalariniGoster(form, hata.alanHatalari)) mesaj.append(hataKutusu(hata));
      } finally {
        kaydetBtn.disabled = false;
      }
    });
  }

  temizleVeEkle(govde,
    el('div', { class: 'kutu arac-cubugu' },
      el('div', { class: 'alan' }, el('label', {}, t('icerikler.filterPlatform')), platformSec),
      el('div', { class: 'alan' }, el('label', {}, t('icerikler.filterStatus')), durumSec),
    ),
    listeAlani,
  );
  yukle();
}

// ================= DETAY =================
function detaySayfasi(id) {
  const govde = sayfaKur('icerikler.html', 'icerikler.detailTitle', 'icerikler.description',
    el('a', { href: 'icerikler.html', class: 'btn' }, t('icerikler.backToList')),
  );

  let icerik = null;
  let gorsel = null;
  const mesajAlani = el('div');
  const isAlani = el('div');
  const onizlemeAlani = el('div');
  const metinKutusu = el('textarea', { class: 'girdi', name: 'metin', rows: 12, placeholder: t('icerikler.editTextPlaceholder') });
  const butonlar = el('div', { class: 'satir arasi-acik' });

  // yazarken önizleme ve karakter sayacı anında güncellensin
  metinKutusu.addEventListener('input', () => {
    temizleVeEkle(onizlemeAlani, onizlemeKarti({ ...icerik, metin: metinKutusu.value }, gorsel));
  });

  const takip = isTakibi({
    anahtar: 'acc_aktif_is_icerik_gorsel',
    tur: 'gorsel',
    guncellendi: (is, hataMesaji) => {
      if (hataMesaji) return temizleVeEkle(isAlani, hataKutusu(hataMesaji));
      temizleVeEkle(isAlani, isKarti(is, t('gorseller.jobRunningTitle')));
    },
    bitti: () => yukle(),
  });

  async function guncelle(govdeVeri) {
    mesajAlani.replaceChildren();
    try {
      icerik = await api.icerikGuncelle(id, govdeVeri);
      ciz();
      mesajAlani.append(bilgiKutusu(t('app.save') + ' ✓', 'basari'));
    } catch (hata) {
      mesajAlani.append(hataKutusu(hata));
    }
  }

  async function sil() {
    if (!confirm(t('icerikler.deleteConfirm'))) return;
    try {
      await api.icerikSil(id);
      location.href = 'icerikler.html';
    } catch (hata) {
      mesajAlani.replaceChildren(hataKutusu(hata));
    }
  }

  async function gorselYenile() {
    try {
      const cevap = await api.gorselUret(id, null);
      takip.baslat(cevap.is_id);
    } catch (hata) {
      mesajAlani.replaceChildren(hataKutusu(hata, null, t('gorseller.plannedGenerateNotice')));
    }
  }

  function buton(yazi, sinif, tikla) {
    return el('button', { type: 'button', class: 'btn ' + sinif, onclick: tikla }, yazi);
  }

  // durum geçişleri: taslak → onaylandi → yayinlandi
  function ciz() {
    metinKutusu.value = icerik.metin || '';
    temizleVeEkle(onizlemeAlani, onizlemeKarti(icerik, gorsel));
    temizleVeEkle(butonlar,
      el('div', { class: 'satir' },
        buton(t('icerikler.saveTextButton'), 'btn-ana', () => guncelle({ metin: metinKutusu.value })),
        icerik.durum === 'taslak' ? buton(t('icerikler.approveButton'), 'btn-onay', () => guncelle({ metin: metinKutusu.value, durum: 'onaylandi' })) : null,
        icerik.durum === 'onaylandi' ? buton(t('icerikler.publishButton'), 'btn-onay', () => guncelle({ durum: 'yayinlandi' })) : null,
      ),
      el('div', { class: 'satir' },
        icerik.durum !== 'taslak' ? buton(t('icerikler.backToDraftButton'), 'btn-hayalet', () => guncelle({ durum: 'taslak' })) : null,
        buton(t('icerikler.regenerateImage'), '', gorselYenile),
        buton(t('app.delete'), 'btn-sil', sil),
      ),
    );
    baslikSatiri.replaceChildren(el('strong', {}, icerik.baslik), platformRozeti(icerik.platform), durumRozeti(icerik.durum));
  }

  const baslikSatiri = el('div', { class: 'satir' });

  async function yukle() {
    try {
      const [i, gorseller] = await yukleniyorGoster(govde, Promise.all([api.icerik(id), api.gorseller()]), 4);
      icerik = i;
      gorsel = gorseller.find((g) => g.id === icerik.gorsel_id) || null;
      temizleVeEkle(govde,
        mesajAlani,
        isAlani,
        el('div', { class: 'yan-yana' },
          el('div', { class: 'kutu alt-alta' },
            baslikSatiri,
            el('div', { class: 'alan' }, el('label', {}, t('icerikler.editTextLabel')), metinKutusu),
            butonlar,
          ),
          el('div', { class: 'kutu alt-alta' }, el('h2', {}, t('icerikler.previewTitle')), onizlemeAlani),
        ),
      );
      ciz();
    } catch (hata) {
      temizleVeEkle(govde, hataKutusu(hata, yukle), el('a', { href: 'icerikler.html', class: 'btn' }, t('icerikler.backToList')));
    }
  }

  yukle();
}

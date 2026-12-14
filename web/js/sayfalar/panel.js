// Panel: özet sayılar, onay bekleyenler, son içerikler, son yol haritası, arka plan işleri

const govde = sayfaKur('index.html', 'panel.title', 'panel.description',
  el('a', { href: 'yol-haritasi.html', class: 'btn btn-ana' }, t('yolHaritasi.startButton')),
  el('a', { href: 'uretim.html', class: 'btn' }, t('nav.uretim')),
);

function istatistik(baslik, sayi) {
  return el('div', { class: 'kutu' }, el('div', { class: 'soluk' }, baslik), el('div', { class: 'istatistik-sayi' }, sayi));
}

function bolum(baslik, link, ...icerik) {
  return el('div', { class: 'kutu alt-alta' },
    el('div', { class: 'satir arasi-acik' },
      el('h2', { style: { margin: 0 } }, baslik),
      link ? el('a', { href: link, class: 'btn btn-hayalet btn-kucuk' }, t('panel.viewAll')) : null,
    ),
    icerik,
  );
}

function icerikSatiri(icerik) {
  return el('div', { class: 'liste-oge' },
    el('div', { class: 'alt-alta', style: { gap: '4px' } },
      el('strong', {}, icerik.baslik),
      el('div', { class: 'satir' }, platformRozeti(icerik.platform), durumRozeti(icerik.durum), el('span', { class: 'soluk' }, tarihSaat(icerik.olusturma))),
    ),
    el('a', { href: `icerikler.html?id=${icerik.id}`, class: 'btn btn-hayalet btn-kucuk' }, t('app.edit')),
  );
}

async function yukle() {
  try {
    const planlarIstegi = api.yolHaritalari().catch((hata) => (planliEksik(hata) ? null : Promise.reject(hata)));
    const [icerikler, planlar, isler] = await yukleniyorGoster(govde,
      Promise.all([api.icerikler({ limit: 50 }), planlarIstegi, api.isler()]), 4);

    const sayi = (d) => icerikler.filter((i) => i.durum === d).length;
    const bekleyenler = icerikler.filter((i) => i.durum === 'taslak');
    const aktifIsler = isler.filter((i) => i.durum === 'bekliyor' || i.durum === 'calisiyor');
    const sonPlan = planlar && planlar[0];

    const planKutusu = planlar === null
      ? bilgiKutusu(t('panel.plannedRoadmap'))
      : sonPlan
        ? el('div', { class: 'alt-alta', style: { gap: '6px' } },
            el('div', { class: 'satir arasi-acik' },
              el('strong', {}, `#${sonPlan.id} · ${sonPlan.sure === 'hafta' ? '1 Hafta' : '1 Gün'}`),
              durumRozeti(sonPlan.durum),
            ),
            el('div', { class: 'soluk' }, `Başlangıç: ${kisaGun(sonPlan.baslangic)} · Oluşturma: ${tarihSaat(sonPlan.olusturma)}`),
            el('div', {}, el('a', { href: `yol-haritasi.html?id=${sonPlan.id}`, class: 'btn btn-kucuk' }, t('yolHaritasi.calendarTitle'))),
          )
        : bosDurum(t('panel.emptyRoadmap'), t('panel.emptyRoadmapAction'), () => (location.href = 'yol-haritasi.html'));

    temizleVeEkle(govde,
      el('div', { class: 'istatistikler' },
        istatistik(t('panel.statsPending'), sayi('taslak')),
        istatistik(t('panel.statsApproved'), sayi('onaylandi')),
        istatistik(t('panel.statsPublished'), sayi('yayinlandi')),
        istatistik(t('panel.statsActiveJobs'), aktifIsler.length),
      ),
      el('div', { class: 'yan-yana' },
        bolum(t('panel.pendingApprovals'), 'icerikler.html?durum=taslak',
          bekleyenler.length ? bekleyenler.slice(0, 5).map(icerikSatiri) : bosDurum(t('panel.emptyPending'))),
        bolum(t('panel.recentContents'), 'icerikler.html',
          icerikler.length ? icerikler.slice(0, 5).map(icerikSatiri)
            : bosDurum(t('panel.emptyContents'), t('panel.emptyContentsAction'), () => (location.href = 'dosyalar.html'))),
      ),
      el('div', { class: 'yan-yana' },
        bolum(t('panel.latestRoadmap'), 'yol-haritasi.html', planKutusu),
        bolum(t('panel.runningJobs'), null,
          isler.length ? isler.slice(0, 5).map((is) => isKarti(is)) : bosDurum(t('panel.emptyJobs'))),
      ),
    );
  } catch (hata) {
    temizleVeEkle(govde, hataKutusu(hata, yukle));
  }
}

yukle();

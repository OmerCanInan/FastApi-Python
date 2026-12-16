// Genel bakış: özet sayılar, onay bekleyenler, son yol haritası, arka plan işleri

const govde = sayfaKur('panel.html', 'panel.title', 'panel.description');

function istatistik(baslik, sayi, link) {
  return el(link ? 'a' : 'div', { class: 'istatistik', href: link }, el('strong', {}, sayi), baslik);
}

function bolum(baslik, link, ...icerik) {
  return el('div', { class: 'kutu alt-alta' },
    el('div', { class: 'satir arasi-acik' },
      el('h2', {}, baslik),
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
        istatistik(t('panel.statsPending'), sayi('taslak'), 'icerikler.html?durum=taslak'),
        istatistik(t('panel.statsApproved'), sayi('onaylandi'), 'icerikler.html?durum=onaylandi'),
        istatistik(t('panel.statsPublished'), sayi('yayinlandi'), 'icerikler.html?durum=yayinlandi'),
        istatistik(t('panel.statsActiveJobs'), aktifIsler.length),
      ),
      bolum(t('panel.pendingApprovals'), bekleyenler.length ? 'icerikler.html?durum=taslak' : null,
        bekleyenler.length ? bekleyenler.slice(0, 5).map(icerikSatiri)
          : icerikler.length ? bosDurum(t('panel.emptyPending'))
            : bosDurum(t('panel.emptyContents'), t('panel.emptyContentsAction'), () => (location.href = 'dosyalar.html'))),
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

def test_web_arayuzu_backendden_acilir(istemci):
    cevap = istemci.get("/web")  # /web/ adresine yönlenir
    assert cevap.status_code == 200
    assert 'id="uygulama"' in cevap.text
    assert cevap.headers["cache-control"] == "no-cache"
    assert istemci.get("/web/js/api.js").status_code == 200


def test_ayarlar_ayni_adresi_kullanir(istemci):
    assert "location.origin" in istemci.get("/web/js/ayarlar.js").text


def test_proje_dosyalari_disari_acilmaz(istemci):
    for yol in ("/web/../.env.example", "/web/%2e%2e/.env.example", "/web/..%5c.env.example"):
        assert istemci.get(yol).status_code == 404

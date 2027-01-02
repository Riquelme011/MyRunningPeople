import pytest
import sys, re, json
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
import osvezi, sajt

HTML = """<a href="/aboutus">About</a><div class=x><div class=k><img><div><a href="#">BBKT 2027</a><p>10.01.2027. 12:00</p><p><i>\uf3c5</i> Smederevska Palanka</p><a href="/bbkt2027/reg">Sign up</a><a href="/bbkt2027">Participants</a></div></div>
<div class=k><div><a href="#">Dragutin Tomašević 2027</a><p>15.05.2027. 18:00</p><p><i>\uf3c5</i>Petrovac</p><a href="/petrovac2027">Participants</a></div></div></div><footer>Last updated: 26.12.2026</footer>"""

def test_runtrace():
    a, b = osvezi.runtrace(HTML)
    assert (a["naziv"], a["datum"], a["vreme"], a["grad"], a["link"]) == ("BBKT 2027", "2027-01-10", "12:00", "Smederevska Palanka", "https://runtrace.net/bbkt2027/reg")
    assert b["grad"] == "Petrovac na Mlavi" and b["link"].endswith("/petrovac2027")

UTRKA = """<table><tr><td><a href="/utrke/slavonskatrka/2027/">14.02.2027.</a></td><td><a href="/utrke/slavonskatrka/2027/">10. Slavonska trka</a></td><td>507</td><td><a href="/utrke/slavonskatrka/2027/">Detalji</a></td></tr>
<tr><td><a href="/utrke/hyrox/2027/">01.05.2027.</a></td><td><a href="/utrke/hyrox/2027/">HYROX VARAŽDIN</a></td></tr>
<tr><td><a href="/utrke/stara/2026/">19.12.2026.</a></td><td><a href="/utrke/stara/2026/">Božićna utrka</a></td></tr></table>"""
INFO = "<b>Organizator:</b> AK<p>Vrijeme održavanja</p><h5>14.02.2027. 10:00</h5><p>Mjesto</p><h5>Slavonski Brod, centar</h5><p>Vrste utrka</p><h5>100m</h5><h5>5km</h5><h5>Polumaraton 21 km</h5><h5>Štafeta 2x2.5km</h5><p>" + "Dug opis trke. " * 9 + "</p>"

def test_utrka():
    t, = osvezi.utrka(UTRKA, {}, lambda u: INFO, "2026-12-26")
    assert (t["naziv"], t["grad"], t["vreme"], t["distance"]) == ("10. Slavonska trka", "Slavonski Brod", "10:00", ["5 km", "21,1 km"])
    def ne(u): raise AssertionError("ne sme ponovo")
    assert osvezi.utrka(UTRKA, {t["id"]: t}, ne, "2026-12-26")[0]["grad"] == "Slavonski Brod"

def test_plejer():
    assert "dQw4w9WgXcQ" in sajt.plejer("https://www.youtube.com/watch?v=dQw4w9WgXcQ")["url"]
    assert sajt.plejer("https://open.spotify.com/episode/abc123?si=1")["vrsta"] == "zvuk"
    assert sajt.plejer("javascript:alert(1)") is None and sajt.plejer("") is None

def test_ical():
    t = osvezi.ical("BEGIN:VEVENT\r\nUID:1\r\nDTSTART;VALUE=DATE:20270501\r\nSUMMARY:Trka\\, prva\r\nLOCATION:Niš\\, Srbija\r\nEND:VEVENT", {"naziv": "X"})
    assert t[0]["naziv"] == "Trka, prva" and t[0]["grad"] == "Niš" and t[0]["datum"] == "2027-05-01"

def test_kvar_ne_brise():
    stare = [dict(naziv=str(i), datum="2027-05-01", izvor="A") for i in range(6)]
    def puca(): raise IOError("nema mreže")
    assert osvezi.osvezi_izvor("A", puca, stare, "2027-01-01")[0] == stare
    assert osvezi.osvezi_izvor("A", lambda: stare[:1], stare, "2027-01-01")[0] == stare
    assert len(osvezi.osvezi_izvor("A", lambda: stare[:5], stare, "2027-01-01")[0]) == 5

def test_sajt():
    trke, strane = sajt.napravi(date(2026, 12, 26))
    assert sum("avala" in t["slug"] for t in trke) == 1                  # ručna i automatska su spojene
    assert next(t for t in trke if "avala" in t["slug"])["vreme"] == "09:30"
    assert sum("zagreb21" in t["slug"] for t in trke) == 1
    assert "podkast/primer-epizode/" not in strane                       # skica se ne objavljuje
    for t in trke: assert t["g"]["drzava"], t["grad"]
    assert sum(p.startswith("en/") for p in strane) == sum(not p.startswith("en/") for p in strane)
    for p, h in strane.items():                                           # nema srpskih reči u engleskom meniju i dugmadima
        if p.startswith("en/"): assert not re.search(r">\s*(Smeštaj|Prevoz|Oprema|Doručak|Sve države|Početak meseca|Srbija|Hrvatska)\b", h), p
    for put, html in strane.items():
        for h in re.findall(r'href="(/[^"#?]*)', html):
            f = sajt.K / "dist" / h.lstrip("/"); assert f.is_file() or (f / "index.html").is_file(), (put, h)
    assert "2026" not in "".join(t["slug"] for t in sajt.ucitaj_trke(date(2027, 1, 1)))

def test_oprema():
    x = """<?xml version="1.0" encoding="UTF-8"?><rss><channel><item><title>Shoe &amp;amp; Review</title><link>https://a.com/1</link><pubDate>Thu, 24 Dec 2026 13:00:00 +0000</pubDate><description>&lt;p&gt;Kratka najava ovog testa je duža od četrdeset znakova.&lt;/p&gt; The post X appeared first on Y.</description></item><item><title>Bike Saddle Bag</title><link>https://a.com/2</link></item><item><title>Zlo</title><link>javascript:1</link></item></channel></rss>"""
    assert osvezi.rss(x, "A", date(2026, 12, 26)) == [dict(naslov="Shoe & Review", link="https://a.com/1", datum="2026-12-24", izvor="A", tema="patike", opis="Kratka najava ovog testa je duža od četrdeset znakova.")]
    assert [osvezi.tema(n) for n in ("Garmin Forerunner 975 review", "Best gels for marathon", "Injinji Toesocks Review", "How to pace a 10K", "Kipchoge wins", "TYRFORCE Elite V2 Lifter Review", "2026 review: the best of the jumps")] == ["satovi", "ishrana", "odeca", "trening", "price", "patike", "price"]
    assert len(osvezi.kratko("reč " * 200)) <= 151
    r = osvezi.radovi({"uids": ["5"], "5": {"title": "Shoes &lt;i&gt;x&lt;/i&gt;.", "sortpubdate": "2026/12/01 00:00", "fulljournalname": "J"}})
    assert r == [dict(naslov="Shoes x", link="https://pubmed.ncbi.nlm.nih.gov/5/", datum="2026", izvor="J")]

def test_partner():
    p = sajt.partner({"partneri": {"smestaj": "https://p.rs/?u={url_kodiran}"}}, "smestaj", "https://b.com/?a=1&b=2")
    assert p == dict(url="https://p.rs/?u=https%3A%2F%2Fb.com%2F%3Fa%3D1%26b%3D2", placen=True)

def test_objave():
    n = dict(channelService="tiktok", sentAt="2026-12-26T08:00:00Z", text="Trka", assets=[dict(source="https://www.tiktok.com/@x/video/1?utm=2", thumbnail="https://s/1.webp")])
    x = osvezi.objave([n, dict(n, sentAt=None), dict(n, channelService="instagram", externalLink="https://instagram.com/p/a/"), dict(n, channelService="instagram", externalLink="https://www.instagram.com/stories/x/1")])
    assert len(x) == 2 and x[0]["link"] == "https://www.tiktok.com/@x/video/1" and x[1]["link"].endswith("/p/a/")

def test_spojene_objave():
    o = lambda m, t, s, d="2027-01-21": dict(mreza=m, ime=m, link=f"https://{m}/{s}", datum=d, tekst=t, slika=s)
    x = sajt.spoji_objave([o("tiktok", "Kalendar trka, jedan dodir", "a"), o("instagram", "Kalendar trka, jedan dodir od tebe", "b"), o("tiktok", "Naslov", "c"), o("instagram", "Drugačiji tekst", "c"), o("instagram", "Planovi", "d"), o("tiktok", "Recap", "e")])
    assert [len(k["mreze"]) for k in x] == [2, 2, 1, 1] and x[0]["link"].startswith("https://instagram") and x[0]["mreze"][0]["mreza"] == "instagram"

def test_vreme():
    from datetime import timedelta
    dani = [date(2016, 1, 1) + timedelta(i) for i in range(3653)]; k = lambda f: {x.strftime("%Y%m%d"): f(x) for x in dani}
    p = osvezi.petodnevni(dict(T2M_MAX=k(lambda x: 30 if x.month == 7 else 10), T2M_MIN=k(lambda x: -999 if x.day == 1 else 5), PRECTOTCORR=k(lambda x: 2 if x.day % 2 else 0)))
    assert len(p) == 73 and p[38][:2] == [30, 5] and p[0][:2] == [10, 5] and 40 <= p[20][2] <= 60
    niz = [dict(time=f"2026-12-27T{h:02}:00:00Z", data=dict(instant=dict(details=dict(air_temperature=h)), next_1_hours=dict(details=dict(precipitation_amount=.5)))) for h in range(24)]
    assert osvezi.dan_prognoze(niz, "2026-12-27", 20.4) == dict(maks=16, min=5, kisa=6.0)
    assert osvezi.dan_prognoze(niz, "2026-12-29", 20.4) is None

def test_obala():
    more, kopno, ostrvo = [[24, 22, 10]] * 73, [[32, 18, 20]] * 73, [[25, 22, 10]] * 73
    assert osvezi.spoji_obalu(more, [ostrvo, kopno])[0] == [28, 20, 15] and osvezi.spoji_obalu(more, [ostrvo]) is None

def test_opis():
    assert osvezi.cist_opis(osvezi.latinica("Рига (лет. Rīga, ливон. Rīgõ) је главни град и највеће градско насеље Летоније.")) == "Riga je glavni grad i najveće gradsko naselje Letonije."
    assert osvezi.cist_opis("Kratko.") == ""
    assert osvezi.cist_opis("Beč (nem. Wien, bečki (dijalekt) Wean) je glavni grad Austrije. Prema popisu iz 2021. ima 2 miliona. Leži na Dunavu od 15. Maja i sv. Petra dalje.") == "Beč je glavni grad Austrije. Leži na Dunavu od 15. Maja i sv. Petra dalje."

def test_mesto():
    assert osvezi.mesto_iz("Zagreb, ispred biblioteke") == "Zagreb"
    assert osvezi.mesto_iz("ul. Ksavera Šandora Đalskog, 49210 Zabok") == "Zabok"
    assert osvezi.mesto_iz("ul. Ksavera Šandora Đalskog") == ""

def test_putovanja_bez_duplikata(monkeypatch):
    p = lambda grad, dan: dict(trka="T", grad=grad, od=date(2027, 3, 4), do=date(2027, 3, 9), dan_trke=dan, distance=[], paketi={}, link="")
    lis, ber = p("Lisabon", date(2027, 3, 7)), p("Berlin", date(2027, 4, 4))
    monkeypatch.setattr(sajt, "yml", lambda f: dict(agencije=[dict(agencija="A", sajt="", procitano=date(2026, 12, 26), putovanja=[lis]), dict(agencija="B", sajt="", procitano=date(2026, 12, 26), putovanja=[lis, ber])]))
    x = sajt.ucitaj_putovanja(dict(putovanja=True), date(2026, 12, 26))
    assert [(q["grad"], q["agencija"]) for q in x["putovanja"]] == [("Lisabon", "A"), ("Berlin", "B")]

def test_zakazan_tekst():
    ima = lambda dan: "kosutnjak" in [b["slug"] for b in sajt.ucitaj_tekstove("gde-trcati", danas=dan)]
    assert not ima(date(2027, 1, 18)) and ima(date(2027, 1, 19))

def test_prijavljene():
    x = dict(trke=[dict(id="a", naziv="Trka u Nišu", datum="2027-05-09", vreme="", grad="novi sad", drzava="rs", duzine=[5, 21.1], vrsta="ulica", link="https://x.rs/", start="")], ceka=0)
    t, = osvezi.prijavljene(x, {"Novi Sad": {}})
    assert (t["grad"], t["distance"], t["izvor"]) == ("Novi Sad", ["5 km", "21,1 km"], "Prijava organizatora")

def test_prica_trkaca():
    b = sajt.prica_u_tekst(dict(id="ab12cd", naslov="Moja <i>prva</i> trka", ime="Ana", trka="", grad="Niš", instagram="ana.run", strava="https://strava.app.link/Ab12cd", tekst="Prvi <script>pasus</script>.\nRed.\n\nDrugi.", fotke=["x", "y"], objavljeno="2027-01-05"))
    assert b["strava"][0]["link"] == "https://strava.app.link/Ab12cd"
    assert not sajt.prica_u_tekst(dict(id="ab12cd", naslov="Trka", ime="Ana", trka="", tekst="x", fotke=[], strava='https://zlo.com/"', objavljeno="2027-01-05"))["strava"]
    assert "<script>" not in b["html"] and b["html"].count("<p>") == 2 and "<br>" in b["html"]
    assert b["slika"] == "/prica-slika/x.jpg" and len(b["medija"]) == 1 and b["url"].endswith("-ab12/")

def test_ideje_i_najave():
    import ideje
    trke = [sajt.na_jeziku(t, sajt.yml("podesavanja.yml"), False) for t in sajt.ucitaj_trke(date(2026, 12, 26))]
    for p in ideje.parovi(trke, date(2026, 12, 26)): assert 5 <= p["dana"] <= 9 and p["a"]["grad"] != p["b"]["grad"] and p["km"] <= 900
    assert len({i[1] for i in ideje.IDEJE}) == len(ideje.IDEJE)
    n = [x["naziv"] for x in sajt.najave(date(2027, 4, 1), False)]
    assert "CEP Optaspeed 2.0" not in n and "CEP Optaflow" in n

def test_mejl():
    import mejl
    trke = [sajt.na_jeziku(t, sajt.yml("podesavanja.yml"), False) for t in sajt.ucitaj_trke(date(2027, 1, 7))]
    h = mejl.sastavi(trke, [], sajt.yml("podesavanja.yml"), date(2027, 1, 7), sajt.vikendi(date(2027, 1, 7)), lambda p: p)
    assert "<!--UVOD-->" in h and "data-odjava" in h and 'data-dan="2027-01-07"' in h and "<title>Ovog vikenda: BBKT 2027" in h and "BBKT 2027" in h and "Maraton u Londonu" not in h and "/odjava/" in h

def test_zatvorene_ekipe_nisu_javne():
    from pathlib import Path
    h = Path("static/tim/index.html").read_text("utf-8")
    assert "noindex" in h and "no-referrer" in h and "/tim/" not in Path("sajt.py").read_text("utf-8")

def test_upisan_datum(monkeypatch):
    auto = osvezi.prijavljene(dict(trke=[dict(id="1111-2222", naziv="Skopski maraton", datum="2027-10-03", grad="Skoplje", drzava="mk", duzine=[42.2], vrsta="ulica", link="", za="Skopski maraton"),
        dict(id="3333-4444", naziv="Maraton u Atini", datum="2027-11-07", grad="Atina", drzava="gr", duzine=[], vrsta="ulica", link="https://instagram.com/p/x", za="Maraton u Atini")]), {"Skoplje": {}, "Atina": {}})
    pravi = sajt.js; monkeypatch.setattr(sajt, "js", lambda p: [dict(a) for a in auto] if p.endswith("automatski.json") else pravi(p))
    t = {x["naziv"]: x for x in sajt.ucitaj_trke(date(2027, 1, 7))}
    assert str(t["Skopski maraton"]["datum"]) == "2027-10-03" and t["Skopski maraton"]["naziv_en"] == "Skopje Marathon"
    assert str(t["Maraton u Atini"]["datum"]) == "2027-11-07" and t["Maraton u Atini"]["potvrdjeno"] and "5 km" in t["Maraton u Atini"]["distance"]
    assert "Skopski maraton" not in [o["naziv"] for o in sajt.ceka_datum(date(2027, 1, 7))] and "Zagrebački maraton" not in [o["naziv"] for o in sajt.ceka_datum(date(2027, 11, 1))]

def test_kako_do_trke():
    cfg = sajt.yml("podesavanja.yml"); g = sajt.js("podaci/gradovi.json")
    p = lambda grad, c=cfg: sajt.kako_do_trke(c, dict(grad=grad, g=g[grad], datum=date(2027, 4, 11), kraj=date(2027, 4, 11)), False)
    assert not p("Zlatibor")["avion"] and p("Berlin")["prvo_avion"] and p("Bratislava")["vinjeta"] and p("Beograd")["izabran"] == "Novi Sad"
    assert not p("Tokio")["kopno"] and "2027-04-10" in p("Berlin")["letovi"]["url"] and p("Berlin")["automobil"] is None
    x = p("Berlin", {**cfg, "partneri": {"letovi": "https://m.example/k?u={url_kodiran}", "automobil": "https://m.example/a?u={url_kodiran}"}})
    assert x["letovi"]["placen"] and x["letovi"]["url"].startswith("https://m.example/k?u=https%3A") and x["automobil"] is None
    assert p("Atina")["automobil"]["placen"] and p("Atina")["transfer"] and not p("Atina")["internet"] and p("Tokio")["internet"]
    svi = {v["en"] for v in g.values()}; assert sajt.GDE["transfer"] | sajt.GDE["prtljag"] <= svi

def test_drive_samo_na_pocetnoj():
    from pathlib import Path
    ima = [str(f.relative_to("dist")) for f in Path("dist").rglob("*.html") if "emrldco" in f.read_text("utf-8")]
    assert ima in ([], ["index.html"])
    if ima: assert 'type="email"' not in Path("dist/index.html").read_text("utf-8")

def test_dopune(monkeypatch):
    pravi = sajt.js; dop = {"maraton-u-milanu-2027": {"datum": "2027-04-11", "duzine": [10, 21.1], "vreme": "08:30", "link": "https://x.rs/"}, "maraton-u-rimu-2027": {"skloni": True}}
    monkeypatch.setattr(sajt, "js", lambda p: dop if p.endswith("dopune.json") else pravi(p))
    t = {x["slug"]: x for x in sajt.ucitaj_trke(date(2027, 1, 7))}; m = t["maraton-u-milanu-2027"]
    assert (str(m["datum"]), str(m["kraj"]), m["distance"], m["vreme"], m["link"]) == ("2027-04-11", "2027-04-11", ["10 km", "21,1 km"], "08:30", "https://x.rs/") and "maraton-u-rimu-2027" not in t

def test_slike_za_deljenje():
    import kartice
    cfg = sajt.yml("podesavanja.yml")
    for t in sajt.ucitaj_trke(date(2026, 12, 27))[:3]: t = sajt.na_jeziku(t, cfg, True); assert kartice.nacrtaj(t, False).size == (1200, 630) and kartice.nacrtaj(t, True).size == (1080, 1920)
    assert kartice.latinicom("Ванилица Љубав") == "Vanilica Ljubav"

def test_statistika_samo_na_javnim_stranama():
    from pathlib import Path
    bez = {str(f.relative_to("dist")) for f in Path("dist").rglob("*.html") if "cloudflareinsights" not in f.read_text("utf-8")}
    assert "index.html" not in bez and "en/index.html" not in bez and {"odjava/index.html", "upravljanje/index.html", "tim/index.html", "mejl/sr/index.html"} <= bez
    assert all("cloudflareinsights" not in f.read_text("utf-8") for f in Path("dist").rglob("*.html") if "data-odjava" in f.read_text("utf-8"))

def test_runtrace_duzine():
    h = "<title>X 9K</title><div><a>BBKT 12K</a><a>6,5 km</a><a>Štafeta 21 km</a><span>Polumaraton</span></div><table><tr><td>Ana 10K tim</td></tr></table>"
    assert osvezi.runtrace_duzine(h) == ["6,5 km", "12 km", "21,1 km"]
    nove = [dict(id="a", link="https://runtrace.net/a/reg"), dict(id="b", link="https://runtrace.net/b")]; otvoreno = []
    osvezi.sa_duzinama(nove, [dict(id="a", distance=["5 km"])], lambda u: otvoreno.append(u) or h)
    assert nove[0]["distance"] == ["5 km"] and otvoreno == ["https://runtrace.net/b"]

def test_cene_i_uspon():
    trke, strane = sajt.napravi(date(2026, 12, 27)); bg = next(t for t in trke if "beogradski-maraton" in t["slug"])
    c = sajt.cena_trke(bg, date(2027, 2, 20), False)
    assert c["rok"] == "1. marta" and c["dana"] == 9 and c["redovi"][0]["cene"][1] == ("21,1 km", "70 €")
    assert sajt.cena_trke(bg, date(2027, 4, 5), False)["redovi"][0]["sada"] is False          # između dva roka prijava ne važi
    assert sajt.cena_trke(bg, date(2027, 4, 5), False)["rok"] == "" and sajt.cena_trke(bg, date(2027, 4, 19), False) is None
    assert sajt.cena_trke(bg, date(2027, 1, 1), True)["redovi"][0]["cene"][1] == ("21.1 km", "€70")
    kljucevi = {t["slug"] for t in trke}
    assert not [k for k in sajt.yml("podaci/dodaci.yml") if k[-4:] == "2027" and k not in kljucevi]

def test_zemlje_su_iste_svuda():
    """Zemlja koju obrazac nudi mora da postoji i na serveru i na /upravljanje/, inače se trka odbija."""
    import re, sajt
    koren = sajt.K; s = (koren / "server/trke.js").read_text("utf-8"); a = (koren / "static/upravljanje/upravljanje.js").read_text("utf-8")
    server = set(" ".join(re.findall(r"'([a-z ]+)'", s.split("DRZAVE =")[1].split(".split")[0])).split())
    uprava = set(re.findall(r"'?(\w\w)'?:'", a.split("DRZ={")[1].split("}")[0]))
    assert server == uprava == set(sajt.DRZAVE_PRIJAVA)

def test_price_i_iskustva(monkeypatch):
    """Priča se vezuje za trku, saveti prave stranu, a trka koje nema ulazi u „Čekamo datum“."""
    from datetime import date
    import sajt
    p = dict(ime="Test", instagram="", fotke=[], objavljeno="2027-01-05", poslato="2027-01-05", tekst="", nova=None, opet="da")
    price = [dict(p, id="aaaa1111", naslov="Boka opet", trka="Bokeški maraton", trka_k="bokeski-maraton", grad="", kad="2026-12", saveti=dict(staza="Ravno <b>uz</b> more.", savet="Ponesi jaknu.")),
             dict(p, id="bbbb2222", naslov="Trka oko jezera", trka="Trka oko izmišljenog jezera", trka_k="", grad="Izmišljeno", kad="2026-09", nova=dict(drzava="rs", link=""), saveti=dict(staza="Krug od 5 km.", hrana="Riba na obali."))]
    monkeypatch.setattr(sajt, "price_trkaca", lambda cfg: price)
    trke, strane = sajt.napravi(date(2027, 1, 6))
    b = strane["ideje/iskustva-bokeski-maraton/"]
    assert "Ponesi jaknu." in b and "Apartman Popović" in b and "Trčali bi opet: 2 od 2." in b and "<b>uz</b>" not in b
    assert "očekuje se u septembru 2027." in strane[""] and "Trka oko izmišljenog jezera" in strane[""]
    assert "Riba na obali." in strane["ideje/iskustva-trka-oko-izmisljenog-jezera/"] and "Očekuje se u septembru 2027." in strane["blog/trka-oko-jezera-bbbb/"]
    assert "Sledeća prilika" in strane["blog/moja-trkacka-prica-8-maraton-u-atini/"]

def test_prosle_trke():
    """Održana trka ostaje na istoj adresi, sa pozivom za iskustvo, a u kalendaru je više nema."""
    pre = {t["slug"]: t for t in sajt.ucitaj_trke(date(2026, 12, 26))}; trke, strane = sajt.napravi(date(2027, 2, 10))
    sada = {t["slug"] for t in trke}; stare = [t for s, t in pre.items() if t["kraj"] < date(2027, 2, 10)]
    assert len(stare) > 20 and not sada & {t["slug"] for t in stare} and sada <= set(pre)
    for t in stare: assert "napisi-pricu/?trka=" in strane[t["url"]] and t["url"] in strane["prosle-trke/"], t["slug"]
    assert not any(t["url"] in strane["trke/"] or f'data-id="{t["slug"]}"' in strane[""] for t in stare)

def test_40_za_40():
    """Priča izlazi na svoj datum, na oba jezika, i tada je ima na strani izazova i na početnoj."""
    _, a = sajt.napravi(date(2027, 1, 6)); _, b = sajt.napravi(date(2027, 1, 15))
    assert "blog/vezirac-trail/" not in a and a["40-za-40/"].count("<li") >= 40
    for p in ("blog/vezirac-trail/", "en/blog/vezirac-trail/", "blog/becej-moja-prica/", "en/blog/becej-moja-prica/"): assert p in b
    assert "/blog/malta-moja-prica/" in b["40-za-40/"] and "/blog/becej-moja-prica/" in b[""]
    assert "/trka/10-zimski-nocni-polumaraton-2027/" in a["40-za-40/"] and "/en/race/10-zimski-nocni-polumaraton-2027/" in a["en/40-for-40/"]
    _, c = sajt.napravi(date(2027, 2, 10)); assert "zimski-nocni-polumaraton-2027" not in c["40-za-40/"]      # posle trke link nestaje

def test_italija():
    """Najvažnije trke u Italiji su u kalendaru, a nalaze se i po italijanskom imenu grada."""
    trke, strane = sajt.napravi(date(2026, 12, 28)); it = [t for t in trke if t["g"].get("kod") == "it"]
    assert len(it) >= 38 and {"Monca", "Torino", "Napulj", "Trst", "Rim"} <= {t["grad"] for t in it} and all(t["g"].get("lat") for t in it)
    for x in ("napoli", "monza", "torino", "trieste", "bologna"): assert re.search(f'data-tekst="[^"]*{x}', strane[""] + strane["trke/"]), x

def test_sredozemlje():
    """Grčka, Kipar, Španija i Malta: najvažnije trke su tu, a rasprodate su označene."""
    trke, strane = sajt.napravi(date(2026, 12, 28)); po = {k: [t for t in trke if t["g"].get("kod") == k] for k in ("es", "gr", "cy", "mt")}
    assert len(po["es"]) >= 34 and len(po["gr"]) >= 18 and len(po["cy"]) >= 10 and len(po["mt"]) >= 4 and all(t["g"].get("lat") and t["g"].get("en") for l in po.values() for t in l)
    assert "2027-03-07" in {str(t["datum"]) for t in po["gr"] if t["grad"] == "Atina"} and all(t["rasprodato"] for t in po["es"] if t["slug"] in ("maraton-u-sevilji-2027", "maraton-u-barseloni-2027", "polumaraton-u-barseloni-2027"))

def test_slika_sezone():
    """Moja sezona nudi tri izgleda slike za sve izabrane trke, a uz fotografije ide i ime autora."""
    _, s = sajt.napravi(date(2026, 12, 28)); d = json.loads((sajt.K / "dist/trke.json").read_text("utf-8"))
    for p in ("moja-sezona/", "en/my-season/"): assert s[p].count("data-nacrt=") == 3 and "/slika-sezone.js" in s[p] and "/alati.js" in s[p]
    assert (sajt.K / "dist/slika-sezone.js").exists() and d["maraton-u-rigi-2027"]["foto"].count(",") >= 1

def test_nazivi_latinicom():
    """Znamenitosti se ne ispisuju na hindu, kineskom, arapskom ili ćirilici."""
    import osvezi
    lose = [(k, z["naziv"]) for k, g in sajt.js("podaci/gradovi.json").items() for z in g["znamenitosti"] if not osvezi.citljivo(z["naziv"] + z.get("naziv_en", ""))]
    assert not lose and osvezi.citljivo("Đenova, Alcázar, São") and not osvezi.citljivo("एल्बर्ट हॉल")

def test_polasci():
    """Grad polaska: region, Evropa i svet, bez ponavljanja, a svaka vremenska zona vodi u jedan grad."""
    svi = sajt.POLASCI + sajt.POLASCI_EVROPA + sajt.POLASCI_SVET; zone = [p[5] for p in svi if p[5]]
    assert len(svi) >= 75 and len({p[0] for p in svi}) == len(svi) and len(set(zone)) == len(zone) and all(-60 < p[3] < 72 and -180 < p[4] < 180 for p in svi)
    _, s = sajt.napravi(date(2026, 12, 28)); x = s["trka/maraton-u-rigi-2027/"]
    assert x.count("<optgroup") == 3 and 'data-zona="Europe/Vienna"' in x and re.search(r'value="Beograd"[^>]* selected', x)

def test_od_hip_hopa():
    """Priča o My People izlazi 18. februara, na oba jezika, sa slikama u tekstu."""
    _, a = sajt.napravi(date(2027, 2, 17)); _, b = sajt.napravi(date(2027, 2, 18)); p = "blog/od-hip-hopa-do-trcanja/"
    assert p not in a and p not in "".join(a.values())
    for k in (p, "en/" + p): assert b[k].count("<figure>") == 2 and all((sajt.K / "sadrzaj/slike/od-hip-hopa" / f).exists() and f in b[k] for f in ("broj-07-08.jpg", "broj-22.jpg", "hronike.jpg")) and "ove trke" not in b[k]

def test_vodic_u_shopu():
    """Vodič se u Shopu pojavljuje tek od datuma iz podešavanja, na oba jezika."""
    _, a = sajt.napravi(date(2027, 1, 3)); _, b = sajt.napravi(date(2027, 1, 4))
    assert "trci-i-putuj" not in a["shop/"] and "trci-i-putuj" not in a["en/shop/"]
    for p in ("shop/", "en/shop/"): assert "data-vodic" in b[p] and "/vodici/trci-i-putuj-2027.pdf" in b[p]
    assert "data-vodic" not in b["prijava/"]

def test_trka_u_svakoj_zemlji():
    """Brojač, mapa i spiskovi se slažu sa podaci/zemlje.json, a svaka trka „na redu“ ima svoju stranu u kalendaru."""
    _, s = sajt.napravi(date(2027, 1, 2)); a, e = s["gde-sam-trcao/"], s["en/where-i-have-run/"]; Z = sajt.js("podaci/zemlje.json")["zemlje"]; n = lambda x: sum(z["status"] == x for z in Z)
    assert len(Z) == len({z["kod"] for z in Z}) == 50 and "XK" not in {z["kod"] for z in Z}
    assert f"<b>{n('istrcano')}<i> / 50</i></b>" in a and f"Još {n('ostaje')}</h2>" in a and f"{n('ostaje')} to go</h2>" in e
    for z in Z: assert f'class="z {z["status"]}" data-kod="{z["kod"]}"' in a or f'class="z mala {z["status"]}" data-kod="{z["kod"]}"' in a
    assert e.count("/en/race/") >= 8 and "strava.com/activities" not in a and "Nema svoju trku. Još uvek." in a and "Marakeš" in a
    assert f">{n('istrcano')}<i>/50</i>" in s[""] and "<b>%d<i>/50</i></b>" % n("istrcano") in s["blog/"] and "gde-sam-trcao" not in s[""].split("</header>")[0] and 'href="/trka/polumaraton-u-varsavi-2027/"' in a

def test_dodaj_trku_u_evropi():
    """Posle trke: planirana zemlja prelazi u istrčane, ista trka ne ulazi dvaput, a nova trka u staroj zemlji ne menja broj."""
    import copy, sys; sys.path.insert(0, str(sajt.K / "alat")); import evropa_trka as E
    j = sajt.zemlje_evrope(); pre = sum(z["status"] == "istrcano" for z in j["zemlje"]); x = copy.deepcopy(j)
    assert E.dodaj(x, "PL", "Varšava", "Warsaw", "2027-03-14", "Warsaw Half Marathon", 21.2) == f"Poljska dodata, {pre + 1}/50"
    z = next(z for z in x["zemlje"] if z["kod"] == "PL"); assert z["status"] == "istrcano" and z["prvi_grad_sr"] == "Varšava" and "datum" not in z and len(z["trke"]) == 1
    assert E.dodaj(x, "PL", "Varšava", "Warsaw", "2027-03-14", "Warsaw Half Marathon", 21.2) is None
    assert E.dodaj(x, "IT", "Milano", "Milan", "2027-03-21", "Stramilano", 21.1).endswith(f"ostaje {pre + 1}/50") and not x["ponovo"]
    with pytest.raises(SystemExit): E.dodaj(x, "XK", "a", "a", "2027-03-21", "a", 5)

def test_podeli_sajt():
    """Dugme za deljenje je u vrhu svake strane, a link vodi na početnu na istom jeziku."""
    _, s = sajt.napravi(date(2026, 12, 28))
    assert all('class="deli"' in s[p] for p in ("", "en/", "blog/", "shop/")) and 5 <= s["podeli/"].count("data-story") <= 6
    assert 'data-url="https://myrunningpeople.com/"' in s["podeli/"] and 'data-url="https://myrunningpeople.com/en/"' in s["en/share/"]
    assert {f.name for f in (sajt.K / "dist/slike/story/sajt").iterdir()} == {f"{v}{j}.jpg" for v in ("mapa", "mala", "moja-trka", "ponovi", "nedelja", "vikend", "moja-prica") for j in ("", "-en")}

def test_oprema_na_srpskom():
    """Na srpskoj strani nema vesti bez prevoda, a na engleskoj ostaje original."""
    _, s = sajt.napravi(date(2026, 12, 28)); v = sajt.js("podaci/oprema.json"); p = sajt.yml("podaci/prevodi-vesti.yml")
    for x in v["vesti"] + v["oprema"] + v["ishrana"] + v["povrede"]: assert (x["link"] in s["oprema/"]) == (x["link"] in p) and x["link"] in s["en/gear/"]
    a = s["oprema/"]; assert a.index("Naslovi i kratke najave") < a.index("<section class=\"uzak")

def test_jos_vesti():
    """Testiranja ostaju godinu dana, vesti sa trka 30 dana, a na srpskoj strani samo prevedeno."""
    v = lambda l, dat, tema: dict(naslov=l, link=l, datum=dat, tema=tema, izvor="A"); pre = [v("a", "2026-12-20", "price"), v("b", "2026-11-20", "price"), v("c", "2026-03-01", "patike"), v("d", "2025-12-01", "patike"), v("e", "2027-01-01", "patike")]
    assert [x["link"] for x in osvezi.starije_vesti(pre, [pre[4]], date(2027, 1, 2))] == ["a", "c"]
    _, s = sajt.napravi(date(2027, 1, 2)); st = sajt.js("podaci/oprema.json")["starije"]; p = sajt.yml("podaci/prevodi-vesti.yml")
    assert 'href="/jos-vesti/"' in s["oprema/"] and 'href="/en/more-news/"' in s["en/gear/"]
    for x in st: assert (x["link"] in s["jos-vesti/"]) == (x["link"] in p) and x["link"] in s["en/more-news/"]

def test_poruka_nedelje():
    """Svakog ponedeljka druga poruka, a sve su popunjene na oba jezika i staju na sliku."""
    import podeli; p = sajt.yml("podaci/story-poruke.yml"); dan = lambda *a: podeli.poruka_nedelje(p, date(*a))[0]
    assert dan(2026, 12, 27) == dan(2027, 1, 3) == p[0] and dan(2027, 1, 4) == p[1]
    for x in p:
        assert x["vrsta"] in ("tekst", "popuni", "izbor") and len(x.get("redovi") or []) == len(x.get("redovi_en") or [])
        for en in (False, True): podeli.crtaj_poruku(x, en, 0)

def test_moja_prica():
    """Jedan link za svih devet epizoda, sa svojom slikom, na oba jezika."""
    _, s = sajt.napravi(date(2026, 12, 28)); a, b = s["moja-prica/"], s["en/my-story/"]
    assert a.count("/blog/moja-trkacka-prica-") >= 9 and "deljenje-prica.jpg" in a and "deljenje-prica-en.jpg" in b and "data-podeli" in a
    for x, ime, mejl in ((a, "Sledeće trke u Srbiji", "/prijava/"), (b, "Next races in Serbia", "/en/newsletter/")):
        kraj = x.split(ime, 1)[1].split("</section>")[0]
        assert kraj.count('class="trka"') == 3 == kraj.count('data-deo="srbija"') and f'href="{mejl}"' in kraj

def test_ristin_pecat():
    t = dict(grad="Varšava", datum=date(2027, 3, 14), kraj=date(2027, 3, 14)); s = [dict(grad="Varšava", datum="2027-03-14")]
    assert sajt.ristin_pecat(t, None, s, {}, False)["ide"] and sajt.ristin_pecat(dict(t, grad="Beč"), None, s, {}, False) is None
    p = sajt.yml("podaci/rista.yml")["trcao"]; assert len({x["trka"] for x in p}) == len(p) and all(bool(x.get("rec")) == bool(x.get("rec_en")) for x in p)

def test_crtez_staze():
    c = sajt.crtez_staze("malta-moja-prica", False)
    assert c["km"] == "21,1" and c["linija"].startswith("M") and [o[0] for o in c["oznake"]] == [5, 10, 15, 20] and sajt.crtez_staze("nema-je", False) is None
    assert not {"hr", "puls", "time"} & set(json.loads((sajt.K / "podaci/staze/malta-moja-prica.json").read_text("utf-8")))

def test_krak_na_stazi():
    k = sajt.crtez_staze("indjija-trail-moja-prica", True)["krak"]
    assert k["linija"].count("L") > 20 and k["tekst"] == ["this is where I", "missed the turn"] and sajt.crtez_staze("vezirac-trail", True)["krak"] is None

def test_novogodisnji_izgled():
    strane = sajt.napravi(date(2027, 1, 1))[1]
    assert "Srećna Nova 2027!" in strane[""] and "Happy New Year 2027!" in strane["en/"]
    assert "cestitka" in sajt.napravi(date(2027, 1, 7))[1][""] and "cestitka" not in sajt.napravi(date(2027, 1, 8))[1][""]             # posle praznika ga nema

def test_destinacije():
    s = sajt.napravi(date(2026, 12, 26))[1]
    for p, pocetna, dugme in (("destinacije/", "", "/destinacije/"), ("en/destinations/", "en/", "/en/destinations/")):
        assert s[p].count('class="kartica"') > 300 and f'href="{dugme}"' in s[pocetna]
    assert "Koloseum" in s["destinacije/"] and "Colosseum" in s["en/destinations/"]

def test_prijave_trka():
    a = [t for t in sajt.js("podaci/automatski.json") if t["izvor"] == "Prijava organizatora" and t["datum"] >= "2027-01-02"]
    t = [i for x in sajt.ucitaj_trke(date(2027, 1, 2)) for i in x.get("prijave", [])]
    assert all(x["id"] in t for x in a)              # svaka prijavljena trka zna svoju stranu, pa organizator dobija ispravan link

def test_cist_naziv():
    c = osvezi.cist_naziv
    assert c("Trail 2027 (8–10 Jan; entries closed)") == "Trail 2027" and c("Trka (Novi Sad)") == "Trka (Novi Sad)"

def test_wings_for_life():
    s = sajt.napravi(date(2027, 1, 2))[1]
    i = s["ideje/wings-for-life/"]
    assert i.index("World Run Beograd") < i.index("World Run Zadar") and "Trči odakle hoćeš" in i and "Run from anywhere" in s["en/ideas/wings-for-life/"]
    assert 'href="/ideje/wings-for-life/"' in s["trka/wings-for-life-world-run-beograd-2027/"]

def test_trke_na_mejl_na_strani_trke():
    """Svaka strana trke u sadržaju ima dugme za prijavu na mejl, na oba jezika."""
    _, s = sajt.napravi(date(2027, 1, 2))
    for deo, adresa in (("trka/", "/prijava/"), ("en/race/", "/en/newsletter/")):
        strane = [h for p, h in s.items() if p.startswith(deo)]; assert strane
        for h in strane: assert h.split("</main>")[0].count(f'<a class="dugme" href="{adresa}"') == 1

def test_trke_na_ledu():
    s = sajt.napravi(date(2027, 1, 2))[1]; i = s["ideje/trke-na-ledu/"]
    assert all(x in i for x in ("Mongol 100", "Luleo", "Grenland", "Antarktik", "Koju da izabereš", "Rovaniemi", "Huvsgul")) and "What to wear" in s["en/ideas/ice-and-snow-races/"]

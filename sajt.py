"""Pravi ceo sajt u folder dist/.   python sajt.py
   --pregled <fajl>  pravi jednu HTML stranu za brz pregled."""
import json, re, shutil, sys, unicodedata
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote, urlencode
import markdown, nh3, yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup

K = Path(__file__).parent
MESECI = "januar februar mart april maj jun jul avgust septembar oktobar novembar decembar".split()
GEN = "januara februara marta aprila maja juna jula avgusta septembra oktobra novembra decembra".split()
MONTHS = "January February March April May June July August September October November December".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DRZAVE_EN = {"Srbija": "Serbia", "Hrvatska": "Croatia", "Slovenija": "Slovenia", "Bosna i Hercegovina": "Bosnia and Herzegovina", "Crna Gora": "Montenegro", "Severna Makedonija": "North Macedonia",
    "Portugal": "Portugal", "Italija": "Italy", "Češka": "Czechia", "Nemačka": "Germany", "Austrija": "Austria", "Velika Britanija": "United Kingdom", "Španija": "Spain", "Danska": "Denmark", "Norveška": "Norway",
    "Švajcarska": "Switzerland", "Mađarska": "Hungary", "Turska": "Turkey", "Grčka": "Greece", "Rumunija": "Romania", "Bugarska": "Bulgaria", "Slovačka": "Slovakia", "Francuska": "France", "Japan": "Japan", "Malta": "Malta", "Poljska": "Poland", "Letonija": "Latvia", "Brazil": "Brazil", "SAD": "USA"}
PUT_EN = {"trka": "race", "blog": "blog", "podkast": "podcast", "oprema": "gear", "o-sajtu": "about", "putovanja": "trips"}
DANI = "ponedeljak utorak sreda četvrtak petak subota nedelja".split()
yml = lambda p: yaml.safe_load((K / p).read_text("utf-8")) or []
js = lambda p: json.loads((K / p).read_text("utf-8"))

def slug(s):
    s = s.lower().replace("đ", "dj")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def d(x): return x if type(x) is date else date.fromisoformat(str(x)[:10])

def datum_tekst(a, b, en=False):
    if en:
        if a == b: return f"{a.day} {MONTHS[a.month-1]} {a.year}"
        if a.month == b.month: return f"{a.day}–{b.day} {MONTHS[a.month-1]} {a.year}"
        return f"{a.day} {MONTHS[a.month-1]} – {b.day} {MONTHS[b.month-1]} {b.year}"
    if a == b: return f"{a.day}. {GEN[a.month-1]} {a.year}."
    if a.month == b.month: return f"{a.day}. i {b.day}. {GEN[a.month-1]} {a.year}." if (b - a).days == 1 else f"{a.day}–{b.day}. {GEN[a.month-1]} {a.year}."
    return f"{a.day}. {GEN[a.month-1]} – {b.day}. {GEN[b.month-1]} {b.year}."

def km(s):
    m = re.match(r"([\d.,]+)", s); return float(m[1].replace(",", ".")) if m else 0

def duzine(distance):
    out = set()
    for x in map(km, distance):
        out.add("do10" if x <= 10.5 else "do20" if x < 21 else "polu" if x < 22 else "do42" if x < 42 else "maraton" if x < 43 else "ultra")
    return sorted(out)

def ista(a, b):
    """Da li je ručno upisana trka ista kao automatska?"""
    if a.get("zamenjuje") == b["id"]: return True
    if a["datum"] != b["datum"]: return False
    if b["id"].split(":")[-1] in a.get("link", ""): return True
    return SequenceMatcher(None, slug(a["naziv"]), slug(b["naziv"])).ratio() > .75

def ucitaj_trke(danas):
    trke, auto = yml("podaci/trke.yml"), js("podaci/automatski.json")
    for t in trke + auto: t["datum"] = d(t["datum"])
    for a in auto:
        r = next((t for t in trke if t.get("id") is None and ista(t, a)), None)
        if r: r.setdefault("vreme", a.get("vreme")); r.setdefault("izvor", a["izvor"]); continue
        trke.append(a)
    gradovi, zauzeto, out = js("podaci/gradovi.json"), set(), []
    for t in sorted(trke, key=lambda t: (t["datum"], t["naziv"])):
        t["kraj"] = d(t.get("kraj", t["datum"]))
        if t["kraj"] < danas: continue
        g = gradovi.get(t["grad"]) or dict(en=t["grad"], drzava="", kod="", znamenitosti=[])
        ime = t["naziv"]; s = slug(ime)
        if str(t["datum"].year) not in s: s += f"-{t['datum'].year}"
        while s in zauzeto: s += "-2"
        zauzeto.add(s)
        dist = t.get("distance") or []
        if not dist and "polumaraton" in s: dist = ["21,1 km"]
        vrsta = t.get("vrsta") or ("trail" if re.search(r"tr[ae]i?j?l|sky|ultra|planin", s) else "ulica")
        t.update(slug=s, g=g, distance=dist, duz=duzine(dist), vrsta=vrsta, potvrdjeno=t.get("potvrdjeno", True),
                 tekst=datum_tekst(t["datum"], t["kraj"]), dan=DANI[t["datum"].weekday()], url=f"trka/{s}/")
        out.append(t)
    return out

def partner(cfg, vrsta, url):
    sab = (cfg.get("partneri") or {}).get(vrsta) or ""
    return dict(url=sab.replace("{url_kodiran}", quote(url, safe="")).replace("{url}", url) if sab else url, placen=bool(sab))

def linkovi(cfg, t, en=False):
    od, do, g = t["datum"] - timedelta(1), t["kraj"] + timedelta(1), t["g"]
    grad = f"{g['en']}, {DRZAVE_EN.get(g['drzava'], g['drzava'])}"
    mesto = f"{t['start']}, {g['en']}" if t.get("start") else grad
    b = lambda m: "https://www.booking.com/searchresults." + ("en-gb" if en else "sr") + ".html?" + urlencode(dict(ss=m, checkin=od, checkout=do, group_adults=2, no_rooms=1))
    gm = lambda q: "https://www.google.com/maps/search/?" + urlencode(dict(api=1, query=q))
    pol = cfg["polazak"]
    x = dict(letovi=None, prevoz=None, od=od, do=do, noci=(do - od).days, blizu=partner(cfg, "smestaj", b(mesto)) if t.get("start") else None,
             grad=partner(cfg, "smestaj", b(grad)),
             obroci=[(n, k, gm(f"{q} {grad}")) for n, k, q in [("Doručak", "dorucak", "breakfast" if en else "doručak"), ("Ručak", "rucak", "lunch restaurant" if en else "restoran za ručak"), ("Večera", "vecera", "dinner restaurant" if en else "restoran za večeru")]],
             mapa=gm(("sights " if en else "znamenitosti ") + grad), start=gm(mesto) if t.get("start") else None,
             znam=[(z.get("naziv_en") or z["naziv"] if en else z["naziv"], gm(f"{z.get('naziv_en') or z['naziv']}, {g['en']}")) for z in g["znamenitosti"]],
             sajt=t.get("link") or "https://www.google.com/search?" + urlencode(dict(q=f"{t.get('naziv_en') or t['naziv']} {t['datum'].year} official site")))
    x["polazak_isti"] = pol == g["en"]
    if not x["polazak_isti"]:
        x["prevoz"] = partner(cfg, "prevoz", f"https://www.rome2rio.com/map/{quote(pol)}/{quote(g['en'])}")
        if g["kod"] not in ("rs", "ba", "me", ""):
            x["letovi"] = partner(cfg, "letovi", "https://www.google.com/travel/flights?" + urlencode(dict(hl="en" if en else "sr", q=f"Flights from {pol} to {g['en']} on {od} through {do}")))
    return x

def plejer(link):
    """YouTube ili Spotify link pretvara u adresu plejera koji se učita tek na klik."""
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|live/))([\w-]{11})", link or "")
    if m: return dict(url=f"https://www.youtube-nocookie.com/embed/{m[1]}?autoplay=1", vrsta="video")
    m = re.search(r"open\.spotify\.com/(?:intl-\w+/)?episode/(\w+)", link or "")
    if m: return dict(url=f"https://open.spotify.com/embed/episode/{m[1]}", vrsta="zvuk")

u_html = lambda t: nh3.clean(markdown.markdown(t, extensions=["extra", "sane_lists"]), link_rel="noopener nofollow")
golo = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
skrati = lambda t: t[:150].rsplit(" ", 1)[0] + "…" if len(t) > 150 else t

def ucitaj_tekstove(vrsta, skice=False):
    out = []
    for f in sorted((K / "sadrzaj" / vrsta).glob("*.md")):
        m = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", f.read_text("utf-8"), re.S)
        if not m: print(f"PRESKOČEN tekst bez zaglavlja: {f.name}"); continue
        z = yaml.safe_load(m[1]) or {}
        if (z.get("skica") and not skice) or not z.get("naslov"): continue
        dat = d(z.get("datum") or date.today())
        html = u_html(m[2])
        cist = golo(html); en = None
        if z.get("naslov_en") and z.get("tekst_en"):
            he = u_html(z["tekst_en"]); en = dict(naslov=z["naslov_en"], opis=z.get("opis_en") or skrati(golo(he)), html=Markup(he))
        s = slug(re.sub(r"^\d{4}-\d\d-\d\d-", "", f.stem))
        out.append(dict(naslov=z["naslov"], autor=z.get("autor") or "My Running People", grad=z.get("grad") or "", datum=dat, tekst=datum_tekst(dat, dat),
                        slika=z.get("slika") or "", opis=z.get("opis") or skrati(cist),
                        html=Markup(html), slug=s, skica=bool(z.get("skica")), prevod=en, kategorija=z.get("kategorija") if z.get("kategorija") in ("Patike", "Odeća i dodaci", "Istraživanja", "Ishrana") else "", gost=z.get("gost") or "", trajanje=z.get("trajanje") or "", youtube=z.get("youtube") or "", spotify=z.get("spotify") or "",
                        plejer=plejer(z.get("youtube")) or plejer(z.get("spotify")), vrsta=vrsta, url=f"{vrsta}/{s}/", minuta=max(1, round(len(cist.split()) / 200))))
    return sorted(out, key=lambda b: b["datum"], reverse=True)

def grupisi(trke, en=False):
    out = []
    for t in trke:
        m = f"{MONTHS[t['datum'].month-1]} {t['datum'].year}" if en else f"{MESECI[t['datum'].month-1].capitalize()} {t['datum'].year}."
        deo = "Početak meseca" if t["datum"].day <= 10 else "Sredina meseca" if t["datum"].day <= 20 else "Kraj meseca"
        if not out or out[-1][0] != m: out.append((m, []))
        if not out[-1][1] or out[-1][1][-1][0] != deo: out[-1][1].append((deo, []))
        out[-1][1][-1][1].append(t)
    return out

def ics(trke, adresa):
    e = lambda s: re.sub(r"([,;\\])", r"\\\1", s)
    r = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//My Running People//Trke//SR", "X-WR-CALNAME:Kalendar trka"]
    for t in trke:
        r += ["BEGIN:VEVENT", f"UID:{t['slug']}@trke", f"DTSTAMP:{t['datum']:%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{t['datum']:%Y%m%d}",
              f"DTEND;VALUE=DATE:{t['kraj'] + timedelta(1):%Y%m%d}", f"SUMMARY:{e(t['naziv'])}{'' if t['potvrdjeno'] else ' (očekivan datum)'}",
              f"LOCATION:{e(t['grad'])}", f"URL:{adresa}/{t['url']}", "END:VEVENT"]
    return "\r\n".join(r + ["END:VCALENDAR", ""])

def adresa_puta(p, en):
    if not en: return p
    delovi = p.split("/"); delovi[0] = PUT_EN.get(delovi[0], delovi[0])
    return "en/" + "/".join(delovi)

def na_jeziku(t, cfg, en):
    """Trka sa nazivima, datumom i linkovima na traženom jeziku."""
    g = t["g"]
    t = dict(dict(napomena=None, start=None, vreme=None, link=None), **t)
    t = dict(t, l=linkovi(cfg, t, en), ime=t["naziv"], mesto=t["grad"], drz=g["drzava"], bib=f"{t['datum'].day}.{t['datum'].month}.")
    t["foto"] = g.get("foto")
    t["trazi"] = " ".join([t["naziv"], t.get("naziv_en") or "", t["grad"], g["en"], g.get("prikaz_en") or "", g["drzava"], DRZAVE_EN.get(g["drzava"], "")]).lower()
    if en:
        t.update(ime=t.get("naziv_en") or t["naziv"], mesto=g.get("prikaz_en") or g["en"], drz=DRZAVE_EN.get(g["drzava"], g["drzava"]), tekst=datum_tekst(t["datum"], t["kraj"], True), dan=DAYS[t["datum"].weekday()],
                 napomena=t.get("napomena_en"), distance=[x.replace(",", ".") for x in t["distance"]], bib=f"{t['datum'].day} {MONTHS[t['datum'].month-1][:3]}")
    return t

def tekst_na_jeziku(b, en):
    if not en: return dict(b, jezik="sr")
    b = dict(b, tekst=datum_tekst(b["datum"], b["datum"], True))
    return dict(b, jezik="en", **b["prevod"]) if b["prevod"] else dict(b, jezik="sr")

PAKETI = {"avion": "sa avionom", "autobus": "sa autobusom", "bez_prevoza": "bez prevoza", "osnovni": "osnovni paket"}
def ucitaj_putovanja(cfg, danas):
    x = yml("podaci/putovanja.yml")
    if not cfg.get("putovanja"): return dict(x, putovanja=[])
    svi = [dict(dict(rasprodato=False), **p) for p in x["putovanja"] if p["od"] > danas]
    return dict(x, putovanja=sorted(svi, key=lambda p: (p["rasprodato"], p["od"])))

def putovanje_na_jeziku(p, trke, gradovi, en):
    g = gradovi.get(p["grad"]) or dict(en=p["grad"], drzava="")
    return dict(p, mesto=(g.get("prikaz_en") or g["en"]) if en else p["grad"], drz=DRZAVE_EN.get(g["drzava"], g["drzava"]) if en else g["drzava"], foto=g.get("foto"), tekst=datum_tekst(p["od"], p["do"], en),
                dana=(p["do"] - p["od"]).days + 1, duz=[x.replace(",", ".") if en else x for x in p["distance"]], trka_strana=next((t["url"] for t in trke if t["grad"] == p["grad"] and t["datum"] <= p["dan_trke"] <= t["kraj"]), None))

def ucitaj_objave(cfg):
    if not cfg.get("objave"): return []
    out = []
    for x in js("podaci/objave.json"):
        t = re.sub(r"\s+", " ", re.sub(r"[#@]\w+", "", x["tekst"])).strip(" .@")
        out.append(dict(x, tekst=t[:80].rsplit(" ", 1)[0] + "…" if len(t) > 80 else t, link=x["link"] or cfg.get(x["mreza"]) or "", ime="TikTok" if x["mreza"] == "tiktok" else "Instagram"))
    # po tri sa svake mreže, da jedna ne istisne drugu
    izbor = [y for m in ("instagram", "tiktok") for y in [x for x in out if x["mreza"] == m and x["link"]][:3]]
    return sorted(izbor, key=lambda x: x["datum"], reverse=True)

def napravi(danas=None, pregled=None):
    danas = danas or date.today(); cfg = yml("podesavanja.yml"); cfg["adresa"] = cfg["adresa"].rstrip("/")
    sve_trke = ucitaj_trke(danas); stanje = js("podaci/stanje.json"); vesti = js("podaci/oprema.json"); sredi_vesti(vesti); recnik = yml("sabloni/en.yml")
    tekstovi = {v: ucitaj_tekstove(v, skice=bool(pregled)) for v in ("blog", "podkast", "oprema")}
    put = ucitaj_putovanja(cfg, danas); mreze = ucitaj_objave(cfg); gradovi = js("podaci/gradovi.json")
    env = Environment(loader=FileSystemLoader(K / "sabloni"), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True, undefined=StrictUndefined)
    env.filters["sl"] = slug
    env.globals.update(cfg=cfg, pregled=bool(pregled), osnova="gola.html" if pregled else "osnova.html", partneri=any((cfg.get("partneri") or {}).values()), vesti=vesti, tema_ime=TEME, agencija=put, paketi=PAKETI)
    strane, parovi, naz = {}, {}, cfg["naziv"]
    adr = (lambda p, en: "#" + (adresa_puta(p, en).strip("/").replace("/", "-") or "kalendar")) if pregled else (lambda p, en: "/" + adresa_puta(p, en))
    kljucevi = {j: set() for j in ("sr", "en")}
    for t in sve_trke: [kljucevi[j].add(t["url"]) for j in kljucevi]
    for v, lista in tekstovi.items():
        for b in lista: kljucevi["sr"].add(b["url"]); b["prevod"] and kljucevi["en"].add(b["url"])

    for en in (False, True):
        jez = "en" if en else "sr"
        def _(s, *a):
            s = recnik[s] if en else s                    # nedostaje prevod -> greška, da se ne objavi pola strane
            return s % a if a else s
        trke = [na_jeziku(t, cfg, en) for t in sve_trke]
        if pregled:
            for t in trke: t["foto"] = None
        gradovi_foto, istaknute = set(), []
        for t in trke:                                    # četiri sledeće veće trke, svaka iz drugog grada
            if t["foto"] and t["potvrdjeno"] and {"polu", "maraton"} & set(t["duz"]) and (t["datum"] - danas).days >= 10 and t["grad"] not in gradovi_foto and len(istaknute) < 4:
                gradovi_foto.add(t["grad"]); istaknute.append(t)
        fotke = sorted({t["mesto"]: t["foto"] for t in trke if t["foto"]}.items())
        T = {v: [tekst_na_jeziku(b, en) for b in lista] for v, lista in tekstovi.items()}
        for t in trke: t["blog"] = [b for b in T["podkast"] + T["blog"] if b["grad"] == t["grad"]]
        ub = lambda b: adr(b["url"], b["jezik"] == "en")   # tekst bez prevoda vodi na srpsku stranu
        env.globals.update(_=_, en=en, jez=jez, u=lambda p="": adr(p, en), ub=ub, osvezeno=datum_tekst(d(stanje["osvezeno"]), d(stanje["osvezeno"]), en) + ("" if not en else "."),
                           kratko=lambda x: x if len(x) < 10 else datum_tekst(d(x), d(x), en))
        def dodaj(p, sablon, naslov, opis, **k):
            ima = p.split("/")[0] in ("", "podkast", "blog", "oprema", "o-sajtu", "putovanja") and p.count("/") < 2 or p in kljucevi["sr" if en else "en"]
            drugi = p if ima else p.split("/")[0] + "/"
            put = adresa_puta(p, en)
            strane[put] = env.get_template(sablon).render(put=put, naslov=naslov, opis=opis, drugi=adr(drugi, not en), par=(adresa_puta(p, False), adresa_puta(p, True)) if ima else None, **{"b": None, "ld": None, **k})
        P = [putovanje_na_jeziku(p, trke, gradovi, en) for p in put["putovanja"]]
        for t in trke: t["ide"] = next((p for p in P if p["trka_strana"] == t["url"] and not p["rasprodato"]), None)
        zemlje = sorted({t["drz"] for t in trke if t["drz"]}, key=slug)
        god = trke[-1]["datum"].year if trke else danas.year
        dodaj("", "kalendar.html", f"{'Running calendar' if en else 'Kalendar trka'} {god} | {naz}", cfg["opis_en"] if en else cfg["opis"], putovanja=P, objave=[dict(x, kad=datum_tekst(d(x["datum"]), d(x["datum"]), en)) for x in mreze], grupe=grupisi(trke, en), istaknute=istaknute, trke=trke, zemlje=zemlje, tekstovi=T, ocekuju=[dict(naziv=en and o.get("naziv_en") or o["naziv"], grad=en and js_grad(o["grad"]) or o["grad"], mesec=o["mesec_en"] if en else o["mesec"]) for o in yml("podaci/ocekuju-se.yml")])
        for t in trke:
            ld = {"@context": "https://schema.org", "@type": "SportsEvent", "name": t["ime"], "startDate": str(t["datum"]), "endDate": str(t["kraj"]), "sport": "Running",
                  "location": {"@type": "Place", "name": t.get("start") or t["mesto"], "address": {"@type": "PostalAddress", "addressLocality": t["mesto"], "addressCountry": t["g"]["kod"].upper()}}, "url": t.get("link") or f"{cfg['adresa']}/{adresa_puta(t['url'], en)}"}
            blizu = sorted((x for x in trke if x is not t and x["drz"] == t["drz"]), key=lambda x: abs((x["datum"] - t["datum"]).days))[:3]
            dodaj(t["url"], "trka.html", f"{t['ime']}: {'date, where to stay and things to do' if en else 'datum, smeštaj i šta obići u okolini'} | {naz}",
                  f"{t['ime']}, {t['mesto']}, {t['tekst']}{'. Entry, places to stay, transport, food and sights.' if en else ' Prijava, smeštaj, prevoz, gde jesti i šta obići.'}",
                  t=t, blizu=blizu, ld=Markup(json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")) if t["potvrdjeno"] else None)
        dodaj("blog/", "blog.html", f"Blog | {naz}", _("Iskustva trkača: kakva je trka, gde odsesti i šta bi sledeći put uradili drugačije."), lista=T["blog"])
        dodaj("podkast/", "podkast.html", f"{_('Podkast')} | {naz}", _("Razgovori sa trkačima o trkama, treninzima i putovanjima."), lista=T["podkast"])
        if P: dodaj("putovanja/", "putovanja.html", f"{_('Putovanja na trke')} | {naz}", _("Organizovana putovanja na trke: datumi, cene i link ka agenciji."), lista=P)
        dodaj("oprema/", "oprema.html", f"{_('Oprema i istraživanja')} | {naz}", _("Novi modeli, testovi i nauka o trčanju i ishrani."), lista=T["oprema"])
        for v, sab in (("blog", "clanak.html"), ("oprema", "clanak.html"), ("podkast", "epizoda.html")):
            for b in T[v]:
                if en and b["jezik"] != "en": continue
                dodaj(b["url"], sab, f"{b['naslov']} | {naz}", b["opis"], b=b, trke=[t for t in trke if b["grad"] and t["grad"] == b["grad"]][:3])
        dodaj("o-sajtu/", "o-sajtu.html", f"{_('O sajtu')} | {naz}", _("%s skuplja trke na jedno mesto i uz svaku dodaje ono što ti treba za put.", naz), fotke=fotke)
        if not en: dodaj("404", "404.html", "Strana nije nađena", ""); nema = strane.pop("404")

    if pregled:
        css, skr = (K / "static/stil.css").read_text("utf-8"), (K / "static/sajt.js").read_text("utf-8")
        ids = [(p.strip("/").replace("/", "-") or "kalendar", "en" if p.startswith("en/") else "sr-Latn", Markup(h)) for p, h in strane.items()]
        Path(pregled).write_text(env.get_template("pregled.html").render(css=Markup(css), skripta=Markup(skr), strane=ids), "utf-8")
        return sve_trke, strane
    dist = K / "dist"; shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(K / "static", dist)
    if (K / "sadrzaj/slike").exists(): shutil.copytree(K / "sadrzaj/slike", dist / "slike")
    if (K / "podaci/slike").exists(): shutil.copytree(K / "podaci/slike", dist / "gradovi")
    for put, html in strane.items():
        f = dist / put / "index.html"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html, "utf-8")
    (dist / "404.html").write_text(nema, "utf-8")
    for t in sve_trke: (dist / t["url"] / "trka.ics").write_text(ics([t], cfg["adresa"]), "utf-8", newline="")
    (dist / "kalendar.ics").write_text(ics(sve_trke, cfg["adresa"]), "utf-8", newline="")
    (dist / "gradovi.json").write_text(json.dumps({slug(t["grad"]): dict(en=t["g"]["en"], drzava=DRZAVE_EN.get(t["g"]["drzava"], t["g"]["drzava"]), lat=t["g"].get("lat"), lon=t["g"].get("lon")) for t in sve_trke}, ensure_ascii=False), "utf-8")
    (dist / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{cfg['adresa']}/{p}</loc></url>" for p in strane) + "</urlset>", "utf-8")
    (dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {cfg['adresa']}/sitemap.xml\n", "utf-8")
    print(f"Gotovo: {len(sve_trke)} trka, {sum(map(len, tekstovi.values()))} tekstova i epizoda, {len(strane)} strana na dva jezika u dist/")
    return sve_trke, strane

TEME = {"patike": "Patike", "odeca": "Odeća i dodaci", "satovi": "Satovi i tehnika", "ishrana": "Ishrana", "trening": "Trening i zdravlje", "price": "Priče i trke"}
def sredi_vesti(v):
    for k in ("vesti", "oprema", "ishrana", "povrede"):
        v[k] = [dict(dict(opis="", tema="price", datum=""), **x) for x in v.get(k) or []]
    for x in v["vesti"]: x["tema"] = x["tema"] if x["tema"] in TEME else "price"
    v["teme"] = [(k, n) for k, n in TEME.items() if any(x["tema"] == k for x in v["vesti"])]

def js_grad(ime):
    g = js("podaci/gradovi.json").get(ime, {}); return g.get("prikaz_en") or g.get("en") or ime

if __name__ == "__main__":
    napravi(pregled=sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--pregled" else None)

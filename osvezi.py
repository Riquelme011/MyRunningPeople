"""Noćno osvežavanje: čita izvore, dopunjava gradove i znamenitosti, proverava linkove.
Ako izvor zakaže, stari podaci ostaju, a upozorenje ide u podaci/stanje.json."""
import json, os, re, sys, time, unicodedata
from html import unescape
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser
import drzave, kartice, requests, yaml
from bs4 import BeautifulSoup

P = Path(__file__).parent / "podaci"
CFG = yaml.safe_load((P.parent / "podesavanja.yml").read_text("utf-8"))
UA = f"TrkeKalendar/1.0 (+{CFG['adresa']})"
S = requests.Session(); S.headers["User-Agent"] = UA
DATUM = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})\.?(?:\s+(\d{1,2}:\d{2}))?")
ISPRAVKE = {"Petrovac": "Petrovac na Mlavi"}
upozorenja = []

def ucitaj(ime): return json.loads((P / ime).read_text("utf-8"))
def sacuvaj(ime, x): (P / ime).write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8")

def preuzmi(url):
    koren = urljoin(url, "/robots.txt")
    r = S.get(koren, timeout=30)
    if r.ok:
        rp = RobotFileParser(); rp.parse(r.text.splitlines())
        if not rp.can_fetch(UA, url): raise RuntimeError("robots.txt ne dozvoljava preuzimanje")
    r = S.get(url, timeout=30); r.raise_for_status()
    r.encoding = "utf-8"
    return r.text

def runtrace(html, osnova="https://runtrace.net/"):
    """Ne oslanja se na CSS klase: traži datum, pa najmanji blok oko njega koji ima link trke."""
    soup, trke = BeautifulSoup(html, "html.parser"), {}
    for t in soup.find_all(string=DATUM):
        blok = t.parent
        while blok and not [a for a in blok.find_all("a", href=True) if re.fullmatch(r"/[\w-]+(/reg)?", a["href"])]:
            blok = blok.parent
        if not blok or len(DATUM.findall(blok.get_text(" "))) != 1: continue
        putanje = [a["href"] for a in blok.find_all("a", href=True) if re.fullmatch(r"/[\w-]+(/reg)?", a["href"])]
        redovi = [x.strip() for x in blok.stripped_strings]
        i = next(i for i, x in enumerate(redovi) if DATUM.search(x))
        ime = next((x for x in reversed(redovi[:i]) if re.search(r"\w{2}", x)), None)
        grad = next((x for x in redovi[i + 1:] if re.search(r"[^\W\d_]{2}", x)), None)
        d, m, g, vreme = DATUM.search(redovi[i]).groups()
        if not ime or not grad: continue
        sifra = putanje[0].strip("/").split("/")[0]
        prijava = f"/{sifra}/reg"
        trke[sifra] = dict(naziv=ime, datum=str(date(int(g), int(m), int(d))), vreme=vreme or "",
                           grad=ISPRAVKE.get(grad, grad), izvor="RunTrace", id="runtrace:" + sifra,
                           link=urljoin(osnova, prijava if prijava in putanje else "/" + sifra))
    return list(trke.values())

def runtrace_duzine(html):
    """Dužine iz padajućeg spiska staza na strani trke („BBKT 12K“, „5 km“). Tabela učesnika se preskače."""
    soup, dist = BeautifulSoup(html, "html.parser"), set()
    for x in soup(["table", "script", "style", "title"]): x.decompose()
    for x in soup.stripped_strings:
        if len(x) > 40 or re.search(r"štafet|relay|deca|dečj|kids|hod|šetnj|walk", x, re.I): continue
        if re.search(r"polu-?maraton|half", x, re.I): dist.add(21.1); continue
        for k in re.findall(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{1,3})?)\s*(?:km|k)\b", x, re.I):
            if 1 <= float(k.replace(",", ".")) <= 250: dist.add(round(float(k.replace(",", ".")), 1))
    return [f"{k:g} km".replace(".", ",") for k in sorted({42.2 if 42 < k < 42.3 else 21.1 if 21 < k < 21.3 else k for k in dist})]

def sa_duzinama(nove, stare, strana):
    """Strana trke otvara se samo dok dužine nisu poznate, najviše 25 za noć."""
    poznate = {t["id"]: t.get("distance") for t in stare}; n = 0
    for t in nove:
        t["distance"] = poznate.get(t["id"]) or []
        if t["distance"] or n >= 25: continue
        n += 1
        try: t["distance"] = runtrace_duzine(strana(re.sub(r"/reg$", "", t["link"])))
        except Exception as e: print("runtrace", t["id"], e)
    return nove

NIJE_TRCANJE = re.compile(r"hyrox|hybrid|granfondo|bicikl|triat|tour de|plivan|duatlon|\bmtb\b", re.I)
def utrka(html, poznate, detalji, danas, osnova="https://www.utrka.com/"):
    """Tabela trka na utrka.com. Mesto i dužine su na strani trke, pa se nova trka otvara samo jednom."""
    out = []
    for red in BeautifulSoup(html, "html.parser").find_all("tr"):
        a = [(x["href"], x.get_text(" ", strip=True)) for x in red.find_all("a", href=re.compile(r"/utrke/[\w-]+/\d{4}/?$"))]
        dat = next((DATUM.search(t) for _, t in a if DATUM.search(t)), None)
        ime = next((t for _, t in a if not DATUM.search(t) and t not in ("Detalji", "Rezultati")), None)
        if not dat or not ime or NIJE_TRCANJE.search(ime): continue
        d, m, g, _ = dat.groups(); dan = str(date(int(g), int(m), int(d)))
        if dan < danas: continue
        put = a[0][0]; sifra = "utrka:" + put.split("/utrke/")[1].split("/")[0]
        t = dict(naziv=ime.rstrip("."), datum=dan, izvor="Utrka.com", id=sifra, link=urljoin(osnova, put))
        stara = poznate.get(sifra)
        if stara and stara["datum"] == dan and not ULICA.search(stara["grad"]): t.update({k: stara.get(k) or "" for k in ("grad", "vreme")}, distance=stara.get("distance") or [])
        else:
            try: t.update(utrka_detalji(detalji(t["link"].rstrip("/") + "/info/")))
            except Exception as e: print("utrka", sifra, e); continue
        if t.get("grad"): out.append(t)
    return out

ULICA = re.compile(r"^(ul\.|ulica|trg|šetalište|avenija|\d)|\d+\w?$", re.I)
def mesto_iz(tekst):
    """„Zagreb, ispred biblioteke“ -> Zagreb; „ul. Neka 5, 49210 Zabok“ -> Zabok."""
    delovi = [re.sub(r"^\d{5}\s+", "", x.strip()) for x in tekst.split(",")]
    return next((x for x in delovi if x and not ULICA.search(x)), "")

def utrka_detalji(html):
    r = [x.strip() for x in BeautifulSoup(html, "html.parser").stripped_strings]
    nadji = lambda ime: next((i for i, x in enumerate(r) if x.lower().startswith(ime)), None)
    v, m, u = nadji("vrijeme održavanja"), nadji("mjesto"), nadji("vrste utrka")
    if m is None: raise ValueError("nema mesta na strani trke")
    sat = DATUM.search(r[v + 1]) if v is not None else None
    dist = []
    for x in (r[u + 1:u + 12] if u is not None else []):
        if len(x) > 45: break
        k = re.search(r"(\d+(?:[.,]\d+)?)\s*km\b", x, re.I)
        if re.search(r"štafet|relay", x, re.I): continue
        if re.search(r"polumaraton", x, re.I): dist.append(21.1)
        elif re.fullmatch(r"maraton.*", x, re.I): dist.append(42.2)
        elif k: dist.append(round(float(k[1].replace(",", ".")), 1))
    f = lambda k: f"{k:g} km".replace(".", ",")
    return dict(grad=mesto_iz(r[m + 1]), vreme=(sat and sat[4]) or "", distance=[f(k) for k in sorted(set(dist))])

def ical(tekst, izvor):
    tekst, out = re.sub(r"\r?\n[ \t]", "", tekst), []
    for blok in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", tekst, re.S):
        p = {k: v.strip() for k, v in re.findall(r"^([A-Z-]+)[^:\n]*:(.*)$", blok, re.M)}
        d = re.match(r"(\d{4})(\d\d)(\d\d)", p.get("DTSTART", ""))
        if not d or not p.get("SUMMARY") or not p.get("LOCATION"): continue
        cist = lambda s: re.sub(r"\\([,;\\])", r"\1", s)
        out.append(dict(naziv=cist(p["SUMMARY"]), datum="-".join(d.groups()), vreme="",
                        grad=cist(p["LOCATION"]).split(",")[0].strip(), izvor=izvor["naziv"],
                        id=f"{izvor['naziv']}:{p.get('UID', p['SUMMARY'])}", link=p.get("URL", "")))
    return out

def spoji(stare, nove, naziv, danas):
    """Nove zamenjuju stare iz istog izvora; ako trka nestane iz izvora, uklanja se."""
    return [t for t in stare if t["izvor"] != naziv or t["datum"] < danas] + \
           [t for t in nove if t["datum"] >= danas]

def osvezi_izvor(naziv, fn, trke, danas):
    ranije = sum(t["izvor"] == naziv and t["datum"] >= danas for t in trke)
    try:
        nove = fn(); buduce = [t for t in nove if t["datum"] >= danas]
        if ranije >= 4 and len(buduce) < ranije / 2:
            raise RuntimeError(f"našao samo {len(buduce)} trka, a ranije ih je bilo {ranije}")
        if not nove: raise RuntimeError("nije našao nijednu trku")
        return spoji(trke, nove, naziv, danas), len(buduce)
    except Exception as e:
        upozorenja.append(f"{naziv}: {e}. Zadržani su stari podaci.")
        return trke, ranije

DRZAVE = {"rs": "Srbija", "hr": "Hrvatska", "si": "Slovenija", "ba": "Bosna i Hercegovina", "me": "Crna Gora", "mk": "Severna Makedonija"}
STRANE = {"al": "Albanija", "at": "Austrija", "bg": "Bugarska", "ch": "Švajcarska", "cz": "Češka", "de": "Nemačka", "es": "Španija", "fr": "Francuska", "gb": "Velika Britanija", "gr": "Grčka",
    "hu": "Mađarska", "it": "Italija", "pl": "Poljska", "pt": "Portugal", "ro": "Rumunija", "sk": "Slovačka", "tr": "Turska"} | drzave.IMENA
def cist_naziv(s):
    """Iz naziva skida zagradu sa datumom ili stanjem prijava: „X 2027 (8–10 Jan; entries closed)“ postaje „X 2027“."""
    n = re.sub(r"\s*\((?=[^)]*(?:\d|entr|regist|prijav|closed|open))[^)]*\)", "", s, flags=re.I).strip()
    return n if len(n) >= 4 else s
def prijavljene(x, gradovi):
    """Trke koje su prijavili organizatori, a vlasnik ih je odobrio na /upravljanje/."""
    f = lambda k: f"{k:g} km".replace(".", ","); po = {goli(g): g for g in gradovi}; out = []
    for t in x["trke"]:
        out.append(dict(naziv=cist_naziv(t["naziv"]), datum=str(date.fromisoformat(t["datum"])), vreme=t.get("vreme") or "", grad=po.get(goli(t["grad"]), t["grad"]), drzava=t["drzava"], izvor="Prijava organizatora",
                        id="prijava:" + t["id"], link=t["link"] if re.match(r"https?://", t["link"]) else "", distance=[f(k) for k in t["duzine"]], vrsta=t["vrsta"], start=t.get("start") or "", **({"za": t["za"]} if t.get("za") else {})))
    return out
goli = lambda s: unicodedata.normalize("NFKD", s.lower().replace("đ", "dj")).encode("ascii", "ignore").decode().strip()

def geokodiraj(grad, kod=None):
    r = S.get("https://nominatim.openstreetmap.org/search", timeout=30, params=dict(
        q=grad, format="jsonv2", limit=1, addressdetails=1, countrycodes=kod or ",".join(DRZAVE), **{"accept-language": "en" if kod in STRANE else "sr-Latn"}))
    r.raise_for_status(); time.sleep(1.2)
    if not r.json(): return None
    x = r.json()[0]; k = x["address"]["country_code"]
    return dict(en=x.get("name") or grad if k in STRANE else grad, drzava=(DRZAVE | STRANE)[k], kod=k, lat=round(float(x["lat"]), 4), lon=round(float(x["lon"]), 4), znamenitosti=[])

def citljivo(s):
    """Sva slova su latinična, pa naziv može da pročita svako."""
    return all(not c.isalpha() or unicodedata.name(c, "").startswith(("LATIN", "MODIFIER", "FEMININE", "MASCULINE")) for c in s)

def znamenitosti(g):
    """Najpoznatija mesta oko grada iz OpenStreetMap-a; što više prevoda imena, to je mesto poznatije."""
    o = f"(around:12000,{g['lat']},{g['lon']})"
    q = f'[out:json][timeout:60];(nwr["tourism"~"^(attraction|museum|viewpoint)$"]["wikidata"]["name"]{o};nwr["historic"~"^(castle|monastery|monument|fort|archaeological_site)$"]["wikidata"]["name"]{o};);out tags center 200;'
    r = S.post("https://overpass-api.de/api/interpreter", data={"data": q}, timeout=90)
    r.raise_for_status(); time.sleep(3)
    vidjeno, out = set(), []
    for e in sorted(r.json()["elements"], key=lambda e: -sum(k.startswith("name:") for k in e["tags"])):
        t = e["tags"]; en = next((x for x in (t.get("name:en"), t.get("int_name"), t["name"], kartice.latinicom(t["name"])) if x and citljivo(x)), None)
        ime = next((x for x in (t.get("name:sr-Latn"), kartice.latinicom(t.get("name:sr", "")), t["name"], kartice.latinicom(t["name"]), en) if x and citljivo(x)), None)
        if t["wikidata"] in vidjeno or not ime: continue        # ime samo na hindu, kineskom, arapskom i sl. ne prikazujemo
        vidjeno.add(t["wikidata"]); out.append({"naziv": ime, "naziv_en": en or ime, "osm": f"{e['type']}/{e['id']}"})
    return out[:6]

NIJE_OPREMA = re.compile(r"\b(bike|bicycle|saddle|cycling|cyclist|tour de france|e-bike|triathlon|swim\w*|roadtrailride|podcast|giveaway|deals?|sale|% off|coupon|cyber monday|black friday|gift guide|transgender|eligibility|doping|dopers?|hockey|drones?|boxing day|glp-1|weight|arrest\w*|murder\w*|dies|dead|death)\b", re.I)
TEME = [   # prva tema koja se prepozna u naslovu ili oznakama
    ("satovi", r"garmin|coros|suunto|polar\b|apple watch|smartwatch|sports?watch\w*|\bwatch(es)?\b(?!:)|gps|strava|whoop|headphones?|earbuds|headlamp|heart rate|wearable|treadmill|\bapp\b"),
    ("odeca", r"\bvests?\b|jackets?|socks?|toesocks|shorts\b|tights|apparel|\bpacks?\b|gloves|\bhats?\b|\bcaps?\b|sunglasses|\bbras?\b|\bbelts?\b|poles|shirts?|clothing|layers?"),
    ("ishrana", r"(nutrition|(?<!-)\bgels?\b(?!-)|carbs?\b|carbohydrate\w*|hydrat\w*|fuel\w*|protein|caffeine|coffee|diet\w*|\beat(ing)?\b|foods?|creatine|supplement\w*|electrolyte\w*|sodium|breakfast|ketone\w*|iron\b|beet\w*)"),
    ("patike", r"shoes?|sneakers?|spikes|midsole|supershoes?|footwear|(nike|adidas|asics|hoka|saucony|brooks|puma|mizuno|altra|topo|salomon|new balance|on cloud\w*|kiprun|la sportiva|merrell|under armour).*(review|preview|test|launch|release)|multi tester"),
    ("trening", r"training|workouts?|injur\w*|recover\w*|\bpac(e|ing)\b|stretch\w*|strength|mileage|taper\w*|\bsleep|how to|tips|vo2|threshold|\bzone 2|physio\w*|beginners?|coach\w*|intervals?|\bknees?\b|achilles|plan\b"),
]
def tema(naslov, oznake=""):
    for ime, uzorak in TEME:
        if re.search(uzorak, naslov, re.I): return ime
    return "patike" if re.search(r"shoe|footwear", oznake, re.I) or re.search(r"\breview: \d+ comparisons|nimbus|kayano|daily trainer|^(?!.*\b(film|book|race|movie|(year|season|week) in review|\d{4} review)\b).*\breview(:|$)", naslov, re.I) else "price"

def kratko(html, najvise=150):
    """Najava od najviše 150 znakova; ceo tekst se čita kod autora."""
    t = BeautifulSoup(unescape(html or ""), "html.parser")
    for x in t(["script", "style", "figure", "table", "h1", "h2", "h3"]): x.decompose()
    t = re.sub(r"\s+", " ", t.get_text(" ")).strip()
    t = re.sub(r"\s*(The post .* appeared first on .*|\[…\]|\[\.\.\.\]|Read more.*|Continue reading.*)$", "", t, flags=re.I)
    if len(t) < 40 or re.match(r"(article by|by [A-Z]|this (article|post) (contains|may)|disclos|photo|image|multi.?tester review by)", t, re.I): return ""
    if len(t) <= najvise: return t
    return t[:najvise].rsplit(" ", 1)[0].rstrip(" ,.;:–-") + "…"

def rss(xml, izvor, danas, koliko=8):
    """Iz RSS-a uzima naslov, link, datum i kratku najavu. Ceo tekst i slike se ne preuzimaju."""
    out = []
    for i in ET.fromstring(xml.encode("utf-8") if isinstance(xml, str) else xml).iter("item"):
        n, l, p = ((i.findtext(k) or "").strip() for k in ("title", "link", "pubDate"))
        n = BeautifulSoup(unescape(n), "html.parser").get_text().strip()
        if not n or not re.match(r"https?://", l) or NIJE_OPREMA.search(n): continue
        dan = parsedate_to_datetime(p).date() if p else danas
        if (danas - dan).days > 120 or dan > danas + timedelta(1): continue
        oznake = " ".join((c.text or "") for c in i.findall("category"))
        out.append(dict(naslov=n, link=l, datum=str(dan), izvor=izvor, tema=tema(n, oznake), opis=kratko(i.findtext("description"))))
    return out[:koliko]

PUBMED = {
    "oprema": '("running shoes"[ti] OR "running shoe"[ti] OR "running footwear"[ti] OR "footwear technology"[ti])',
    "ishrana": '(marathon*[ti] OR runners[ti] OR "endurance athletes"[ti] OR "distance running"[ti]) AND (nutrition*[ti] OR carbohydrate*[ti] OR hydration[ti] OR caffeine[ti] OR protein[ti] OR supplement*[ti] OR fueling[ti] OR diet*[ti])',
    "povrede": '(runners[ti] OR running[ti] OR marathon*[ti]) AND (injur*[ti] OR "training load"[ti] OR overuse[ti] OR recovery[ti] OR "strength training"[ti])',
}
def pubmed(upit, koliko=6):
    osn = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"; z = dict(db="pubmed", retmode="json", tool="trke-kalendar", **({"email": CFG["email"]} if CFG.get("email") else {}))
    r = S.get(osn + "esearch.fcgi", timeout=30, params=dict(z, term=upit, sort="pub_date", retmax=koliko)); r.raise_for_status(); time.sleep(1)
    ids = r.json()["esearchresult"]["idlist"]
    if not ids: raise RuntimeError("PubMed nije vratio rezultate")
    r = S.get(osn + "esummary.fcgi", timeout=30, params=dict(z, id=",".join(ids))); r.raise_for_status(); time.sleep(1)
    return radovi(r.json()["result"])
def radovi(rez):
    out = []
    for i in rez["uids"]:
        if re.match(r"(correct|corrig|errat|retract)", rez[i]["title"], re.I): continue
        x = rez[i]; g = re.match(r"\d{4}", x.get("sortpubdate") or x.get("pubdate") or "")
        out.append(dict(naslov=BeautifulSoup(unescape(x["title"]), "html.parser").get_text().rstrip("."), link=f"https://pubmed.ncbi.nlm.nih.gov/{i}/", datum=g[0] if g else "", izvor=x.get("fulljournalname") or "PubMed"))
    return out

def starije_vesti(pre, sad, danas):
    """Za stranu „Još vesti“: ono što je ispalo sa Opreme. Priče i trke ostaju 30 dana, a testiranja i saveti godinu dana."""
    tu = {v["link"] for v in sad}; out = {v["link"]: v for v in reversed(pre) if v["link"] not in tu and not NIJE_OPREMA.search(v["naslov"])
        and (danas - date.fromisoformat(v["datum"])).days <= (30 if v.get("tema", "price") == "price" else 365)}
    return sorted(out.values(), key=lambda v: v["datum"], reverse=True)

def osvezi_opremu(danas):
    stanje = ucitaj("oprema.json"); vesti = []; pre = stanje["vesti"] + (stanje.get("starije") or [])
    for iz in CFG["izvori"].get("vesti") or []:
        try:
            nove = rss(preuzmi(iz["url"]), iz["naziv"], danas)
            if not nove: raise RuntimeError("nema novih naslova")
        except Exception as e:
            nove = [dict(v, tema=v.get("tema") or tema(v["naslov"])) for v in stanje["vesti"] if v["izvor"] == iz["naziv"] and not NIJE_OPREMA.search(v["naslov"])]
            print("oprema", iz["naziv"], e)
            if not nove or max(v["datum"] for v in nove) < str(danas - timedelta(10)): upozorenja.append(f"Oprema, {iz['naziv']}: {e}. Nema novih naslova duže vreme.")
        vesti += nove
    stanje["vesti"] = sorted({v["link"]: v for v in vesti}.values(), key=lambda v: v["datum"], reverse=True)
    stanje["starije"] = starije_vesti(pre, stanje["vesti"], danas)
    if CFG["izvori"].get("pubmed"):
        for k, upit in PUBMED.items():
            try: stanje[k] = pubmed(upit)
            except Exception as e: upozorenja.append(f"PubMed, {k}: {e}. Zadržani su stari radovi.")
    sacuvaj("oprema.json", stanje)

def slike_gradova(gradovi, imena, najvise=90):
    """Glavna fotografija članka na engleskoj Vikipediji, samo slobodne licence, uz autora. Ako je na članku o gradu grb, mapa ili kolaž, proba redom foto_clanci, pa znamenitosti."""
    from io import BytesIO
    from PIL import Image, ImageOps
    (P / "slike").mkdir(exist_ok=True); nove = 0
    api = lambda host, **p: S.get(f"https://{host}/w/api.php", timeout=30, params=dict(p, action="query", format="json", formatversion=2, redirects=1)).json()["query"]["pages"][0]
    for ime in imena:
        g = gradovi.get(ime)
        if not g or g.get("foto") or g.get("foto_provera", "") > (date.today() - timedelta(days=60)).isoformat() or nove >= najvise: continue
        nove += 1; g["foto_provera"] = date.today().isoformat()
        for clanak in dict.fromkeys([g.get("foto_clanak") or g["en"], g["en"], *g.get("foto_clanci", []), *[z["naziv_en"] for z in g["znamenitosti"][:4] if z.get("naziv_en") and not re.fullmatch(r"(?i)(town|city) hall|.{0,12}", z["naziv_en"])]]):
            try:
                time.sleep(1); fajl = api("en.wikipedia.org", titles=clanak, prop="pageimages", piprop="name", pilicense="free").get("pageimage")
                if not fajl or not re.search(r"\.jpe?g$", fajl, re.I): continue
                i = api("commons.wikimedia.org", titles="File:" + fajl, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1280)["imageinfo"][0]; m = i["extmetadata"]
                lic = m.get("LicenseShortName", {}).get("value", "")
                if not re.match(r"(CC BY|CC0|Public domain)", lic, re.I) or "NC" in lic or i["width"] < i["height"] * 1.15: continue
                r = S.get(i["thumburl"], timeout=60); r.raise_for_status()
                sl = ImageOps.exif_transpose(Image.open(BytesIO(r.content))).convert("RGB"); sl.thumbnail((1200, 900))
                put = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", ime.lower().replace("đ", "dj")).encode("ascii", "ignore").decode()).strip("-") + ".webp"
                sl.save(P / "slike" / put, quality=74, method=5)
                autor = BeautifulSoup(m.get("Artist", {}).get("value", ""), "html.parser").get_text(" ").strip()
                g["foto"] = dict(fajl=put, autor=re.sub(r"\s+", " ", autor)[:70] or "Wikimedia Commons", licenca=lic, licenca_url=m.get("LicenseUrl", {}).get("value", ""), izvor=i["descriptionurl"], w=sl.width, h=sl.height)
                break
            except Exception as e: print("foto", ime, clanak, repr(e)[:120])

def objave(cvorovi):
    """Javni deo poslatih objava: mreža, datum, tekst, link i sličica."""
    out = []
    for n in cvorovi:
        a = next((a for a in n.get("assets") or [] if a.get("thumbnail")), None)
        if n["channelService"] not in ("instagram", "tiktok") or not n.get("sentAt") or not a: continue
        veza = n.get("externalLink") or (a["source"] if "tiktok.com/@" in a.get("source", "") else "")
        if "/stories/" in veza: continue          # story nestaje posle 24 sata
        out.append(dict(mreza=n["channelService"], datum=n["sentAt"][:10], tekst=n.get("text") or "", link=veza.split("?")[0], slika=a["thumbnail"]))
    return sorted(out, key=lambda x: x["datum"], reverse=True)[:20]

def osvezi_objave():
    kljuc = os.environ.get("BUFFER_KLJUC")
    if not kljuc: return
    upit = """query($o: OrganizationId!) { posts(first: 40, input: {organizationId: $o, filter: {status: [sent]}, sort: [{field: createdAt, direction: desc}]}) {
      edges { node { text sentAt channelService externalLink assets { source thumbnail } } } } }"""
    try:
        r = requests.post("https://api.buffer.com", timeout=30, headers={"Authorization": f"Bearer {kljuc}"}, json=dict(query=upit, variables={"o": CFG["buffer_organizacija"]}))
        if r.status_code in (401, 403): raise RuntimeError("ključ ne važi ili je istekao")
        r.raise_for_status(); x = r.json()
        if x.get("errors"): raise RuntimeError(x["errors"][0].get("message", "greška")[:120])
        nove = objave(e["node"] for e in x["data"]["posts"]["edges"])
        if nove: sacuvaj("objave.json", nove)
    except Exception as e: upozorenja.append(f"Buffer: {e}. Na sajtu ostaju ranije objave.")

# ---------- vreme: prosek za deset godina i prognoza
def petodnevni(par):
    """Dnevne vrednosti za više godina -> 73 petodnevna proseka [maks, min, % dana sa kišom], sa prozorom od 11 dana."""
    zbir = [[0, 0, 0, 0] for _ in range(366)]
    for dan, mx in par["T2M_MAX"].items():
        mn, ki = par["T2M_MIN"].get(dan, -999), par["PRECTOTCORR"].get(dan, -999)
        if min(mx, mn, ki) < -900: continue
        z = zbir[date(int(dan[:4]), int(dan[4:6]), int(dan[6:])).timetuple().tm_yday - 1]
        z[0] += mx; z[1] += mn; z[2] += ki >= 1; z[3] += 1
    out = []
    for i in range(73):
        k = [zbir[(i * 5 + 2 + j) % 365] for j in range(-5, 6)]; n = sum(x[3] for x in k)
        if n < 50: raise RuntimeError("premalo podataka")
        out.append([round(sum(x[0] for x in k) / n), round(sum(x[1] for x in k) / n), round(100 * sum(x[2] for x in k) / n)])
    return out

def raspon(k): return sum(x[0] - x[1] for x in k) / len(k)
def power(lat, lon, visina):
    """Petodnevni proseci za tačku, svedeni na visinu grada (6,5 stepeni na 1000 m)."""
    god = date.today().year - 1; time.sleep(1.5)
    r = S.get("https://power.larc.nasa.gov/api/temporal/daily/point", timeout=120, params=dict(parameters="T2M_MAX,T2M_MIN,PRECTOTCORR", community="RE", longitude=round(lon, 2), latitude=round(lat, 2), start=f"{god-9}0101", end=f"{god}1231", format="JSON"))
    r.raise_for_status(); x = r.json(); razlika = (x["geometry"]["coordinates"][2] - visina) * .0065 if visina is not None else 0
    return [[round(m + razlika), round(n + razlika), k] for m, n, k in petodnevni(x["properties"]["parameter"])]
def spoji_obalu(more, kopno):
    """Ćelija nad morem ima premali dnevni raspon; prosek sa najbližom kopnenom je bliži gradu na obali."""
    kopno = [k for k in kopno if raspon(k) >= 6]
    if not kopno: return None
    k = max(kopno, key=raspon); return [[round((a[i] + b[i]) / 2) for i in range(3)] for a, b in zip(more, k)]

def klima(gradovi, imena, najvise=70):
    vreme = ucitaj("vreme.json"); nove = 0
    for ime in imena:
        g = gradovi.get(ime)
        if not g or ime in vreme["klima"] or nove >= najvise: continue
        nove += 1
        try:
            if "visina" not in g:
                r = S.get("https://api.met.no/weatherapi/locationforecast/2.0/compact", timeout=30, params=dict(lat=round(g["lat"], 3), lon=round(g["lon"], 3))); r.raise_for_status(); g["visina"] = round(r.json()["geometry"]["coordinates"][2])
            k = power(g["lat"], g["lon"], g["visina"])
            if raspon(k) < 4.6: k = spoji_obalu(k, [power(g["lat"] + a, g["lon"] + b, g["visina"]) for a, b in ((.5, 0), (-.5, 0), (0, .625), (0, -.625))])
            vreme["klima"][ime] = k          # None: nema pouzdanog podatka, pa se ne prikazuje
        except Exception as e: print("klima", ime, repr(e)[:120])
    sacuvaj("vreme.json", vreme)

def dan_prognoze(niz, dan, lon):
    """Iz MET Norway prognoze: maks, min i padavine između 6 i 18 h po mesnom (sunčevom) vremenu."""
    t, kisa = [], 0
    for x in niz:
        kad = datetime.fromisoformat(x["time"].replace("Z", "+00:00")) + timedelta(hours=round(lon / 15))
        if str(kad.date()) != dan or not 6 <= kad.hour < 18: continue
        d = x["data"]; t.append(d["instant"]["details"]["air_temperature"])
        if "next_1_hours" in d: kisa += d["next_1_hours"]["details"].get("precipitation_amount", 0)
        elif "next_6_hours" in d: kisa += d["next_6_hours"]["details"].get("precipitation_amount", 0)
    return dict(maks=round(max(t)), min=round(min(t)), kisa=round(kisa, 1)) if len(t) >= 2 else None

def prognoza(gradovi, trke, danas):
    vreme = ucitaj("vreme.json"); vreme["prognoza"] = {}; kraj = (date.fromisoformat(danas) + timedelta(8)).isoformat(); nizovi = {}
    for t in trke:
        dan = str(t["datum"]); g = gradovi.get(t["grad"])
        if not g or not danas <= dan <= kraj: continue
        try:
            if t["grad"] not in nizovi:
                r = S.get("https://api.met.no/weatherapi/locationforecast/2.0/compact", timeout=30, params=dict(lat=round(g["lat"], 3), lon=round(g["lon"], 3)))
                r.raise_for_status(); nizovi[t["grad"]] = r.json()["properties"]["timeseries"]; time.sleep(1)
            p = dan_prognoze(nizovi[t["grad"]], dan, g["lon"])
            if p: vreme["prognoza"][f"{t['grad']}|{dan}"] = dict(p, od=danas)
        except Exception as e: print("prognoza", t["grad"], repr(e)[:120])
    sacuvaj("vreme.json", vreme)

# ---------- vodiči kroz gradove: Vikipedija i Wikimedia Commons
CIR = dict(zip("абвгдђежзијклмнопрстћуфхцчшАБВГДЂЕЖЗИЈКЛМНОПРСТЋУФХЦЧШ", "abvgdđežzijklmnoprstćufhcčšABVGDĐEŽZIJKLMNOPRSTĆUFHCČŠ")) | {"љ": "lj", "њ": "nj", "џ": "dž", "Љ": "Lj", "Њ": "Nj", "Џ": "Dž"}
latinica = lambda s: "".join(CIR.get(c, c) for c in s)
SKRACENICE = re.compile(r"(?:^|[\s(])(?:\d{1,4}|[A-Za-zČĆŽŠĐ]|lat|nem|mađ|rum|ital|it|fr|franc|engl|šp|grč|tur|tal|sv|tzv|npr|god|st|br|dr|km|oko|cca|c|ca|U\.S|e\.g|St|Mt)$")
def cist_opis(t, najvise=400):
    """Prve cele rečenice uvoda, bez zagrada (izgovor, prevodi) i rečenica o popisu."""
    t = re.sub(r"\s+", " ", t or "").strip()
    while True:
        n = re.sub(r"\s*[(\[][^()\[\]]*[)\]]", "", t)
        if n == t: break
        t = n
    t = re.sub(r"\s+([,.;])", r"\1", t); recenice, od = [], 0
    for m in re.finditer(r"[.!?](?=\s+[A-ZČĆŽŠĐÀ-Ý]|$)", t):
        if m.start() < len(t) - 1 and SKRACENICE.search(t[od:m.start()]): continue
        recenice.append(t[od:m.end()].strip()); od = m.end()
    out = ""
    for r in recenice:
        if re.search(r"[()\[\]]", r) or re.match(r"(Prema|Po) .{0,25}(popis|podaci|rezultat|procen)", r) or (out and re.search(r"stanovni|naseljenost|population|inhabitants|populous", r)): continue
        if len(out) + len(r) > najvise: break
        out = f"{out} {r}".strip()
    return out if len(out) >= 40 else ""

def viki(jezik, **p):
    time.sleep(.7); r = S.get(f"https://{jezik}/w/api.php", timeout=30, params=dict(p, action="query", format="json", formatversion=2, redirects=1)); r.raise_for_status()
    return r.json()["query"]["pages"][0]
def km_izmedju(a, b, c, d):
    from math import radians, sin, cos, asin, sqrt
    a, b, c, d = map(radians, (a, b, c, d)); return 12742 * asin(sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2))

def opisi(gradovi, imena, najvise=80):
    granica = (date.today() - timedelta(days=90)).isoformat(); nove = 0
    for ime in imena:
        g = gradovi.get(ime)
        if not g or g.get("opis_provera", "") > granica or nove >= najvise: continue
        nove += 1
        try:
            x = viki("en.wikipedia.org", titles=g.get("opis_clanak") or g["en"], prop="extracts|langlinks|coordinates", exintro=1, explaintext=1, lllang="sr")
            k = (x.get("coordinates") or [None])[0]; g["opis_provera"] = date.today().isoformat()
            if not k or km_izmedju(k["lat"], k["lon"], g["lat"], g["lon"]) > 40: continue      # isto ime, drugo mesto
            novi = {}; en = cist_opis(x.get("extract"))
            if en: novi["en"] = dict(tekst=en, izvor="https://en.wikipedia.org/wiki/" + x["title"].replace(" ", "_"))
            if x.get("langlinks"):
                ns = x["langlinks"][0]["title"]; y = viki("sr.wikipedia.org", titles=ns, prop="extracts", exintro=1, explaintext=1); sr = cist_opis(latinica(y.get("extract") or ""))
                if sr: novi["sr"] = dict(tekst=sr, izvor="https://sr.wikipedia.org/wiki/" + ns.replace(" ", "_"))
            if novi: g["opis"] = novi
            else: g.pop("opis", None)
        except Exception as e: print("opis", ime, repr(e)[:120])

def slike_znamenitosti(gradovi, imena, najvise=130):
    from io import BytesIO
    from PIL import Image, ImageOps
    (P / "slike/znam").mkdir(parents=True, exist_ok=True); granica = (date.today() - timedelta(days=90)).isoformat(); nove = 0
    for ime in imena:
        g = gradovi.get(ime)
        for z in (g or {}).get("znamenitosti", []):
            if z.get("foto") or z.get("foto_provera", "") > granica or nove >= najvise: continue
            nove += 1
            try:
                x = viki("en.wikipedia.org", titles=z.get("naziv_en") or z["naziv"], prop="pageimages|coordinates", piprop="name", pilicense="free")
                z["foto_provera"] = date.today().isoformat(); k = (x.get("coordinates") or [None])[0]; fajl = x.get("pageimage")
                if not k or not fajl or km_izmedju(k["lat"], k["lon"], g["lat"], g["lon"]) > 40 or not re.search(r"\.jpe?g$", fajl, re.I): continue
                i = viki("commons.wikimedia.org", titles="File:" + fajl, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=640)["imageinfo"][0]; m = i["extmetadata"]; lic = m.get("LicenseShortName", {}).get("value", "")
                if not re.match(r"(CC BY|CC0|Public domain)", lic, re.I) or "NC" in lic: continue
                r = S.get(i["thumburl"], timeout=60); r.raise_for_status()
                put = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", f"{ime} {z['naziv']}".lower().replace("đ", "dj")).encode("ascii", "ignore").decode()).strip("-")[:70] + ".webp"
                ImageOps.fit(ImageOps.exif_transpose(Image.open(BytesIO(r.content))).convert("RGB"), (480, 320)).save(P / "slike/znam" / put, quality=72, method=5)
                autor = re.sub(r"\s+", " ", BeautifulSoup(m.get("Artist", {}).get("value", ""), "html.parser").get_text(" ")).strip()
                z["foto"] = dict(fajl="znam/" + put, autor=autor[:60] or "Wikimedia Commons", licenca=lic, licenca_url=m.get("LicenseUrl", {}).get("value", ""), izvor=i["descriptionurl"])
            except Exception as e: print("znamenitost", ime, z["naziv"], repr(e)[:120])

def male_slike():
    from PIL import Image, ImageOps
    (P / "slike/male").mkdir(parents=True, exist_ok=True)
    for f in (P / "slike").glob("*.webp"):
        if not (P / "slike/male" / f.name).exists(): ImageOps.fit(Image.open(f).convert("RGB"), (240, 192)).save(P / "slike/male" / f.name, quality=70, method=5)

def main():
    danas = date.today().isoformat(); trke = ucitaj("automatski.json"); brojevi = {}
    def detalji(url): time.sleep(2); return preuzmi(url)
    if CFG["izvori"].get("runtrace"):
        trke, brojevi["RunTrace"] = osvezi_izvor("RunTrace", lambda: sa_duzinama([t for t in runtrace(preuzmi("https://runtrace.net/")) if t["datum"] >= danas], trke, detalji), trke, danas)
    if CFG["izvori"].get("utrka"):
        poznate = {t["id"]: t for t in trke}
        trke, brojevi["Utrka.com"] = osvezi_izvor("Utrka.com", lambda: utrka(preuzmi("https://www.utrka.com/"), poznate, detalji, danas), trke, danas)
    for iz in CFG["izvori"].get("ical") or []:
        trke, brojevi[iz["naziv"]] = osvezi_izvor(iz["naziv"], lambda iz=iz: ical(preuzmi(iz["url"]), iz), trke, danas)
    try:
        r = S.get(CFG["adresa"].rstrip("/") + "/api/odobrene", timeout=30); r.raise_for_status(); x = r.json()
        nove = prijavljene(x, ucitaj("gradovi.json")); trke = spoji(trke, nove, "Prijava organizatora", danas)
        if x["ceka"]: upozorenja.append(f"Broj prijavljenih trka koje čekaju tvoje odobrenje: {x['ceka']}. Otvori {CFG['adresa']}/upravljanje/.")
    except Exception as e: upozorenja.append(f"Prijavljene trke: {e}. Zadržane su ranije odobrene.")
    try:
        r = S.get(CFG["adresa"].rstrip("/") + "/api/dopune", timeout=30); r.raise_for_status(); x = r.json()
        sacuvaj("dopune.json", {o["id"]: {k: o[k] for k in ("duzine", "vreme", "start", "link", "datum", "skloni") if o.get(k)} for o in x["dopune"]})
        if x["ceka"]: upozorenja.append(f"Broj dopuna za trke koje čekaju tvoje odobrenje: {x['ceka']}. Otvori {CFG['adresa']}/upravljanje/.")
    except Exception as e: upozorenja.append(f"Dopune za trke: {e}. Zadržane su ranije odobrene.")
    try:
        r = S.get(CFG["adresa"].rstrip("/") + "/api/price", timeout=30); r.raise_for_status()
        if r.json()["ceka"]: upozorenja.append(f"Broj priča koje čekaju tvoje odobrenje: {r.json()['ceka']}. Otvori {CFG['adresa']}/upravljanje/.")
    except Exception as e: upozorenja.append(f"Priče trkača: {e}.")
    try:
        r = S.get(CFG["adresa"].rstrip("/") + "/api/ekipe", timeout=30); r.raise_for_status()
        if r.json()["ceka"]: upozorenja.append(f"Broj ekipa koje čekaju tvoje odobrenje: {r.json()['ceka']}. Otvori {CFG['adresa']}/upravljanje/.")
    except Exception as e: upozorenja.append(f"Ekipe: {e}.")
    try:
        r = S.get(CFG["adresa"].rstrip("/") + "/api/mejl-stanje", timeout=30); r.raise_for_status()
        if r.json()["greska"]: upozorenja.append(f"Nedeljni mejl nije poslat kako treba. Razlog piše na {CFG['adresa']}/upravljanje/.")
    except Exception as e: upozorenja.append(f"Nedeljni mejl: {e}.")
    osvezi_opremu(date.today()); osvezi_objave()
    for a in yaml.safe_load((P / "putovanja.yml").read_text("utf-8"))["agencije"] if CFG.get("putovanja") else []:
        if (date.today() - a["procitano"]).days > 21 and any(str(x["od"]) > danas for x in a["putovanja"]):
            upozorenja.append(f"Putovanja, {a['agencija']}: cene i slobodna mesta nisu provereni od {a['procitano']:%d.%m.%Y}. Pogledaj {a['sajt']} i ispravi podaci/putovanja.yml.")
    granica = (date.today() - timedelta(days=370)).isoformat()      # održane trke ostaju godinu dana, zbog strane „Prošle trke“
    trke = sorted((t for t in trke if t["datum"] >= granica), key=lambda t: (t["datum"], t["naziv"]))
    sacuvaj("automatski.json", trke)

    gradovi = ucitaj("gradovi.json"); rucne = yaml.safe_load((P / "trke.yml").read_text("utf-8")) or []
    drz = {t["grad"]: t["drzava"] for t in trke + rucne if t.get("drzava")}
    prva = {}                                            # prvo gradovi čija je trka najbliža
    for t in trke + rucne:
        k = str(t.get("kraj", t["datum"])); k = k if k >= danas else "9999"; prva[t["grad"]] = min(k, prva.get(t["grad"], "9999"))
    rok, padova = time.monotonic() + 15 * 60, 0          # karta ume da bude spora: najviše 15 minuta, ostalo sledeće noći
    for ime in sorted(prva, key=lambda i: (prva[i], i)):
        try:
            if ime not in gradovi:
                g = geokodiraj(ime, drz.get(ime))
                if not g: upozorenja.append(f"Grad „{ime}“ nije nađen na mapi; dodaj ga u podaci/gradovi.json."); continue
                gradovi[ime] = g
            g = gradovi[ime]
            star = g.get("osm_provera", "")
            if not g["znamenitosti"] and time.monotonic() < rok and padova < 5 and star < (date.today() - timedelta(days=30)).isoformat():
                padova += 1; g["znamenitosti"] = znamenitosti(g); g["osm_provera"] = danas; padova = 0
        except Exception as e:
            print("grad", ime, e)          # pokušaće ponovo sledeće noći
    imena = sorted({t["grad"] for t in trke + rucne if str(t.get("kraj", t["datum"])) >= danas})
    if CFG["izvori"].get("vreme"): klima(gradovi, imena); prognoza(gradovi, trke + rucne, danas)
    if CFG["izvori"].get("fotografije"): slike_gradova(gradovi, imena); slike_znamenitosti(gradovi, imena); male_slike()
    if CFG["izvori"].get("opisi"): opisi(gradovi, imena)
    sacuvaj("gradovi.json", gradovi)
    # fotografije mesta iz sekcije Gde trčati (polje "mesto" je naslov članka na Vikipediji)
    mesta = ucitaj("mesta.json") if (P / "mesta.json").exists() else {}
    for f in (P.parent / "sadrzaj/gde-trcati").glob("*.md"):
        z = yaml.safe_load(f.read_text("utf-8").split("\n---", 1)[0].removeprefix("---")) or {}
        if z.get("mesto"): mesta.setdefault(z["mesto"], dict(en=z["mesto"]))
    if CFG["izvori"].get("fotografije"): slike_gradova(mesta, sorted(mesta))
    sacuvaj("mesta.json", mesta)

    if date.today().weekday() == 0 or "--linkovi" in sys.argv:      # ponedeljkom
        for t in rucne:
            if str(t.get("kraj", t["datum"])) < danas or not t.get("link"): continue
            try:
                if "aims-worldrunning" in t["link"]: time.sleep(1)
                if S.get(t["link"], timeout=30).status_code in (404, 410): upozorenja.append(f"Link ne radi: {t['naziv']} ({t['link']})")
            except requests.ConnectionError: upozorenja.append(f"Sajt se ne otvara: {t['naziv']} ({t['link']})")
            except requests.RequestException: pass
    upisani = {t.get("za") for t in trke}
    for t in rucne:
        if t.get("potvrdjeno") is False and t["naziv"] not in upisani and str(t["datum"]) <= (date.today() + timedelta(days=120)).isoformat() and str(t["datum"]) >= danas:
            upozorenja.append(f"Datum još nije potvrđen, a trka je blizu: {t['naziv']}")
    sacuvaj("stanje.json", {"osvezeno": danas, "izvori": brojevi, "upozorenja": upozorenja})
    print("\n".join(upozorenja) or "Sve je u redu.", brojevi)

if __name__ == "__main__": main()

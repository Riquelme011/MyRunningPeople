"""Pravi ceo sajt u folder dist/.   python sajt.py
   --pregled <fajl>  pravi jednu HTML stranu za brz pregled."""
import hashlib, os, json, math, re, shutil, sys, unicodedata
from itertools import zip_longest
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import quote, urlencode
import markdown, nh3, yaml
import drzave, ideje, iskustva, kartice, mejl
import podeli
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup

K = Path(__file__).parent
MESECI = "januar februar mart april maj jun jul avgust septembar oktobar novembar decembar".split()
GEN = "januara februara marta aprila maja juna jula avgusta septembra oktobra novembra decembra".split()
MONTHS = "January February March April May June July August September October November December".split()
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DRZAVE_EN = {"Srbija": "Serbia", "Hrvatska": "Croatia", "Slovenija": "Slovenia", "Bosna i Hercegovina": "Bosnia and Herzegovina", "Crna Gora": "Montenegro", "Severna Makedonija": "North Macedonia",
    "Portugal": "Portugal", "Italija": "Italy", "Češka": "Czechia", "Nemačka": "Germany", "Austrija": "Austria", "Velika Britanija": "United Kingdom", "Španija": "Spain", "Danska": "Denmark", "Norveška": "Norway",
    "Švajcarska": "Switzerland", "Mađarska": "Hungary", "Turska": "Turkey", "Grčka": "Greece", "Rumunija": "Romania", "Bugarska": "Bulgaria", "Slovačka": "Slovakia", "Francuska": "France", "Japan": "Japan", "Malta": "Malta", "Poljska": "Poland", "Letonija": "Latvia", "Brazil": "Brazil", "SAD": "USA", "Albanija": "Albania", "Australija": "Australia", "Južna Afrika": "South Africa"} | drzave.ENGLESKI
PUT_EN = {"trka": "race", "blog": "blog", "podkast": "podcast", "oprema": "gear", "jos-vesti": "more-news", "o-sajtu": "about", "putovanja": "trips", "gde-trcati": "where-to-run", "trke": "races", "grad": "city", "destinacije": "destinations", "moja-sezona": "my-season", "prijava": "newsletter", "odjava": "unsubscribe", "privatnost": "privacy", "kalkulator": "pace-calculator", "prijavi-trku": "submit-race", "napisi-pricu": "write-a-story", "ideje": "ideas", "ekipe": "run-crews", "prijavi-ekipu": "submit-a-crew", "prosle-trke": "past-races", "40-za-40": "40-for-40", "gde-sam-trcao": "where-i-have-run", "podeli": "share", "moja-prica": "my-story", "dodaj-na-telefon": "add-to-phone", "lagano-a-jako": "light-but-strong"}
DRZAVE_PRIJAVA = dict(rs="Srbija", hr="Hrvatska", si="Slovenija", ba="Bosna i Hercegovina", me="Crna Gora", mk="Severna Makedonija", al="Albanija", at="Austrija", bg="Bugarska", ch="Švajcarska", cz="Češka", de="Nemačka",
    es="Španija", fr="Francuska", gb="Velika Britanija", gr="Grčka", hu="Mađarska", it="Italija", pl="Poljska", pt="Portugal", ro="Rumunija", sk="Slovačka", tr="Turska") | drzave.IMENA
PUT_CEO = {}      # srpski put -> engleski put, za strane koje sajt sam pravi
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

def ucitaj_trke(danas, prosle=None):
    """Buduće trke. Ako je data lista „prosle“, u nju idu održane trke iz poslednjih godinu dana."""
    trke, auto = yml("podaci/trke.yml"), js("podaci/automatski.json")
    for t in trke + auto: t["datum"] = d(t["datum"])
    for a in [a for a in auto if a.get("za")]:      # vlasnik je na /upravljanje/ upisao datum za trku koja ga čeka
        r = next((t for t in trke if t["naziv"] == a["za"] and t.get("potvrdjeno") is False and abs((t["datum"] - a["datum"]).days) < 200), None)
        o = next((o for o in yml("podaci/ocekuju-se.yml") if o["naziv"] == a["za"]), {})
        if r: r.update({k: a[k] for k in ("vreme", "start", "distance", "link") if a.get(k)}, datum=a["datum"], kraj=a["datum"] + (d(r.get("kraj", r["datum"])) - r["datum"]), potvrdjeno=True); r.setdefault("prijave", []).append(a.get("id") or ""); auto.remove(a)
        elif o.get("naziv_en") and a["naziv"] == o["naziv"]: a["naziv_en"] = o["naziv_en"]
    for a in sorted(auto, key=lambda a: a["izvor"] == "Prijava organizatora"):      # prijavljena trka ustupa mesto istoj iz drugog izvora
        r = next((t for t in trke if (t.get("id") is None or a["izvor"] == "Prijava organizatora") and ista(t, a)), None)
        (r or a).setdefault("prijave", []).append(a.get("id") or "")
        if r: r.setdefault("vreme", a.get("vreme")); r.setdefault("izvor", a["izvor"]); continue
        trke.append(a)
    gradovi, zauzeto, out, dopune = js("podaci/gradovi.json"), set(), [], js("podaci/dopune.json"); dodaci = yml("podaci/dodaci.yml") or {}
    for t in sorted(trke, key=lambda t: (t["datum"], t["naziv"])):
        t["kraj"] = d(t.get("kraj", t["datum"]))
        if t["kraj"] < danas and (prosle is None or (danas - t["kraj"]).days > 370): continue
        g = gradovi.get(t["grad"]) or dict(en=t["grad"], drzava=(drzave.IMENA | DRZAVE_PRIJAVA).get(t.get("drzava"), ""), kod=t.get("drzava") or "", znamenitosti=[])
        ime = t["naziv"]; s = slug(ime)
        if str(t["datum"].year) not in s: s += f"-{t['datum'].year}"
        while s in zauzeto: s += "-2"
        zauzeto.add(s)
        x = dodaci.pop(s, None) or {}
        if x.get("duzine"): t["distance"] = x["duzine"]
        t.update({k: x[k] for k in ("vreme", "start", "start_en", "napomena", "napomena_en", "link") if x.get(k)}, visina=x.get("visina") or {}, rasprodato=x.get("rasprodato") or [], cene=x.get("cene"))
        dop = dopune.get(s) or {}                       # podaci koje je vlasnik odobrio na /upravljanje/
        if dop.get("skloni"): continue
        if x.get("naziv"): t["naziv"] = x["naziv"]         # samo ispravka pisanja, adresa ostaje ista
        if dop.get("datum"): n = d(dop["datum"]); t["kraj"] += n - t["datum"]; t.update(datum=n, potvrdjeno=True)
        if dop.get("duzine"): t["distance"] = [f"{k:g} km".replace(".", ",") for k in dop["duzine"]]
        if dop.get("start"): t.pop("start_en", None)
        t.update({k: dop[k] for k in ("vreme", "start", "link") if dop.get(k)})
        dist = t.get("distance") or []
        if not dist and "polumaraton" in s: dist = ["21,1 km"]
        vrsta = t.get("vrsta") or ("trail" if re.search(r"tr[ae]i?j?l|sky|ultra|planin", s) else "ulica")
        t.update(slug=s, g=g, distance=dist, duz=duzine(dist), vrsta=vrsta, potvrdjeno=t.get("potvrdjeno", True),
                 tekst=datum_tekst(t["datum"], t["kraj"]), dan=DANI[t["datum"].weekday()], url=f"trka/{s}/")
        (out if t["kraj"] >= danas else prosle).append(t)
    if prosle: prosle.sort(key=lambda t: (t["datum"], t["naziv"]), reverse=True)
    for k in dodaci:
        if not re.search(r"-(\d{4})$", k) or int(k[-4:]) >= danas.year and k not in {slug(t["naziv"]) for t in trke}: print("dodaci.yml: nema buduće trke sa ključem", k)
    return sorted(out, key=lambda t: (t["datum"], t["naziv"]))

def cena_trke(t, danas, en):
    """Cene prijave po periodima: šta važi danas, kad poskupljuje i na koliko."""
    c = t.get("cene")
    if not c: return None
    zarez = lambda k: k.replace(",", ".") if en else k
    novac = lambda n: (f"{c['valuta']}{n}" if en and c["valuta"] == "€" else f"{n} {c['valuta']}")
    kratak = lambda x: f"{x.day} {MONTHS[x.month-1]}" if en else f"{x.day}. {GEN[x.month-1]}"
    redovi = []
    for i, p in enumerate(c["periodi"]):
        if p.get("do") and p["do"] < danas: continue
        redovi.append(dict(do=p.get("do"), sada=not redovi and (not p.get("od") or p["od"] <= danas), od=kratak(p["od"]) if p.get("od") else "", tekst=kratak(p["do"]) if p.get("do") else "", cene=[(zarez(k), novac(v)) for k, v in p.items() if k not in ("do", "od")]))
    if not redovi: return None
    s = redovi[0]; dalje = s["sada"] and len(redovi) > 1 and s["do"]
    return dict(redovi=redovi, duzine=[k for k, _ in s["cene"]], rok=kratak(s["do"] + timedelta(1)) if dalje else "", rok_datum=str(s["do"] + timedelta(1)) if dalje else "", dana=(s["do"] - danas).days + 1 if dalje else None, izvor=c["izvor"], provereno=datum_tekst(c["provereno"], c["provereno"], en))

# kako se grad piše kod kuće, da ga nađe i onaj ko u pretragu ukuca Napoli ili Monza
DOMACA = {"Rim": "Roma", "Napulj": "Napoli", "Torino": "Turin", "Venecija": "Venezia", "Firenca": "Firenze Florence", "Bolonja": "Bologna", "Monca": "Monza", "Breša": "Brescia", "Đenova": "Genova Genoa", "Trst": "Trieste", "Luka": "Lucca",
          "Jezolo": "Jesolo", "Trevizo": "Treviso", "Piza": "Pisa", "Komo": "Como", "Katanija": "Catania", "Ređo Emilija": "Reggio Emilia", "Ravena": "Ravenna", "Udine": "Udine", "Kortina d’Ampeco": "Cortina", "Milano": "Milan",
          "Beč": "Wien", "Prag": "Praha", "Minhen": "München", "Keln": "Köln", "Varšava": "Warszawa", "Lisabon": "Lisboa", "Solun": "Thessaloniki", "Atina": "Athina", "Kopenhagen": "København", "Bukurešt": "București", "Valensija": "Valencia", "Barselona": "Barcelona", "Sevilja": "Sevilla", "Ženeva": "Genève", "Cirih": "Zürich",
          "Mursija": "Murcia", "Kasteljon": "Castellon Castelló", "Toremolinos": "Torremolinos", "Saragosa": "Zaragoza", "San Sebastijan": "Donostia San Sebastian", "Elče": "Elche Elx", "Almerija": "Almeria", "Đirona": "Girona Gerona", "Santjago de Kompostela": "Santiago de Compostela",
          "Vitorija": "Vitoria Gasteiz", "Palma": "Mallorca Majorka", "Magaluf": "Mallorca", "Granoljers": "Granollers", "Hanja": "Chania Crete Krit", "Iraklion": "Heraklion Crete Krit", "Krf": "Corfu Kerkyra", "Janjina": "Ioannina", "Patra": "Patras", "Rodos": "Rhodes Rhodos", "Aja Napa": "Agia Napa", "Valeta": "Valletta"}

def ceka_datum(danas, jos=()):
    """Trke bez objavljenog datuma. Trka nestaje sa spiska kad joj vlasnik upiše datum ili kad prođe očekivani mesec."""
    upisane = {t.get("za") for t in js("podaci/automatski.json")}
    return sorted((o for o in yml("podaci/ocekuju-se.yml") + list(jos) if o["naziv"] not in upisane and d(o["do"]) >= danas), key=lambda o: o["do"])

def kandidati(trke, danas):
    """Trke kojima fali potvrda (podaci/kandidati.yml). Red nestaje kad vlasnik doda trku, kad se ona pojavi u kalendaru ili kad prođe rok."""
    ima = {t.get("za") for t in js("podaci/automatski.json")} | {t["naziv"] for t in trke}; out = []
    for o in yml("podaci/kandidati.yml"):
        if o["naziv"] in ima or d(o.get("do") or o["datum"]) < danas: continue
        out.append(dict(naziv=o["naziv"], trazi=o.get("trazi") or "", grad=o["grad"], drzava=o["drzava"], datum=str(o.get("datum") or ""), vrsta=o.get("vrsta") or "ulica", link="",
                        kad=f"jedan izvor kaže {datum_tekst(o['datum'], o['datum'])}" if o.get("datum") else f"očekuje se {o['ocekuje']}", red=str(o.get("do") or o["datum"]),
                        duzine="21,1" if "polumaraton" in o["naziv"].lower() else "42,2" if "maraton" in o["naziv"].lower() else ""))
    return out

def cekamo_json(trke, danas, jos=()):
    """Spisak za stranu /upravljanje/, da datum može da se upiše jednim klikom."""
    g = js("podaci/gradovi.json"); km = lambda n: "21,1" if "polumaraton" in n.lower() else "42,2" if "maraton" in n.lower() else ""
    return [dict(naziv=o["naziv"], grad=o["grad"], drzava=o.get("drzava") or g.get(o["grad"], {}).get("kod", ""), kad="očekuje se " + o["mesec"], red=str(o["do"]), duzine=km(o["naziv"]), vrsta="ulica", link="") for o in ceka_datum(danas, jos)] + \
           [dict(naziv=t["naziv"], grad=t["grad"], drzava=t["g"]["kod"], kad=f"za sada piše {t['tekst']}", datum=str(t["datum"]), red=str(t["datum"]), duzine=" / ".join(x.replace(" km", "") for x in t["distance"]), vrsta=t["vrsta"], link=t.get("link") or "") for t in trke if not t["potvrdjeno"]] + kandidati(trke, danas)

def partner(cfg, vrsta, url):
    sab = (cfg.get("partneri") or {}).get(vrsta) or ""
    return dict(url=sab.replace("{url_kodiran}", quote(url, safe="")).replace("{url}", url) if sab else url, placen=bool(sab))

# gradovi iz kojih posetilac bira polazak: naziv, engleski naziv, zemlja, širina, dužina, vremenska zona po kojoj static/alati.js pogađa početni grad
POLASCI = [
    ("Beograd", "Belgrade", "rs", 44.8176, 20.4569, "Europe/Belgrade"), ("Novi Sad", "Novi Sad", "rs", 45.2551, 19.8452, ""), ("Niš", "Niš", "rs", 43.3209, 21.8958, ""), ("Kragujevac", "Kragujevac", "rs", 44.0128, 20.9114, ""),
    ("Zagreb", "Zagreb", "hr", 45.8131, 15.9775, "Europe/Zagreb"), ("Split", "Split", "hr", 43.5081, 16.4402, ""), ("Ljubljana", "Ljubljana", "si", 46.0514, 14.506, "Europe/Ljubljana"), ("Sarajevo", "Sarajevo", "ba", 43.8563, 18.4131, "Europe/Sarajevo"),
    ("Banja Luka", "Banja Luka", "ba", 44.7721, 17.1918, ""), ("Podgorica", "Podgorica", "me", 42.4304, 19.2594, "Europe/Podgorica"), ("Skoplje", "Skopje", "mk", 41.9965, 21.4314, "Europe/Skopje"),
]
POLASCI_EVROPA = [
    ("Amsterdam", "Amsterdam", "nl", 52.3676, 4.9041, "Europe/Amsterdam"), ("Atina", "Athens", "gr", 37.9838, 23.7275, "Europe/Athens"), ("Barselona", "Barcelona", "es", 41.3874, 2.1686, ""), ("Bazel", "Basel", "ch", 47.5596, 7.5886, ""),
    ("Beč", "Vienna", "at", 48.2082, 16.3738, "Europe/Vienna"), ("Berlin", "Berlin", "de", 52.52, 13.405, "Europe/Berlin"), ("Bratislava", "Bratislava", "sk", 48.1486, 17.1077, "Europe/Bratislava"), ("Brisel", "Brussels", "be", 50.8503, 4.3517, "Europe/Brussels"),
    ("Budimpešta", "Budapest", "hu", 47.4979, 19.0402, "Europe/Budapest"), ("Bukurešt", "Bucharest", "ro", 44.4268, 26.1025, "Europe/Bucharest"), ("Cirih", "Zurich", "ch", 47.3769, 8.5417, "Europe/Zurich"), ("Dablin", "Dublin", "ie", 53.3498, -6.2603, "Europe/Dublin"),
    ("Dizeldorf", "Düsseldorf", "de", 51.2277, 6.7735, ""), ("Frankfurt", "Frankfurt", "de", 50.1109, 8.6821, ""), ("Geteborg", "Gothenburg", "se", 57.7089, 11.9746, ""), ("Grac", "Graz", "at", 47.0707, 15.4395, ""),
    ("Hamburg", "Hamburg", "de", 53.5511, 9.9937, ""), ("Helsinki", "Helsinki", "fi", 60.1699, 24.9384, "Europe/Helsinki"), ("Istanbul", "Istanbul", "tr", 41.0082, 28.9784, "Europe/Istanbul"), ("Kijev", "Kyiv", "ua", 50.4501, 30.5234, "Europe/Kyiv"),
    ("Kopenhagen", "Copenhagen", "dk", 55.6761, 12.5683, "Europe/Copenhagen"), ("Krakov", "Krakow", "pl", 50.0647, 19.945, ""), ("Larnaka", "Larnaca", "cy", 34.9003, 33.6232, "Asia/Nicosia"), ("Linc", "Linz", "at", 48.3069, 14.2858, ""),
    ("Lion", "Lyon", "fr", 45.764, 4.8357, ""), ("Lisabon", "Lisbon", "pt", 38.7223, -9.1393, "Europe/Lisbon"), ("London", "London", "gb", 51.5074, -0.1278, "Europe/London"), ("Luksemburg", "Luxembourg", "lu", 49.6116, 6.1319, "Europe/Luxembourg"),
    ("Madrid", "Madrid", "es", 40.4168, -3.7038, "Europe/Madrid"), ("Malme", "Malmö", "se", 55.605, 13.0038, ""), ("Mančester", "Manchester", "gb", 53.4808, -2.2426, ""), ("Milano", "Milan", "it", 45.4642, 9.19, ""),
    ("Minhen", "Munich", "de", 48.1351, 11.582, ""), ("Moskva", "Moscow", "ru", 55.7558, 37.6173, "Europe/Moscow"), ("Oslo", "Oslo", "no", 59.9139, 10.7522, "Europe/Oslo"), ("Pariz", "Paris", "fr", 48.8566, 2.3522, "Europe/Paris"),
    ("Prag", "Prague", "cz", 50.0755, 14.4378, "Europe/Prague"), ("Riga", "Riga", "lv", 56.9496, 24.1052, "Europe/Riga"), ("Rim", "Rome", "it", 41.9028, 12.4964, "Europe/Rome"), ("Salcburg", "Salzburg", "at", 47.8095, 13.055, ""),
    ("Sofija", "Sofia", "bg", 42.6977, 23.3219, "Europe/Sofia"), ("Solun", "Thessaloniki", "gr", 40.6401, 22.9444, ""), ("Stokholm", "Stockholm", "se", 59.3293, 18.0686, "Europe/Stockholm"), ("Štutgart", "Stuttgart", "de", 48.7758, 9.1829, ""),
    ("Talin", "Tallinn", "ee", 59.437, 24.7536, "Europe/Tallinn"), ("Temišvar", "Timisoara", "ro", 45.7489, 21.2087, ""), ("Tirana", "Tirana", "al", 41.3275, 19.8187, "Europe/Tirane"), ("Valeta", "Malta", "mt", 35.8989, 14.5146, "Europe/Malta"),
    ("Varšava", "Warsaw", "pl", 52.2297, 21.0122, "Europe/Warsaw"), ("Vilnjus", "Vilnius", "lt", 54.6872, 25.2797, "Europe/Vilnius"), ("Ženeva", "Geneva", "ch", 46.2044, 6.1432, ""),
]
POLASCI_SVET = [
    ("Buenos Ajres", "Buenos Aires", "ar", -34.6037, -58.3816, "America/Argentina/Buenos_Aires"), ("Čikago", "Chicago", "us", 41.8781, -87.6298, "America/Chicago"), ("Delhi", "Delhi", "in", 28.6139, 77.209, "Asia/Kolkata"), ("Doha", "Doha", "qa", 25.2854, 51.531, "Asia/Qatar"),
    ("Dubai", "Dubai", "ae", 25.2048, 55.2708, "Asia/Dubai"), ("Hongkong", "Hong Kong", "hk", 22.3193, 114.1694, "Asia/Hong_Kong"), ("Johanesburg", "Johannesburg", "za", -26.2041, 28.0473, "Africa/Johannesburg"), ("Kejptaun", "Cape Town", "za", -33.9249, 18.4241, ""),
    ("Los Anđeles", "Los Angeles", "us", 34.0522, -118.2437, "America/Los_Angeles"), ("Majami", "Miami", "us", 25.7617, -80.1918, ""), ("Melburn", "Melbourne", "au", -37.8136, 144.9631, "Australia/Melbourne"), ("Njujork", "New York", "us", 40.7128, -74.006, "America/New_York"),
    ("Sao Paulo", "São Paulo", "br", -23.5505, -46.6333, "America/Sao_Paulo"), ("Sidnej", "Sydney", "au", -33.8688, 151.2093, "Australia/Sydney"), ("Singapur", "Singapore", "sg", 1.3521, 103.8198, "Asia/Singapore"), ("Tel Aviv", "Tel Aviv", "il", 32.0853, 34.7818, "Asia/Jerusalem"),
    ("Tokio", "Tokyo", "jp", 35.6762, 139.6503, "Asia/Tokyo"), ("Toronto", "Toronto", "ca", 43.6532, -79.3832, "America/Toronto"), ("Vankuver", "Vancouver", "ca", 49.2827, -123.1207, "America/Vancouver"),
]
VINJETA, PUTARINA = {"si", "hu", "at", "ch", "ro", "bg", "cz", "sk"}, {"rs", "hr", "ba", "mk", "it", "fr", "gr"}
SAMO_AVION, OSTRVA = set(drzave.SVET) | {"am", "mt", "cy", "ru", "fo"}, {"gb", "ie", "is"}      # prvo: samo avionom; drugo: može i kolima, ali je avion prvi

def razdaljina(a, b, c, e):
    a, b, c, e = map(math.radians, (a, b, c, e)); h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((e - b) / 2) ** 2
    return round(12742 * math.asin(math.sqrt(h)))

def put_dani(t):
    """Dan pre i dan posle trke, osim kad je put duži (polja put_od i put_do)."""
    return d(t["put_od"]) if t.get("put_od") else t["datum"] - timedelta(1), d(t["put_do"]) if t.get("put_do") else t["kraj"] + timedelta(1)

def kako_do_trke(cfg, t, en):
    """Podaci za deo „Kako do trke“. Isto računa static/alati.js kad posetilac promeni grad polaska."""
    g, (od, do) = t["g"], put_dani(t)
    if not g.get("lat"): return None
    p = next(p for p in POLASCI if p[1] == cfg["polazak"])
    if razdaljina(p[3], p[4], g["lat"], g["lon"]) < 15: p = POLASCI[1]
    km = razdaljina(p[3], p[4], g["lat"], g["lon"]); cilj = f"{g['en']}, {DRZAVE_EN.get(g['drzava'], g['drzava'])}"
    otok = t["grad"] in {"Ibica", "Palma", "Magaluf", "Formentera", "Las Palmas", "Funšal", "Rodos", "Hanja", "Iraklion", "Krf", "Palermo", "Katanija", "Gozo"}; uvek = g["kod"] in SAMO_AVION or otok; ostrvo = g["kod"] in OSTRVA
    adrese = dict(auto="https://www.google.com/maps/dir/?api=1&travelmode=driving&destination=" + quote(cilj, safe="") + "&origin={A}",
                  prevoz="https://www.rome2rio.com/map/{A}/" + quote(g["en"], safe=""),
                  letovi="https://www.google.com/travel/flights?hl=" + ("en" if en else "sr") + "&q=" + quote(f"Flights from |A| to {g['en']} on {od} through {do}", safe="").replace("%7CA%7C", "{A}"))
    par = {k: (cfg.get("partneri") or {}).get(k) or "" for k in ("letovi", "prevoz", "automobil")}
    link = lambda k: partner(cfg, k, adrese[k].replace("{A}", quote(p[1], safe="")))
    return dict(polasci=[("Region", "", POLASCI), ("Evropa", "", POLASCI_EVROPA), ("Svet", "1", POLASCI_SVET)], izabran=p[0], km=f"{km:,}" if en else f"{km:,}".replace(",", "."), avion=uvek or ostrvo or (km >= 400 and p[2] != g["kod"]), kopno=not uvek, prvo_avion=uvek or ostrvo or km >= 700, ostrvo=ostrvo,
                auto=link("auto"), prevoz=link("prevoz"), letovi=link("letovi"), automobil=partner(cfg, "automobil", "https://www.booking.com/cars/index.html") if gde_radi(cfg, "automobil", g["kod"]) else None,
                transfer=gde_radi(cfg, "transfer", g["en"]), internet=gde_radi(cfg, "internet", g["kod"]),
                kiwi=(cfg.get("partneri") or {}).get("kiwi") or None, cilj=g["en"], od=od, do=do, vinjeta=g["kod"] in VINJETA and not uvek, putarina=g["kod"] in PUTARINA,
                podaci=json.dumps(dict(lat=g["lat"], lon=g["lon"], kod=g["kod"], uvek=uvek, ostrvo=ostrvo, otok=otok, adrese=adrese, partneri=par), ensure_ascii=False))

GDE = {k: set(v) for k, v in yml("podaci/partneri.yml").items()}
gde_radi = lambda cfg, vrsta, mesto: (cfg.get("partneri") or {}).get(vrsta) if mesto in GDE[vrsta] else None

def linkovi(cfg, t, en=False):
    (od, do), g = put_dani(t), t["g"]
    grad = f"{g['en']}, {DRZAVE_EN.get(g['drzava'], g['drzava'])}"
    mesto = f"{t.get('start_en') or t['start']}, {g['en']}" if t.get("start") else grad
    b = lambda m: "https://www.booking.com/searchresults." + ("en-gb" if en else "sr") + ".html?" + urlencode(dict(ss=m, checkin=od, checkout=do, group_adults=2, no_rooms=1))
    gm = lambda q: "https://www.google.com/maps/search/?" + urlencode(dict(api=1, query=q))
    x = dict(od=od, do=do, noci=(do - od).days, blizu=partner(cfg, "smestaj", b(mesto)) if t.get("start") else None,
             grad=partner(cfg, "smestaj", b(grad)),
             obroci=[(n, k, gm(f"{q} {grad}")) for n, k, q in [("Doručak", "dorucak", "breakfast" if en else "doručak"), ("Ručak", "rucak", "lunch restaurant" if en else "restoran za ručak"), ("Večera", "vecera", "dinner restaurant" if en else "restoran za večeru")]],
             mapa=gm(("sights " if en else "znamenitosti ") + grad), start=gm(mesto) if t.get("start") else None,
             znam=[(z.get("naziv_en") or z["naziv"] if en else z["naziv"], gm(f"{z.get('naziv_en') or z['naziv']}, {g['en']}")) for z in g["znamenitosti"]],
             sajt=t.get("link") or "https://www.google.com/search?" + urlencode(dict(q=f"{t.get('naziv_en') or t['naziv']} {t['datum'].year} official site")))
    x["put"] = kako_do_trke(cfg, t, en)
    x["prtljag"] = gde_radi(cfg, "prtljag", g["en"]); x["prtljag_grad"] = g["en"]
    return x

def plejer(link):
    """YouTube ili Spotify link pretvara u adresu plejera koji se učita tek na klik."""
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|live/))([\w-]{11})", link or "")
    if m: return dict(url=f"https://www.youtube-nocookie.com/embed/{m[1]}?autoplay=1", vrsta="video")
    m = re.search(r"open\.spotify\.com/(?:intl-\w+/)?episode/(\w+)", link or "")
    if m: return dict(url=f"https://open.spotify.com/embed/episode/{m[1]}", vrsta="zvuk")

u_html = lambda t: nh3.clean(markdown.markdown(re.sub(r"(?m)^((?:19|20)\d\d)\. ", r"\1\\. ", t), extensions=["extra", "sane_lists"]), link_rel="noopener nofollow")
golo = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
skrati = lambda t: t[:150].rsplit(" ", 1)[0] + "…" if len(t) > 150 else t

def ucitaj_tekstove(vrsta, skice=False, danas=None):
    """Tekst sa budućim datumom čeka svoj dan: noćno osvežavanje ga tada samo objavi."""
    out = []; mesta = js("podaci/mesta.json") if (K / "podaci/mesta.json").exists() else {}
    staze40 = {x["br"]: x.get("strava", "") for x in yml("podaci/izazov-40.yml")}
    for f in sorted((K / "sadrzaj" / vrsta).glob("*.md")):
        m = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", f.read_text("utf-8"), re.S)
        if not m: print(f"PRESKOČEN tekst bez zaglavlja: {f.name}"); continue
        z = yaml.safe_load(m[1]) or {}
        if (z.get("skica") and not skice) or not z.get("naslov"): continue
        dat = d(z.get("datum") or date.today())
        if danas and dat > danas and not skice: continue
        html = u_html(m[2]); foto = (mesta.get(z.get("mesto")) or {}).get("foto") or (js("podaci/gradovi.json").get(z.get("grad"), {}).get("foto") if z.get("izazov") or z.get("foto_grada") else None)
        cist = golo(html); en = None
        if z.get("naslov_en") and z.get("tekst_en"):
            he = u_html(z["tekst_en"]); en = dict(naslov=z["naslov_en"], opis=z.get("opis_en") or skrati(golo(he)), html=Markup(he), slika_opis=z.get("slika_opis_en") or "")
        s = slug(re.sub(r"^\d{4}-\d\d-\d\d-", "", f.stem))
        out.append(dict(naslov=z["naslov"], autor=z.get("autor") or "My Running People", grad=z.get("grad") or "", datum=dat, tekst=datum_tekst(dat, dat),
                        slika=z.get("slika") or (f"/gradovi/{foto['fajl']}" if foto else ""), foto=foto if foto and not z.get("slika") else None, ukratko=z.get("ukratko") or [], mapa=z.get("mapa") or "", slika_opis=z.get("slika_opis") or "", medija=[dict(x, klip=str(x["fajl"]).endswith(".mp4")) for x in z.get("medija") or [] if x.get("fajl")], opis=z.get("opis") or skrati(cist),
                        html=Markup(html), slug=s, skica=bool(z.get("skica")), prevod=en, kategorija=z.get("kategorija") if z.get("kategorija") in ("Patike", "Odeća i dodaci", "Istraživanja", "Ishrana") else "", gost=z.get("gost") or "", trajanje=z.get("trajanje") or "", youtube=z.get("youtube") or "", spotify=z.get("spotify") or "",
                        plejer=plejer(z.get("youtube")) or plejer(z.get("spotify")), vrsta=vrsta, url=f"{vrsta}/{s}/", minuta=max(1, round(len(cist.split()) / 200)), instagram="", poslata=False,
                        izazov=z.get("izazov") or 0, strava=z.get("strava") or ([dict(ime="", ime_en="", id=staze40[z["izazov"]])] if staze40.get(z.get("izazov")) else []), serijal=z.get("serijal") or "", epizoda=z.get("epizoda") or 0, glas=z.get("glas") or "", snimak=z.get("snimak") or "", sekundi=int(z.get("snimak_sekundi") or 0)))
    return sorted(out, key=lambda b: b["datum"], reverse=True)

def sa_sajta(cfg, put, kljuc):
    """Odobrene priče i ekipe se čitaju sa samog sajta dok ga Cloudflare pravi, da lični tekstovi ne ostanu u istoriji na GitHubu."""
    if not os.environ.get("WORKERS_CI"): return []
    import time, urllib.request, urllib.error
    for i in range(4):
        try:
            z = urllib.request.Request(cfg["adresa"] + put, headers={"User-Agent": "MyRunningPeople/1.0 (izrada sajta)", "Accept": "application/json"})
            with urllib.request.urlopen(z, timeout=20) as r: return json.load(r)[kljuc]
        except urllib.error.HTTPError as e:
            if e.code == 404: return []
            greska = e
        except Exception as e: greska = e
        time.sleep(5)
    raise RuntimeError(f"{put} nije pročitano: {greska}")     # tada na mreži ostaje prethodna verzija sajta

def slika_price(cfg, b):
    """Prva slika uz priču; za poslate priče se čita sa sajta. Naslovne slike epizoda imaju svoj tekst, pa se ne koriste."""
    if not b["slika"] or b["serijal"]: return None
    f = K / "sadrzaj" / b["slika"].lstrip("/")
    if f.exists(): return dict(bajtovi=f.read_bytes())
    if not os.environ.get("WORKERS_CI") or not b["poslata"]: return None
    import urllib.request
    try:
        with urllib.request.urlopen(urllib.request.Request(cfg["adresa"] + b["slika"], headers={"User-Agent": "MyRunningPeople/1.0 (izrada sajta)"}), timeout=20) as r: return dict(bajtovi=r.read())
    except Exception as e: print("slika priče", b["slug"], repr(e)[:100]); return None

def price_trkaca(cfg): return sa_sajta(cfg, "/api/price", "price")

EKIPE_DRZAVE = {"rs": "Srbija", "hr": "Hrvatska", "ba": "Bosna i Hercegovina", "me": "Crna Gora", "mk": "Severna Makedonija", "si": "Slovenija"}
def ekipe_na_jeziku(sve, en):
    """Grupe po državi; prijavljene ekipe nemaju prevod, pa na engleskoj strani ostaju na jeziku na kom su napisane."""
    out = []
    for k, n in EKIPE_DRZAVE.items():
        l = [dict(e, opis=(e.get("opis_en") if en else None) or e["opis"], termini=(e.get("termini_en") if en else None) or e.get("termini") or "", mesto=js_grad(e["grad"]) if en else e["grad"], kad=datum_tekst(d(e["provereno"]), d(e["provereno"]), en)) for e in sve if e["drzava"] == k]
        if l: out.append((DRZAVE_EN.get(n, n) if en else n, sorted(l, key=lambda e: (slug(e["grad"]) != "beograd", slug(e["grad"]), slug(e["naziv"])))))
    return out

def najave(danas, en):
    out = []
    for x in yml("podaci/najave.yml") or []:
        g, m = map(int, str(x["kada"]).split("-")[:2])
        if (g, m) < (danas.year, danas.month): continue
        out.append((g, m, bool(x.get("oko")), dict(x, opis=x["opis_en"] if en else x["opis"], kad=(x["oko_en"] if en else x["oko"]) if x.get("oko") else f"{MONTHS[m-1]} {g}" if en else f"{MESECI[m-1]} {g}.")))
    return [x[3] for x in sorted(out, key=lambda x: x[:3])]

def prica_u_tekst(p):
    from markupsafe import escape
    dat = d(p["objavljeno"]); html = "".join(f"<p>{escape(x).replace(chr(10), Markup('<br>'))}</p>" for x in p["tekst"].split("\n\n")); cist = re.sub(r"\s+", " ", p["tekst"])
    s = f"{slug(p['naslov'])[:60].strip('-') or 'prica'}-{p['id'][:4]}"; slike = [f"/prica-slika/{f}.jpg" for f in p["fotke"]]
    return dict(naslov=p["naslov"], autor=p["ime"], grad=p.get("grad") or "", datum=dat, tekst=datum_tekst(dat, dat), slika=slike[0] if slike else "", foto=None, ukratko=[dict(ime="Trka", ime_en="Race", v=p["trka"], v_en=p["trka"])] if p.get("trka") else [], nova_trka=dict(naziv=p["trka"], naziv_en="", grad=p.get("grad") or "", drzava=p["nova"].get("drzava") or "", slug="") if p.get("nova") else None, mapa="",
                slika_opis="", medija=[dict(fajl=f, opis="", klip=False) for f in slike[1:]], opis=skrati(cist) or skrati(" ".join(v for v in (p.get("saveti") or {}).values() if v)), html=Markup(html), slug=s, skica=False, prevod=None, kategorija="", gost="", trajanje="", youtube="", spotify="", plejer=None,
                vrsta="blog", url=f"blog/{s}/", isk=iskustva.iz_price(p, slug), minuta=max(1, round(len(cist.split()) / 200)), instagram=p.get("instagram") or "", strava=[dict(ime="", ime_en="", link=p["strava"])] if re.fullmatch(r"https://(www\.strava\.com/activities/\d+|strava\.app\.link/\w+)", p.get("strava") or "") else [], poslata=True, serijal="", epizoda=0, snimak="", sekundi=0)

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

def crtez_staze(slug_price, en):
    """Crtež staze iz podaci/staze/<slug>.json (pravi ga alat/staza.py): linija, 5-ti kilometri, mesta i profil visine, sve u jednom SVG-u."""
    f = K / "podaci/staze" / f"{slug_price}.json"
    if not f.exists(): return None
    s = json.loads(f.read_text("utf-8")); W, L = 640, s["linija"]; kos = math.cos(math.radians(L[0][0]))
    xs, ys = [p[1] * kos for p in L], [-p[0] for p in L]; sir, vis = max(xs) - min(xs), max(ys) - min(ys)
    r = min((W - 130) / (sir or 1e-9), 420 / (vis or 1e-9)); H = max(200, vis * r + 110); dx, dy = (W - sir * r) / 2 - min(xs) * r, (H - vis * r) / 2 - min(ys) * r
    t = lambda lat, lon: (round(lon * kos * r + dx, 1), round(-lat * r + dy, 1))
    put = lambda q: "M" + "L".join(f"{x:g} {y:g}" for x, y in q)
    P, uk = s["profil"], s["profil"][-1][0] or 1; lo, hi = min(p[1] for p in P), max(p[1] for p in P); raz = max(hi - lo, 40)
    pr = [(round(20 + (W - 40) * a / uk, 1), round(100 - 78 * (b - lo) / raz, 1)) for a, b in P]
    krak = None
    if s.get("krak"):
        od, do, n, e, st = s["krak"]; put_km = [0]
        for a, b in zip(L, L[1:]): put_km.append(put_km[-1] + math.hypot((b[1] - a[1]) * kos, b[0] - a[0]))
        deo = [t(*p) for p, x in zip(L, put_km) if od <= x / (put_km[-1] or 1) * uk <= do]; sr = min(deo) if st == "levo" else deo[len(deo) // 2]
        krak = dict(linija=put(deo), x=sr[0], y=sr[1], tekst=(e if en else n).split("|"))
    broj = lambda x: f"{x:g}" if en else f"{x:g}".replace(".", ",")
    return dict(W=W, H=round(H), linija=put([t(*p) for p in L]), start=t(*L[0]), cilj=t(*L[-1]), oznake=[(k, *t(a, b)) for k, a, b in s["oznake"]],
                mesta=[(e if en else n, *t(a, b), st) for n, e, a, b, st in s.get("mesta", [])], krak=krak, profil=put(pr), povrs=put(pr) + f"L{pr[-1][0]:g} 110L20 110Z",
                km=broj(s["km"]), vreme=f"{s['minuta'] // 60} h {s['minuta'] % 60:02d} min" if s["minuta"] >= 60 else f"{s['minuta']} min", uspon=s["uspon"], niz=max(0, P[0][1] - P[-1][1]), skala=round(uk))

def ristin_pecat(t, x, sledece, price, en):
    """Lični red na strani trke: gde je Rista trčao (godine vode na Stravu), rečenica i priča, i da li te godine ide."""
    ide = any(s["grad"] == t["grad"] and t["datum"] <= d(s["datum"]) <= t["kraj"] for s in sledece)
    if not x and not ide: return None
    x = x or {}; km = lambda k: k.replace(",", ".") if en else k
    return dict(ide=ide, kada=[(g, km(k), s) for g, k, s in x.get("kada", [])], rec=(x.get("rec_en") if en else x.get("rec")) or "", prica=price.get(x.get("prica")))

def zemlje_evrope(): return js("podaci/zemlje.json")          # jedini izvor za brojeve, boje na mapi i Ristin plan
def broj_istrcanih(): return sum(z["status"] == "istrcano" for z in zemlje_evrope()["zemlje"])
def ristin_plan():
    """Trke na koje Rista ide: nove zemlje i one u kojima je već trčao (vec)."""
    j = zemlje_evrope()
    return sorted([dict(z, grad=z["grad_sr"], vec=v) for v, l in ((False, [z for z in j["zemlje"] if z["status"] == "planirano"]), (True, j.get("ponovo", []))) for z in l], key=lambda z: z["datum"])

def duzina_trke(km, en):
    """Dužina bez GPS greške: 21,3 sa sata je polumaraton."""
    for lo, hi, n in ((9.7, 10.6, "10"), (20.5, 21.9, "21,1"), (41.8, 43, "42,2")):
        if lo <= km <= hi: break
    else: n = f"{km:g}".replace(".", ",")
    return (n.replace(",", ".") if en else n) + " km"

def evropa(trke, sve, blog, danas, en, _):
    """Podaci za stranu „Trka u svakoj zemlji Evrope“: sve se računa iz podaci/zemlje.json, a crtež mape je u podaci/mapa-evrope.json."""
    j = zemlje_evrope(); mapa = js("podaci/mapa-evrope.json"); g = js("podaci/gradovi.json"); i40 = {x["br"]: x["drzava"] for x in yml("podaci/izazov-40.yml")}; x = "en" if en else "sr"
    kad = lambda s: datum_tekst(d(s), d(s), en); price = {}
    for b in sorted(blog, key=lambda b: str(b["datum"]), reverse=True):
        if b["autor"] != "Rista MajPipl": continue
        k = i40.get(b.get("izazov")) or g.get(b.get("grad"), {}).get("kod")
        if k: price.setdefault(k.upper(), []).append(b)
    u_kal = {}
    for t in sorted(trke, key=lambda t: t["datum"]):
        if t["datum"] > danas: u_kal.setdefault((t["g"].get("kod") or "").upper(), []).append(t)
    strana = lambda z: next((t["url"] for t in sve if t["grad"] == z["grad_sr"] and t["datum"] <= d(z["datum"]) <= t["kraj"]), None)
    Z = []
    for z in j["zemlje"]:
        r = dict(kod=z["kod"], status=z["status"], ime=z[f"naziv_{x}"], napomena=z.get(f"napomena_{x}"), price=price.get(z["kod"], [])[:3], kalendar=u_kal.get(z["kod"], [])[:1])
        if z["status"] == "istrcano": r.update(grad=z[f"prvi_grad_{x}"], kad=kad(z["prvi_datum"]), red=z["prvi_datum"], broj=z.get("broj_trka") or len(z["trke"]), trke=[dict(ime=t["naziv"], kad=kad(t["datum"]), km=duzina_trke(t["km"], en)) for t in z.get("trke", [])])
        if z["status"] == "planirano": r.update(grad=z[f"grad_{x}"], kad=kad(z["datum"]), red=z["datum"], url=strana(z))
        Z.append(r)
    deo = lambda s: [z for z in Z if z["status"] == s]; po = {z["kod"]: z for z in Z}; plan = ristin_plan()
    return dict(mapa=mapa, po=po, istrcano=sorted(deo("istrcano"), key=lambda z: z["red"]), planirano=deo("planirano"), ostaje=sorted(deo("ostaje"), key=lambda z: (z["kod"] == "VA", z["ime"])), ukupno=len(Z),
                plan_god=", ".join(sorted({z["datum"][:4] for z in j["zemlje"] if z["status"] == "planirano"})), van=[dict(ime=z[f"naziv_{x}"], grad=z[f"prvi_grad_{x}"], kad=kad(z["prvi_datum"])) for z in j["van_evrope"]],
                sledece=[dict(drz=next(y[f"naziv_{x}"] for y in j["zemlje"] if y["kod"] == z["kod"]), ime=z[f"grad_{x}"], vec=z["vec"], kad=kad(z["datum"]), url=strana(z)) for z in plan if d(z["datum"]) >= danas])

def adresa_puta(p, en):
    if not en: return p
    if p in PUT_CEO: return PUT_CEO[p]
    delovi = p.split("/"); delovi[0] = PUT_EN.get(delovi[0], delovi[0])
    return "en/" + "/".join(delovi)

BG = (44.8176, 20.4633)
def km_od_bg(g):
    from math import radians, sin, cos, asin, sqrt
    if g.get("lat") is None: return None
    a, b, c, e = map(radians, (*BG, g["lat"], g["lon"])); return round(12742 * asin(sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((e - b) / 2) ** 2)) / 10) * 10

OBLACENJE = [(1, "Duge helanke, majica dugih rukava i jakna protiv vetra. Kapa i rukavice."), (8, "Helanke, majica dugih rukava i tanke rukavice koje možeš da skineš usput."),
    (14, "Šorts i majica kratkih rukava, a rukavi koji se skidaju za prve kilometre."), (20, "Šorts i lagana majica. Popij nešto na svakoj okrepi."), (99, "Najlakša oprema, kapa i krema za sunce. Kreni sporije i pij na svakoj okrepi.")]
def vreme_trke(v, t, danas):
    """Uobičajeno vreme za datum i, u poslednjih osam dana, prognoza."""
    k = v["klima"].get(t["grad"]); p = v["prognoza"].get(f"{t['grad']}|{t['datum']}")
    if p and (danas - d(p["od"])).days > 2: p = None
    if k: m = k[min(72, (t["datum"].timetuple().tm_yday - 1) // 5)]; k = dict(maks=m[0], min=m[1], kisa=m[2])
    if not k and not p: return None
    x = p or k; start = x["min"] + .35 * (x["maks"] - x["min"])
    return dict(klima=k, prognoza=p, savet=next(s for g, s in OBLACENJE if start < g))

U_ZEMLJI = {"Srbija": "u Srbiji", "Hrvatska": "u Hrvatskoj", "Slovenija": "u Sloveniji", "Bosna i Hercegovina": "u Bosni i Hercegovini", "Crna Gora": "u Crnoj Gori", "Severna Makedonija": "u Severnoj Makedoniji", "Portugal": "u Portugalu", "Italija": "u Italiji",
    "Češka": "u Češkoj", "Nemačka": "u Nemačkoj", "Austrija": "u Austriji", "Velika Britanija": "u Velikoj Britaniji", "Španija": "u Španiji", "Danska": "u Danskoj", "Norveška": "u Norveškoj", "Švajcarska": "u Švajcarskoj", "Mađarska": "u Mađarskoj", "Turska": "u Turskoj",
    "Grčka": "u Grčkoj", "Rumunija": "u Rumuniji", "Bugarska": "u Bugarskoj", "Slovačka": "u Slovačkoj", "Francuska": "u Francuskoj", "Japan": "u Japanu", "SAD": "u SAD", "Malta": "na Malti", "Poljska": "u Poljskoj", "Letonija": "u Letoniji", "Brazil": "u Brazilu"} | drzave.U_ZEMLJI
MESEC_U = "januaru februaru martu aprilu maju junu julu avgustu septembru oktobru novembru decembru".split()
VRSTE = [("polumaratoni", "half-marathons", "Polumaratoni", "Half marathons", lambda t: "polu" in t["duz"]), ("maratoni", "marathons", "Maratoni", "Marathons", lambda t: "maraton" in t["duz"]),
         ("trke-do-10-km", "races-up-to-10k", "Trke do 10 km", "Races up to 10K", lambda t: "do10" in t["duz"]), ("trail-trke", "trail-races", "Trail trke", "Trail races", lambda t: t["vrsta"] == "trail")]
def tematske(trke):
    """Strane koje se same prave: po zemlji, mesecu i vrsti. Strana postoji samo dok ima dovoljno trka."""
    out = []
    def dodaj(grupa, s, se, n, ne, lista, najmanje, kratko, kratko_en):
        if len(lista) >= najmanje: out.append(dict(put=f"trke/{s}/", put_en=f"en/races/{se}/", naslov=n, naslov_en=ne, kratko=kratko, kratko_en=kratko_en, grupa=grupa, kljuc=[t["slug"] for t in lista]))
    for s, se, n, ne, f in VRSTE: dodaj("vrsta", s, se, n, ne, [t for t in trke if f(t)], 3, n, ne)
    for z in sorted({t["g"]["drzava"] for t in trke if t["g"]["drzava"]}, key=slug):
        ze = DRZAVE_EN.get(z, z); uz = ("the " if ze in ("USA", "United Kingdom", "Netherlands", "Philippines", "Maldives", "United Arab Emirates", "Cayman Islands", "Faroe Islands") else "") + ze; l = [t for t in trke if t["g"]["drzava"] == z]
        dodaj("zemlja", slug(U_ZEMLJI.get(z, z)), "in-" + slug(ze), f"Trke {U_ZEMLJI.get(z, z)}", f"Races in {uz}", l, 2, z, ze)
        for s, se, n, ne, f in VRSTE[:2]: dodaj("", f"{s}-{slug(U_ZEMLJI.get(z, z))}", f"{se}-in-{slug(ze)}", f"{n} {U_ZEMLJI.get(z, z)}", f"{ne} in {uz}", [t for t in l if f(t)], 3, "", "")
    for g, m in sorted({(t["datum"].year, t["datum"].month) for t in trke}):
        l = [t for t in trke if (t["datum"].year, t["datum"].month) == (g, m)]; mu, me = MESEC_U[m - 1], MONTHS[m - 1]
        dodaj("mesec", f"u-{mu}-{g}", f"{me.lower()}-{g}", f"Trke u {mu} {g}.", f"Races in {me} {g}", l, 3, f"{MESECI[m-1].capitalize()} {g}.", f"{me} {g}")
        for s, se, n, ne, f in VRSTE: dodaj("", f"{s}-u-{mu}-{g}", f"{se}-{me.lower()}-{g}", f"{n} u {mu} {g}.", f"{ne} in {me} {g}", [t for t in l if f(t)], 3, "", "")
    return out

def vikendi(danas):
    sub = danas + timedelta(5 - danas.weekday()) if danas.weekday() < 6 else danas - timedelta(1)
    return (max(sub, danas), sub + timedelta(1)), (sub + timedelta(7), sub + timedelta(8))

def rss_nedelje(trke, cfg, danas, en):
    """Jedna stavka nedeljno; servis za mejlove je sam pokupi i pošalje prijavljenima."""
    from html import escape as e
    pon = danas - timedelta(danas.weekday()); a = lambda p: f"{cfg['adresa']}/{adresa_puta(p, en)}"; ned = [t for t in trke if t["datum"] <= pon + timedelta(13) and t["kraj"] >= pon]
    n = f"Races this week and next, {datum_tekst(pon, pon + timedelta(13), True)}" if en else f"Trke ove i sledeće nedelje, {datum_tekst(pon, pon + timedelta(13))}"
    telo = "<ul>" + "".join(f"<li><a href=\"{a(t['url'])}\">{e(t['ime'])}</a>, {e(t['mesto'])}, {t['tekst']}</li>" for t in ned) + "</ul>" if ned else ("No races these two weeks." if en else "Ove dve nedelje nema trka.")
    ime = "My Running People"; put = a("trke/ovog-vikenda/")
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{ime}</title><link>{cfg["adresa"]}</link><description>{e(cfg["opis_en"] if en else cfg["opis"])}</description><language>{"en" if en else "sr-Latn"}</language><item><title>{e(n)}</title><link>{put}</link><guid isPermaLink="false">nedelja-{pon}{"-en" if en else ""}</guid><pubDate>{pon:%a, %d %b %Y} 05:00:00 +0000</pubDate><description>{e(telo)}</description></item></channel></rss>\n'

def na_jeziku(t, cfg, en, danas=None):
    """Trka sa nazivima, datumom i linkovima na traženom jeziku."""
    g = t["g"]
    t = dict(dict(napomena=None, start=None, vreme=None, link=None), **t)
    t = dict(t, l=linkovi(cfg, t, en), ime=t["naziv"], mesto=t["grad"], drz=g["drzava"], deo_sveta=drzave.deo_sveta(g["drzava"]), bib=f"{t['datum'].day}.{t['datum'].month}.")
    t["foto"] = g.get("foto"); t["km"] = km_od_bg(g); t["vodic"] = f"grad/{slug(t['grad'])}/"
    t["malo"] = "/gradovi/male/" + g["foto"]["fajl"] if g.get("foto") and (K / "podaci/slike/male" / g["foto"]["fajl"]).exists() else ""
    t["trazi"] = " ".join([DOMACA.get(t["grad"], ""), t["naziv"], t.get("naziv_en") or "", t["grad"], g["en"], g.get("prikaz_en") or "", g["drzava"], DRZAVE_EN.get(g["drzava"], "")]).lower()
    t["cena"] = cena_trke(t, danas or date.today(), en); t["uspon"] = [(k.replace(",", ".") if en else k, f"{v:,}".replace(",", "," if en else ".")) for k, v in (t.get("visina") or {}).items()]
    t["puno"] = [k.replace(",", ".") if en else k for k in t.get("rasprodato") or []]
    if en:
        t.update(ime=t.get("naziv_en") or t["naziv"], mesto=g.get("prikaz_en") or g["en"], drz=DRZAVE_EN.get(g["drzava"], g["drzava"]), tekst=datum_tekst(t["datum"], t["kraj"], True), dan=DAYS[t["datum"].weekday()],
                 napomena=t.get("napomena_en"), start=t.get("start_en") or t.get("start"), distance=[x.replace(",", ".") for x in t["distance"]], bib=f"{t['datum'].day} {MONTHS[t['datum'].month-1][:3]}")
    return t

def tekst_na_jeziku(b, en):
    if not en: return dict(b, jezik="sr")
    b = dict(b, tekst=datum_tekst(b["datum"], b["datum"], True))
    return dict(b, jezik="en", **b["prevod"]) if b["prevod"] else dict(b, jezik="sr")

PAKETI = {"avion": "sa avionom", "autobus": "sa autobusom", "bez_prevoza": "bez prevoza", "osnovni": "osnovni paket", "od": "paket od"}
def ucitaj_putovanja(cfg, danas):
    """Sva buduća putovanja. Za istu trku ostaje samo agencija koja je u fajlu upisana prva."""
    x = yml("podaci/putovanja.yml")["agencije"] if cfg.get("putovanja") else []; svi, zauzeto = [], set()
    for a in x:
        nova = [dict(dict(rasprodato=False), **p, agencija=a["agencija"], procitano=str(a["procitano"])) for p in a["putovanja"] if p["od"] > danas and (p["grad"], p["dan_trke"]) not in zauzeto]
        zauzeto |= {(p["grad"], p["dan_trke"]) for p in nova}; svi += nova
    return dict(putovanja=sorted(svi, key=lambda p: (p["rasprodato"], p["od"])), agencije=[a for a in x if any(p["agencija"] == a["agencija"] for p in svi)])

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
    return spoji_objave([x for x in out if x["link"]])[:6]

def spoji_objave(lista):
    """Isti snimak ide i na Instagram i na TikTok: na sajtu je to jedna kartica sa dva linka. Prvi je Instagram."""
    pocetak = lambda x: re.findall(r"\w+", x["tekst"].lower())[:4]
    out = []
    for x in lista:
        isti = next((k for k in out if k["datum"] == x["datum"] and x["mreza"] not in [m["mreza"] for m in k["mreze"]] and (x["slika"] == k["slika"] or len(pocetak(x)) > 1 and pocetak(x) == pocetak(k))), None)
        veza = {k: x[k] for k in ("mreza", "ime", "link")}
        if isti:
            isti["mreze"] = sorted(isti["mreze"] + [veza], key=lambda m: m["mreza"])
            if x["mreza"] == "instagram": isti.update(x)
        else: out.append(dict(x, mreze=[veza]))
    return sorted(out, key=lambda x: x["datum"], reverse=True)

def napravi(danas=None, pregled=None):
    danas = danas or date.today(); cfg = yml("podesavanja.yml"); cfg["adresa"] = cfg["adresa"].rstrip("/")
    if cfg.get("prilog_od") and danas < d(cfg["prilog_od"]): cfg["prilog_link"] = None      # prilog se uključuje sam, od datuma iz podešavanja
    prosle = []; sve_trke = ucitaj_trke(danas, prosle); stanje = js("podaci/stanje.json"); vesti = js("podaci/oprema.json"); sredi_vesti(vesti); recnik = yml("sabloni/en.yml")
    tekstovi = {v: ucitaj_tekstove(v, skice=bool(pregled), danas=danas) for v in ("blog", "podkast", "oprema", "gde-trcati")}
    if not pregled: tekstovi["blog"] = sorted(tekstovi["blog"] + [prica_u_tekst(p) for p in price_trkaca(cfg)], key=lambda b: b["datum"], reverse=True)
    gradovi = js("podaci/gradovi.json"); sva_isk = iskustva.skupi(tekstovi["blog"], yml("podaci/iskustva.yml")); ocekuju = ceka_datum(danas)
    reg = iskustva.registar(yml("podaci/trke.yml") + js("podaci/automatski.json"), sve_trke, ocekuju, gradovi, slug); jos = []
    if not pregled:                                       # trka iz priče koje još nema kod nas
        nove = {b["isk"]["trka"]: b["nova_trka"] for b in tekstovi["blog"] if b.get("isk") and b.get("nova_trka") and b["isk"]["trka"] not in reg}
        jos = iskustva.jos_ocekuju(sva_isk, reg, nove, danas, MESEC_U, MONTHS)
        for k, r in nove.items(): reg[k] = dict(r)
        ocekuju = ceka_datum(danas, jos)
        for o in jos: reg[iskustva.kljuc(slug(o["naziv"]))]["ceka"] = o
    for x in sva_isk:                                     # priča bez upisanog grada dobija grad trke
        if not x["b"]["grad"] and x["b"].get("poslata") and x["trka"] in reg: x["b"]["grad"] = reg[x["trka"]]["grad"]
    ekipe_sve = [] if pregled else (yml("podaci/ekipe.yml") or []) + sa_sajta(cfg, "/api/ekipe", "ekipe")
    put = ucitaj_putovanja(cfg, danas); mreze = ucitaj_objave(cfg); gradovi = js("podaci/gradovi.json")
    vreme = js("podaci/vreme.json"); PUT_CEO.clear(); teme = [] if pregled else tematske(sve_trke); PUT_CEO.update({x["put"]: x["put_en"] for x in teme}); PUT_CEO["trke/ovog-vikenda/"] = "en/races/this-weekend/"
    env = Environment(loader=FileSystemLoader(K / "sabloni"), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True, undefined=StrictUndefined)
    env.filters["sl"] = slug; male = {}; story = {}; env.filters["mala"] = lambda u: mala_slika(u, male)
    env.globals.update(praznik=not pregled and date(2026, 12, 30) <= danas <= date(2027, 1, 7), cfg=cfg, pregled=bool(pregled), ima_podkast=bool(pregled) or bool(tekstovi["podkast"]), osnova="gola.html" if pregled else "osnova.html", partneri=any((cfg.get("partneri") or {}).values()), vesti=vesti, tema_ime=TEME, agencija=put, paketi=PAKETI, tematske=teme)
    strane, parovi, naz = {}, {}, cfg["naziv"]
    mejlovi = {}
    for i in ideje.IDEJE + [ideje.DVE]: PUT_CEO[f"ideje/{i[0]}/"] = f"en/ideas/{i[1]}/"
    adr = (lambda p, en: "#" + (adresa_puta(p, en).strip("/").replace("/", "-") or "kalendar")) if pregled else (lambda p, en: "/" + adresa_puta(p, en))
    kljucevi = {j: set() for j in ("sr", "en")}
    vodici = {} if pregled else {t["grad"]: t["g"] for t in sve_trke if t["g"].get("opis") or len(t["g"].get("znamenitosti", [])) >= 3}
    for j in kljucevi: kljucevi[j] |= {x["put"] for x in teme} | {f"grad/{slug(i)}/" for i in vodici} | {"trke/ovog-vikenda/"}
    for t in sve_trke + prosle: [kljucevi[j].add(t["url"]) for j in kljucevi]
    for v, lista in tekstovi.items():
        for b in lista: kljucevi["sr"].add(b["url"]); b["prevod"] and kljucevi["en"].add(b["url"])

    for en in (False, True):
        jez = "en" if en else "sr"
        def _(s, *a):
            s = recnik[s] if en else s                    # nedostaje prevod -> greška, da se ne objavi pola strane
            return s % a if a else s
        trke = [na_jeziku(t, cfg, en, danas) for t in sve_trke]
        if pregled:
            for t in trke: t["foto"] = None; t["malo"] = ""
        for t in trke:                                    # trail nema ravnomeran tempo, pa tu kalkulator ne pomaže
            km = [(x, float(x.split()[0].replace(",", "."))) for x in t["distance"]] if t["vrsta"] == "ulica" else []
            t["kalk"] = [(n, {21.1: 21.0975, 42.2: 42.195}.get(k, k)) for n, k in km if k >= 3][:4]
        for t in trke: t["klima"] = None if t.get("bez_vremena") else vreme_trke(vreme, t, danas); t["vodic"] = t["vodic"] if t["grad"] in vodici else None
        po_gradu = {}
        for t in trke:                                    # četiri sledeće veće trke, svaka iz drugog grada, od toga bar dve iz Srbije
            if t["foto"] and t["potvrdjeno"] and ideje.nadohvat(t) and {"polu", "maraton"} & set(t["duz"]) and (t["datum"] - danas).days >= 10: po_gradu.setdefault(t["grad"], t)
        domace = [t for t in po_gradu.values() if t["g"]["kod"] == "rs"][:2]
        istaknute = sorted(domace + [t for t in po_gradu.values() if t not in domace][:4 - len(domace)], key=lambda t: t["datum"])
        fotke = sorted({t["mesto"]: t["foto"] for t in trke if t["foto"]}.items())
        T = {v: [tekst_na_jeziku(b, en) for b in lista] for v, lista in tekstovi.items()}
        TB = {b["slug"]: b for b in T["blog"]}
        ISK, izvod = iskustva.napravi([dict(x, b=TB[x["b"]["slug"]]) for x in sva_isk], reg, trke, en, gradovi)
        if pregled: ISK = []
        for t in trke:
            s = t["iskustva"] = izvod.get(iskustva.kljuc(t["slug"])); svoje = [b["slug"] for b in s["price"]] if s else []
            t["kljuc"] = iskustva.kljuc(t["slug"])
            t["blog"] = (s["price"] if s else []) + [b for b in T["podkast"] + T["blog"] if b["grad"] == t["grad"] and b["slug"] not in svoje]
        kljucevi["sr"] |= {s["put"] for s in ISK}; kljucevi["en"] |= {s["put"] for s in ISK}
        env.globals["gde_trcati"] = bool(T["gde-trcati"])
        ub = lambda b: adr(b["url"], b["jezik"] == "en")   # tekst bez prevoda vodi na srpsku stranu
        env.globals.update(crtez_staze=crtez_staze, imena_agencija=(" and " if en else " i ").join(a["agencija"] for a in put["agencije"]), _=_, en=en, jez=jez, u=lambda p="": adr(p, en), ub=ub, osvezeno=datum_tekst(d(stanje["osvezeno"]), d(stanje["osvezeno"]), en) + ("" if not en else "."),
                           kratko=lambda x: x if len(x) < 10 else datum_tekst(d(x), d(x), en))
        def dodaj(p, sablon, naslov, opis, **k):
            ima = p.split("/")[0] in ("", "podkast", "blog", "oprema", "jos-vesti", "o-sajtu", "putovanja", "gde-trcati", "trke", "moja-sezona", "prijava", "odjava", "privatnost", "kalkulator", "prijavi-trku", "napisi-pricu", "ideje", "ekipe", "prijavi-ekipu", "shop", "prosle-trke", "40-za-40", "gde-sam-trcao", "podeli", "moja-prica", "dodaj-na-telefon", "destinacije", "lagano-a-jako") and p.count("/") < 2 or p in kljucevi["sr" if en else "en"]
            drugi = p if ima else "" if p == "404" else p.split("/")[0] + "/"
            put = adresa_puta(p, en)
            strane[put] = env.get_template(sablon).render(put=put, naslov=naslov, opis=opis, drugi=adr(drugi, not en), par=(adresa_puta(p, False), adresa_puta(p, True)) if ima else None, **{"b": None, "ld": None, "slika_deljenja": None if pregled else f"/slike/deljenje{'-en' if en else ''}.jpg", "statistika_ovde": sablon != "odjava.html", **k})
        serijal = sorted([b for b in T["blog"] if b["serijal"]], key=lambda b: b["epizoda"])
        P = [putovanje_na_jeziku(p, trke, gradovi, en) for p in put["putovanja"]]
        for t in trke: t["ide"] = next((p for p in P if p["trka_strana"] == t["url"] and not p["rasprodato"]), None)
        IDE = [] if pregled else ideje.napravi(trke, danas, en)
        kljucevi[jez] |= {i["put"] for i in IDE}; kljucevi["sr" if en else "en"] |= {i["put"] for i in IDE}
        if not pregled:                                   # nedeljni mejl: tekstovi se smenjuju, a sveža priča ima prednost
            svez = [b for b in T["blog"] if not b["serijal"] and b["jezik"] == jez and 0 <= (danas - b["datum"]).days <= 7]
            red = svez[:1] or [x for p in zip_longest([b for b in reversed(T["blog"]) if b["serijal"] and b["jezik"] == jez][::-1], ISK + IDE) for x in p if x]
            mejlovi[jez] = mejl.sastavi(trke, [(f"{_('Moja trkačka priča')}: {x['naslov']}" if x.get("serijal") else x["naslov"], x.get("opis") or x["uvod"], x.get("url") or x["put"], x.get("slika") if "slika" in x and not x.get("serijal") else f"/gradovi/{x['foto']['fajl']}" if x.get("foto") else "") for x in red],
                                        cfg, danas, vikendi(danas), lambda p, en=en: adresa_puta(p, en), en)
        env.globals.update(vesti=vesti if en else vesti_na_srpskom(vesti), poskupljuje=sorted((t for t in trke if t["cena"] and t["cena"]["dana"] and t["cena"]["dana"] <= 21), key=lambda t: (t["cena"]["dana"], t["datum"]))[:6], ideje=IDE, isk_strane=ISK, najave=najave(danas, en), ima_ekipa=bool(ekipe_sve))
        zemlje = sorted({t["drz"] for t in trke if t["drz"]}, key=slug)
        god = trke[-1]["datum"].year if trke else danas.year
        u_isk = {x["b"]["slug"] for x in sva_isk}; prave = [b for b in T["blog"] if b.get("poslata") or b.get("izazov") or b["slug"] in u_isk]
        nova_prica = next((b for b in prave if not b["serijal"]), prave[0] if prave else None)
        DEST = [] if pregled else destinacije(trke, vodici, en)
        env.globals["ima_dest"] = bool(DEST)
        if DEST: dodaj("destinacije/", "destinacije.html", f"{_('Destinacije i šta obići')} | {naz}", _("Ne trčiš? Izaberi grad i vidi šta da obiđeš, kakvo je vreme, gde da spavaš i gde da jedeš."), gradovi=DEST, delovi_sveta=drzave.DELOVI)
        evr = None if pregled else evropa(trke, sve_trke, T["blog"], danas, en, _)
        dodaj("", "kalendar.html", f"{'Running calendar' if en else 'Kalendar trka'} {god} | {naz}", cfg["opis_en"] if en else cfg["opis"], destinacije=DEST, putovanja=P, objave=[dict(x, kad=datum_tekst(d(x["datum"]), d(x["datum"]), en)) for x in mreze], evr=evr, grupe=grupisi(trke, en), istaknute=istaknute, nova_prica=nova_prica, serijal=serijal, trke=trke, delovi_sveta=drzave.DELOVI, zemlje=zemlje, tekstovi=T, ocekuju=[dict(naziv=en and o.get("naziv_en") or o["naziv"], grad=en and js_grad(o["grad"]) or o["grad"], mesec=o["mesec_en"] if en else o["mesec"], deo=drzave.deo_sveta((drzave.IMENA | DRZAVE_PRIJAVA).get(o.get("drzava") or gradovi.get(o["grad"], {}).get("kod"), ""))) for o in ocekuju])
        RT = {x["trka"]: x for x in yml("podaci/rista.yml")["trcao"]}; sled_r = ristin_plan()
        for t in trke:
            ld = {"@context": "https://schema.org", "@type": "SportsEvent", "name": t["ime"], "startDate": str(t["datum"]), "endDate": str(t["kraj"]), "sport": "Running",
                  "location": {"@type": "Place", "name": t.get("start") or t["mesto"], "address": {"@type": "PostalAddress", "addressLocality": t["mesto"], "addressCountry": t["g"]["kod"].upper()}}, "url": t.get("link") or f"{cfg['adresa']}/{adresa_puta(t['url'], en)}"}
            t["rista"] = ristin_pecat(t, RT.get(iskustva.kljuc(t["slug"])), sled_r, {b["slug"]: b for b in T["blog"]}, en)
            blizu = sorted((x for x in trke if x is not t and x["drz"] == t["drz"]), key=lambda x: abs((x["datum"] - t["datum"]).days))[:3]
            dodaj(t["url"], "trka.html", next(x for x in (f"{t['ime']}{d} | {naz}" for d in ((': date, entry and where to stay', ': date and entry', '') if en else (': datum, prijava i smeštaj', ': datum i prijava', ''))) if len(x) <= 65 or ':' not in x[len(t['ime']):]),
                  f"{t['ime']}, {t['mesto']}, {t['tekst']}{'. Entry, places to stay, transport, food and sights.' if en else ' Prijava, smeštaj, prevoz, gde jesti i šta obići.'}",
                  t=t, blizu=blizu, slika_deljenja=None if pregled else f"/slike/{'race' if en else 'trka'}/{t['slug']}.jpg", ld=Markup(json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")) if t["potvrdjeno"] else None)
        if not pregled:                                   # održane trke: strana ostaje, sa pozivom da se dopiše iskustvo
            od = []
            for t in [na_jeziku(t, cfg, en, danas) for t in prosle]:
                k = iskustva.kljuc(t["slug"]); s = izvod.get(k); r = reg.get(k) or {}; m, g = t["datum"].month, t["datum"].year + 1
                t.update(kljuc=k, iskustva=s, kad=f"{t['datum']:%Y-%m}", sledeca=next((x for x in trke if iskustva.kljuc(x["slug"]) == k), None), vodic=t["vodic"] if t["grad"] in vodici else None,
                         ocekuje=(r["ceka"]["mesec_en"] if en else r["ceka"]["mesec"]) if r.get("ceka") else f"in {MONTHS[m - 1]} {g}" if en else f"u {MESEC_U[m - 1]} {g}.")
                od.append(t)
                dodaj(t["url"], "prosla.html", f"{t['ime']} | {naz}", _("%s je održana: %s. Iskustva trkača i sledeći datum.", t["ime"], t["tekst"]), t=t, slika_deljenja=f"/gradovi/{t['foto']['fajl']}" if t["foto"] else None,
                      blizu=sorted((x for x in trke if x["drz"] == t["drz"]), key=lambda x: x["datum"])[:3])
            ceka = [dict(naziv=en and o.get("naziv_en") or o["naziv"], grad=en and js_grad(o["grad"]) or o["grad"], mesec=o["mesec_en"] if en else o["mesec"], kljuc=iskustva.kljuc(slug(o["naziv"]))) for o in ocekuju]
            meseci = {}
            for t in od: meseci.setdefault((f"{MONTHS[t['datum'].month - 1]} {t['datum'].year}" if en else f"{MESECI[t['datum'].month - 1].capitalize()} {t['datum'].year}."), []).append(t)
            dodaj("prosle-trke/", "prosle.html", f"{_('Prošle trke')} | {naz}", _("Trčao si? Dodaj dva saveta za one koji idu sledeći put."), meseci=list(meseci.items()), ceka=ceka)
        if not pregled:                                   # „40 za 40“: svih 40 trka i priče koje su do sada objavljene
            pr = {b.get("izazov"): b for b in T["blog"] if b.get("izazov")}
            sledeca = {iskustva.kljuc(t["slug"]): t for t in reversed(trke)}      # najbliže sledeće izdanje iste trke
            red40 = [dict(x, prica=pr.get(x["br"]), sledeca=sledeca.get(x.get("trka")), drz=DRZAVE_EN.get(n, n) if en else n) for x in yml("podaci/izazov-40.yml") for n in [(drzave.IMENA | DRZAVE_PRIJAVA).get(x["drzava"], "")]]
            dodaj("40-za-40/", "izazov-40.html", f"{_('40 trka za 40. rođendan')} | {naz}", _("Četrdeset zvaničnih trka u jednoj godini, u sedam zemalja: spisak i priče."), red40=red40, price40=[pr[k] for k in sorted(pr)])
        if not pregled:
            poruke = yml("podaci/story-poruke.yml"); por, _n = podeli.poruka_nedelje(poruke, danas); vik = trke_za_story(sve_trke, danas, en, _); story[en] = (poruke, vik)
            dodaj("podeli/", "podeli.html", f"{_('Podeli sajt')} | {naz}", _("Slike za Story i link za slanje, da i drugi nađu svoju sledeću trku."), poruka=dict(vrsta=por["vrsta"], naslov=por["en" if en else "sr"]), vikend=vik and vik[0], god=danas.year - (danas.month < 3), v=danas.isocalendar()[1])
        if not pregled: dodaj("gde-sam-trcao/", "gde-sam-trcao.html", f"{_('Trka u svakoj zemlji Evrope')} | {naz}", _("Jedna trka u svakoj zemlji Evrope: mapa, gde sam trčao, šta je sledeće i koje zemlje ostaju."), slika_deljenja=f"/slike/deljenje-evropa{'-en' if en else ''}.jpg", **evropa(trke, sve_trke, T["blog"], danas, en, _))
        if serijal and not pregled: dodaj("moja-prica/", "moja-prica.html", f"{_('Moja trkačka priča')} | {naz}", _("Rista MajPipl u devet kratkih snimaka: od 800 metara i „umirem“ do maratona u Atini."), niz=serijal, sledece=sorted((t for t in trke if t["deo_sveta"] == "srbija" and t["potvrdjeno"] and t["datum"] > danas), key=lambda t: t["datum"])[:3], broj_zemalja=broj_istrcanih(), ukupno_zemalja=len(zemlje_evrope()["zemlje"]), slika_deljenja=f"/slike/deljenje-prica{'-en' if en else ''}.jpg")
        dodaj("blog/", "blog.html", f"{_('Priče sa trka')} | {naz}", _("Iskustva trkača: kakva je trka, gde odsesti i šta bi sledeći put uradili drugačije."), lista=[b for b in T["blog"] if not b["serijal"]], niz=serijal, broj_zemalja=broj_istrcanih(), ukupno_zemalja=len(zemlje_evrope()["zemlje"]))
        dodaj("podkast/", "podkast.html", f"{_('Podkast')} | {naz}", _("Razgovori sa trkačima o trkama, treninzima i putovanjima."), lista=T["podkast"])
        if P: dodaj("putovanja/", "putovanja.html", f"{_('Putovanja na trke')} | {naz}", _("Organizovana putovanja na trke: datumi, cene i link ka agenciji."), lista=P)
        dodaj("oprema/", "oprema.html", f"{_('Oprema i istraživanja')} | {naz}", _("Novi modeli, testovi i nauka o trčanju i ishrani."), lista=T["oprema"])
        if vesti["starije"]: dodaj("jos-vesti/", "jos-vesti.html", f"{_('Još vesti')} | {naz}", _("Starija testiranja, saveti i vesti iz sveta trčanja, po temama."))
        if T["gde-trcati"]: dodaj("gde-trcati/", "gde-trcati.html", f"{_('Gde trčati')} | {naz}", _("Staze i parkovi za trčanje: dužina, podloga i kako da stigneš."), lista=T["gde-trcati"])
        for v, sab in (("gde-trcati", "clanak.html"), ("blog", "clanak.html"), ("oprema", "clanak.html"), ("podkast", "epizoda.html")):
            for b in T[v]:
                if en and b["jezik"] != "en": continue
                niz = [x for x in serijal if x["serijal"] == b["serijal"] and x["jezik"] == ("en" if en else "sr")] if b["serijal"] else []
                ld = {"@context": "https://schema.org", "@type": "VideoObject", "name": f"{_('Moja trkačka priča')} {b['epizoda']}: {b['naslov']}", "description": b["opis"], "thumbnailUrl": cfg["adresa"] + b["slika"], "contentUrl": cfg["adresa"] + b["snimak"],
                      "uploadDate": f"{b['datum']}T08:00:00+01:00", "duration": f"PT{b['sekundi'] // 60}M{b['sekundi'] % 60}S", "inLanguage": "sr"} if b["snimak"] else None
                dodaj(b["url"], sab, f"{_('Moja trkačka priča') + ': ' if niz else ''}{b['naslov']} | {naz}", b["opis"], b=b, niz=niz, slika_deljenja=f"/slike/prica/{b['slug']}.jpg" if v == "blog" and not pregled else None, ld=Markup(json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")) if ld else None, vodici=(vd := [izvod[k] for k in dict.fromkeys(x["trka"] for x in sva_isk if x["b"]["slug"] == b["slug"]) if k in izvod]),
                      trke=[x["t"] for x in vd if x["t"]] if len(vd) > 2 else [t for t in trke if b["grad"] and t["grad"] == b["grad"] and not any(x["t"] is t for x in vd)][:3])
        dodaj("o-sajtu/", "o-sajtu.html", f"{_('O sajtu')} | {naz}", _("%s skuplja trke na jedno mesto i uz svaku dodaje ono što ti treba za put.", naz), fotke=fotke)
        if not pregled:
            dodaj("dodaj-na-telefon/", "dodaj-na-telefon.html", f"{_('Dodaj na telefon')} | {naz}", _("Kako da My Running People dodaš na početni ekran telefona i otvaraš ga kao aplikaciju."))
            dodaj("moja-sezona/", "sezona.html", f"{_('Moja sezona')} | {naz}", _("Sačuvaj trke, prati koliko je ostalo do starta i pošalji plan ekipi."))
            vr = lambda s: f"{s // 3600}:{s % 3600 // 60:02}:{s % 60:02}" if s >= 3600 else f"{s // 60}:{s % 60:02}"
            dodaj("kalkulator/", "kalkulator.html", f"{_('Kalkulator tempa')} | {naz}", _("Izračunaj tempo i prolazna vremena za 5 km, 10 km, polumaraton i maraton."),
                  tablica=[(vr(p), f"{3600 / p:.1f}" if en else f"{3600 / p:.1f}".replace(".", ","), [vr(int(p * k + .5)) for k in (5, 10, 21.0975, 42.195)]) for p in range(240, 481, 15)])
            dodaj("ideje/", "ideje.html", f"{_('Ideje za trku')} | {naz}", _("Ne znaš gde bi? Kreni od toga kakav put želiš. Spiskovi se svake noći prave iz kalendara."), lista=IDE)
            for s in ISK: dodaj(s["put"], "iskustvo.html", f"{s['naslov']} | {naz}", s["uvod"][:155], s=s)
            for x in IDE: dodaj(x["put"], "ideja.html", f"{x['naslov']} | {naz}", x["uvod"][:155], i=x, jos=[y for y in IDE[IDE.index(x) + 1:] + IDE[:IDE.index(x)]][:3])
            dodaj("ekipe/", "ekipe.html", f"{_('Ekipe za trčanje')} | {naz}", _("Klubovi i ekipe u Srbiji i regionu kojima možeš da se priključiš."), grupe=ekipe_na_jeziku(ekipe_sve, en))
            dodaj("prijavi-ekipu/", "prijavi-ekipu.html", f"{_('Prijavi ekipu')} | {naz}", _("Trčite zajedno i ima mesta za nove ljude? Upišite se, besplatno je."), drzave=[(k, DRZAVE_EN.get(n, n) if en else n) for k, n in EKIPE_DRZAVE.items()])
            ima_vodic = danas >= d(cfg["vodic_od"])
            dodaj("shop/", "shop.html", f"{_('MRP shop: vodič, pozadine i stikeri') if ima_vodic else _('MRP shop: besplatne pozadine i stikeri')} | {naz}", _("Vodič „Trči i putuj 2027“, pozadine za telefon i laptop, i stikeri. Sve besplatno.") if ima_vodic else _("Ponesi My Running People sa sobom. Za početak besplatno: pozadine za telefon i laptop, i stikeri."), ima_vodic=ima_vodic, ima_knjigu=knjiga_spremna(cfg, danas),
                  stikeri=[("broj", "MRP"), ("broj-crni", "MRP"), ("21", "21,1"), ("42", "42,2"), ("umirem", "800 metara i umirem."), ("ponovi", "Trči. Putuj. Ponovi."), ("jos-malo", "Još malo. Lažu te."), ("druzenje", "Trka je izgovor za druženje")])
            if knjiga_spremna(cfg, danas):                # knjiga o ishrani: uzorak i rezervacije
                dodaj("lagano-a-jako/", "knjiga.html", f"{_('Lagano, a jako: besplatan uzorak')} | {naz}", _("Proteinska ishrana za ljude koji trče. Preuzmi besplatan uzorak sa jelovnikom za prvu nedelju."), slika_deljenja=f"/knjiga/deljenje-{jez}.jpg")
            dodaj("napisi-pricu/", "napisi-pricu.html", f"{_('Napiši priču')} | {naz}", _("Podeli svoju trkačku priču i slike. Tvoje ime i Instagram stoje uz tekst."),
                  drzave=sorted([(k, DRZAVE_EN.get(v, v) if en else v) for k, v in DRZAVE_PRIJAVA.items()], key=lambda x: (x[0] != "rs", slug(x[1]))), meseci=MONTHS if en else [m.capitalize() for m in MESECI], godine=range(danas.year, danas.year - 11, -1), kategorije=iskustva.KATEGORIJE)
            dodaj("prijavi-trku/", "prijavi-trku.html", f"{_('Prijavi trku')} | {naz}", _("Organizuješ trku? Upiši je u kalendar, besplatno je."),
                  drzave=sorted([(k, DRZAVE_EN.get(v, v) if en else v) for k, v in DRZAVE_PRIJAVA.items()], key=lambda x: (x[0] != "rs", slug(x[1]))))
            if cfg.get("prijava"):
                dodaj("prijava/", "prijava.html", f"{_('Trke na mejl')} | {naz}", _("Jednom nedeljno: šta se trči ovog i sledećeg vikenda, za koje trke je vreme da se prijaviš, i po jedna priča ili ideja za put."))
                dodaj("odjava/", "odjava.html", f"{_('Odjava')} | {naz}", _("Upiši adresu i brišemo je sa spiska, zajedno sa imenom."))
                dodaj("privatnost/", "privatnost.html", f"{_('Privatnost')} | {naz}", _("Koje podatke čuvamo, zašto i kako da ih obrišeš."), ima_knjigu=knjiga_spremna(cfg, danas))
            dodaj("trke/", "teme.html", f"{_('Trke po temama')} | {naz}", _("Trke po zemlji, mesecu i dužini. Spiskovi se osvežavaju svake noći."), trke=trke)
            po = {t["slug"]: t for t in trke}
            for x in teme:
                l = [po[s] for s in x["kljuc"]]; n = x["naslov_en"] if en else x["naslov"]
                srodne = sorted((y for y in teme if y is not x), key=lambda y: -len(set(y["kljuc"]) & set(x["kljuc"])) / (len(y["kljuc"]) + len(x["kljuc"])))[:6]
                dodaj(x["put"], "tema.html", f"{n} | {naz}", _("%s: datumi, dužine, prijava, smeštaj i prevoz. Broj trka: %s.", n.rstrip("."), len(l)), n=n.rstrip("."), grupe=grupisi(l, en), trke=l, srodne=srodne)
            (v1, v2), izm = vikendi(danas), lambda a, b: [t for t in trke if t["datum"] <= b and t["kraj"] >= a]
            dodaj("trke/ovog-vikenda/", "vikend.html", f"{_('Trke ovog vikenda')} | {naz}", _("Šta se trči ovog i sledećeg vikenda, i za koje trke je vreme da se prijaviš."),
                  delovi=[(_("Ovog vikenda"), datum_tekst(*v1, en), izm(*v1)), (_("Sledećeg vikenda"), datum_tekst(*v2, en), izm(*v2)), (_("Još stižeš da se spremiš"), _("Polumaratoni i maratoni za 10 do 16 nedelja"), [t for t in trke if 70 <= (t["datum"] - danas).days <= 112 and ideje.nadohvat(t) and {"polu", "maraton"} & set(t["duz"])][:8])])
            for ime, g in vodici.items():
                ov = [t for t in trke if t["grad"] == ime]; op = (g.get("opis") or {}).get(jez); mesto = ov[0]["mesto"]; k = vreme["klima"].get(ime)
                mes = [dict(ime=(MONTHS if en else MESECI)[m][:3], maks=round(sum(x[0] for x in r) / len(r)), min=round(sum(x[1] for x in r) / len(r)), kisa=round(sum(x[2] for x in r) / len(r) * .304)) for m in range(12) for r in [k[m * 6:m * 6 + 6]]] if k else None
                znam = [dict(z, ime=z.get("naziv_en") or z["naziv"] if en else z["naziv"], url=u, foto=z.get("foto"), bez=not z.get("foto")) for z, (_n, u) in zip(g.get("znamenitosti", []), ov[0]["l"]["znam"])]
                dodaj(f"grad/{slug(ime)}/", "grad.html", f"{mesto}: {'running, sights and where to stay' if en else 'trke, šta obići i gde odsesti'} | {naz}", op["tekst"][:150] if op else _("%s za trkače: trke, vreme, znamenitosti i smeštaj.", mesto), mesto=mesto, drz=ov[0]["drz"], foto=g.get("foto"), op=op, znam=znam, ovde=ov, mes=mes, l=ov[0]["l"], ide=[p for p in P if p["grad"] == ime and not p["rasprodato"]])
        if not en: dodaj("404", "404.html", "Strana nije nađena", ""); nema = strane.pop("404")

    if pregled:
        css, skr = (K / "static/stil.css").read_text("utf-8"), (K / "static/sajt.js").read_text("utf-8")
        ids = [(p.strip("/").replace("/", "-") or "kalendar", "en" if p.startswith("en/") else "sr-Latn", Markup(h)) for p, h in strane.items()]
        Path(pregled).write_text(env.get_template("pregled.html").render(css=Markup(css), skripta=Markup(skr), strane=ids), "utf-8")
        return sve_trke, strane
    dist = K / "dist"; shutil.rmtree(dist, ignore_errors=True)
    shutil.copytree(K / "static", dist)
    if (K / "sadrzaj/slike").exists(): shutil.copytree(K / "sadrzaj/slike", dist / "slike")
    if danas >= d(cfg["vodic_od"]): shutil.copytree(K / "sadrzaj/vodici", dist / "vodici")
    if knjiga_spremna(cfg, danas): shutil.copytree(K / "sadrzaj/knjiga", dist / "knjiga")
    if (K / "podaci/slike").exists(): shutil.copytree(K / "podaci/slike", dist / "gradovi")
    napravi_male(male, dist)
    (dist / "velicine.json").write_text(json.dumps({"/" + f.relative_to(dist).as_posix(): f.stat().st_size for f in sorted(dist.rglob("*.mp4"))}), "utf-8")
    for put, html in strane.items():
        f = dist / put / "index.html"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(html, "utf-8")
    (dist / "404.html").write_text(nema, "utf-8")
    for t in sve_trke: (dist / t["url"] / "trka.ics").write_text(ics([t], cfg["adresa"]), "utf-8", newline="")
    for b in tekstovi["blog"]:                           # ista kartica za priče, da autor ima šta da podeli
        tr = next((reg[x["trka"]] for x in sva_isk if x["b"] is b and x["trka"] in reg), None) if sum(x["b"] is b for x in sva_isk) == 1 else None
        k = kartice.za_pricu(b, re.sub(r"^\d+\. ", "", tr["naziv"]) if tr else "", slika_price(cfg, b) or (gradovi.get(b["grad"]) or {}).get("foto"))
        kartice.napravi(k, dist / "slike/prica" / f"{b['slug']}.jpg"); kartice.napravi(k, dist / "slike/story" / f"prica-{b['slug']}.jpg", True)
    for en in (False, True):                             # slika kad se trka podeli, i slika za Story
        podeli.moja_prica(dist / "slike", en)
        podeli.nedeljne(dist / "slike/story/sajt", en, danas, *story[en])
        podeli.za_link(dist / "slike", en, len(sve_trke), len({t["g"].get("kod") for t in sve_trke}), [(round(t["g"]["lat"], 2), round(t["g"]["lon"], 2)) for t in sve_trke if t["g"].get("lat")], broj_istrcanih())
        podeli.napravi(dist / "slike/story/sajt", en, len(sve_trke), len({t["g"].get("kod") for t in sve_trke}), [(round(t["g"]["lat"], 2), round(t["g"]["lon"], 2)) for t in sve_trke if t["g"].get("lat")])
        for t in [na_jeziku(t, cfg, en, danas) for t in sve_trke]:
            kartice.napravi(t, dist / "slike" / ("race" if en else "trka") / f"{t['slug']}.jpg")
            if not en: kartice.napravi(t, dist / "slike/story" / f"{t['slug']}.jpg", True)
    (dist / "sve-trke.json").write_text(json.dumps([dict(slug=t["slug"], ime=t["naziv"], mesto=t["grad"], datum=str(t["datum"]), duzine=" / ".join(x.replace(" km", "") for x in t["distance"]), vreme=t.get("vreme") or "", start=t.get("start") or "", link=t.get("link") or "") for t in sve_trke], ensure_ascii=False), "utf-8")
    # koja prijava sa sajta je koja strana: server/mejl.js tek tada javlja organizatoru da je trka objavljena
    (dist / "prijave-trka.json").write_text(json.dumps({i[8:]: t["slug"] for t in sve_trke for i in t.get("prijave", []) if i.startswith("prijava:")}), "utf-8")
    (dist / "cekamo.json").write_text(json.dumps(cekamo_json(sve_trke, danas, jos), ensure_ascii=False), "utf-8")
    (dist / "price-trke.json").write_text(json.dumps([dict(k=k, n=r["naziv"], e=r.get("naziv_en") or "", g=r["grad"], h=gradovi.get(r["grad"], {}).get("en") or r["grad"], d=r.get("datum") or "") for k, r in reg.items()], ensure_ascii=False, separators=(",", ":")), "utf-8")      # za obrazac „Napiši priču“
    (dist / "kalendar.ics").write_text(ics(sve_trke, cfg["adresa"]), "utf-8", newline="")
    for en in (False, True):
        T = [na_jeziku(t, cfg, en, danas) for t in sve_trke]; (dist / ("en/races.xml" if en else "trke.xml")).write_text(rss_nedelje(T, cfg, danas, en), "utf-8")
        (dist / ("en/races.json" if en else "trke.json")).write_text(json.dumps({t["slug"]: dict(ime=t["ime"], datum=str(t["datum"]), kraj=str(t["kraj"]), tekst=t["tekst"], mesto=f"{t['mesto']}, {t['drz']}", put="/" + adresa_puta(t["url"], en), slika=t["malo"], duz=t["duz"], km=t["km"], **({"foto": f"{t['foto']['autor'][:40].strip()}, {t['foto']['licenca']}"} if t.get("foto") else {})) for t in T}, ensure_ascii=False), "utf-8")
    (dist / "gradovi.json").write_text(json.dumps({slug(t["grad"]): dict(en=t["g"]["en"], drzava=DRZAVE_EN.get(t["g"]["drzava"], t["g"]["drzava"]), lat=t["g"].get("lat"), lon=t["g"].get("lon")) for t in sve_trke}, ensure_ascii=False), "utf-8")
    (dist / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{cfg['adresa']}/{p}</loc></url>" for p in strane) + "</urlset>", "utf-8")
    for j, h in mejlovi.items(): (dist / "mejl" / j).mkdir(parents=True); (dist / "mejl" / j / "index.html").write_text(h, "utf-8")      # van mape sajta, sa oznakom noindex
    (dist / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {cfg['adresa']}/sitemap.xml\n", "utf-8")
    print(f"Gotovo: {len(sve_trke)} trka, {sum(map(len, tekstovi.values()))} tekstova i epizoda, {len(strane)} strana na dva jezika u dist/")
    return sve_trke, strane

TEME = {"patike": "Patike", "odeca": "Odeća i dodaci", "satovi": "Satovi i tehnika", "ishrana": "Ishrana", "trening": "Trening i zdravlje", "price": "Priče i trke"}
def trke_za_story(sve, danas, en, _):
    """Trke za sliku „Ovog vikenda se trči“: prvo Srbija i region. Od ponedeljka do nedelje ide vikend koji dolazi; ako tada nema bar dve trke, onda sledeći."""
    for (a, b), naslov in zip(vikendi(danas), ("Ovog vikenda se trči", "Sledećeg vikenda se trči")):
        t = [x for x in sve if x["datum"] <= b and x["kraj"] >= a and x["potvrdjeno"]]
        if len(t) < 2: continue
        red = {"rs": 0, "ba": 1, "me": 1, "hr": 1, "mk": 1, "si": 1, "ro": 2, "hu": 2, "bg": 2}; t = sorted(sorted(t, key=lambda x: (red.get(x["g"].get("kod"), 3), not ({"polu", "maraton"} & set(x["duz"]))))[:5], key=lambda x: x["datum"])
        svih = sum(x["datum"] <= b and x["kraj"] >= a and x["potvrdjeno"] for x in sve); n = [na_jeziku(x, yml("podesavanja.yml"), en, danas) for x in t]
        return _(naslov), [(f"{x['datum'].day}.{x['datum'].month}." if not en else f"{x['datum'].day}/{x['datum'].month}", x["ime"], x["mesto"] + (f", {x['drz']}" if x["drz"] and x["drz"] != x["mesto"] else "")) for x in n], svih
    return None

def mala_slika(u, male):
    """Za kartice: /gradovi/x.webp i /slike/... postaju /male/..., široke 720 px. Ostale adrese ostaju iste."""
    izvor = K / "podaci/slike" / u[9:] if u.startswith("/gradovi/") else K / "sadrzaj/slike" / u[7:] if u.startswith("/slike/") else None
    if not izvor or not izvor.is_file(): return u
    m = "/male/" + re.sub(r"\.\w+$", ".webp", u[1:]); male[m] = izvor; return m

def napravi_male(male, dist):
    from PIL import Image, ImageOps
    for u, izvor in male.items():
        kes = K / ".kes" / ("mala-" + hashlib.sha1(izvor.read_bytes()).hexdigest() + ".webp"); kes.parent.mkdir(exist_ok=True); cilj = dist / u[1:]; cilj.parent.mkdir(parents=True, exist_ok=True)
        if not kes.exists():
            with Image.open(izvor) as f: i = ImageOps.exif_transpose(f); icc = i.info.get("icc_profile"); i = i.convert("RGB"); i.thumbnail((720, 1280)); i.save(kes, quality=74, **({"icc_profile": icc} if icc else {}))
        shutil.copy(kes, cilj)

VESTI_DELOVI = ("vesti", "starije", "oprema", "ishrana", "povrede")
def vesti_na_srpskom(v):
    """Na srpskoj strani samo ono što ima srpski naslov (podaci/prevodi-vesti.yml), da niko ne naiđe na engleski naslov."""
    p = yml("podaci/prevodi-vesti.yml") or {}; o = {k: [dict(x, naslov=p[x["link"]]["n"], opis=p[x["link"]].get("o", "")) for x in v[k] if x["link"] in p] for k in VESTI_DELOVI}
    teme_vesti(o); return o

def sredi_vesti(v):
    for k in VESTI_DELOVI:
        v[k] = [dict(dict(opis="", tema="price", datum=""), **x) for x in v.get(k) or []]
    for x in v["vesti"] + v["starije"]: x["tema"] = x["tema"] if x["tema"] in TEME else "price"
    teme_vesti(v)

def teme_vesti(v):
    for kljuc, deo in (("teme", "vesti"), ("teme_starije", "starije")): v[kljuc] = [(k, n) for k, n in TEME.items() if any(x["tema"] == k for x in v[deo])]

def knjiga_spremna(cfg, danas):
    """Strana „Lagano, a jako“ postoji tek od datuma knjiga_od u podesavanja.yml. Prazno = nema je nigde na sajtu."""
    return bool(cfg.get("knjiga_od")) and danas >= d(cfg["knjiga_od"])

def destinacije(trke, vodici, en):
    """Gradovi sa bar jednom znamenitošću, za ljude koji ne trče: prvo oni sa najviše fotografija onoga što se obilazi."""
    prva = {}
    for t in trke: prva.setdefault(t["grad"], t)
    out = []
    for ime, g in vodici.items():
        z = g.get("znamenitosti") or []; t = prva.get(ime)
        if not z or not t: continue
        n = [x.get("naziv_en") or x["naziv"] if en else x["naziv"] for x in z]
        out.append(dict(put=f"grad/{slug(ime)}/", mesto=t["mesto"], drz=t["drz"], deo=t["deo_sveta"], malo=t["malo"], slika=f"/gradovi/{g['foto']['fajl']}" if g.get("foto") else "", znam=n[:3], broj=len(z), foto=sum(bool(x.get("foto")) for x in z),
                        trazi=" ".join([t["mesto"], ime, t["drz"], *n])))
    return sorted(out, key=lambda x: (not x["slika"], -x["foto"], -x["broj"], slug(x["mesto"])))

def js_grad(ime):
    g = js("podaci/gradovi.json").get(ime, {}); return g.get("prikaz_en") or g.get("en") or ime

if __name__ == "__main__":
    napravi(pregled=sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--pregled" else None)

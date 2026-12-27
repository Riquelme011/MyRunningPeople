"""Iskustva trkača: saveti iz priča, složeni po trci. Od njih sajt sam pravi strane u Idejama, izvod na strani trke i vodič za sledeću prijavu.
Izvor 1: kratka polja koja trkač popuni uz priču. Izvor 2: podaci/iskustva.yml, saveti izdvojeni iz teksta priče (tu je i engleski)."""
import re
from datetime import date, timedelta
KATEGORIJE = [("staza", "Kakva je staza", "The course"), ("start", "Do starta i nazad", "Getting to the start and back"), ("smestaj", "Gde spavati", "Where to stay"),
              ("hrana", "Gde jesti", "Where to eat"), ("savet", "Savet za sledeće", "Advice for next time")]

def kljuc(slug):
    """Ista trka iz godine u godinu: „12-krusevacki-polumaraton-2027“ i „krusevacki-polumaraton“ su jedno."""
    return re.sub(r"^(\d+-)+", "", re.sub(r"(-20\d\d)?(-2)*$", "", slug))

def registar(stare, buduce, ocekuju, gradovi, slug):
    """ključ -> naziv, grad, zemlja i sledeći datum. stare = sve upisane trke, i prošle; buduce = kalendar."""
    r = {}
    for t in stare: r[kljuc(slug(t["naziv"]))] = dict(naziv=t["naziv"], naziv_en=t.get("naziv_en") or "", grad=t["grad"], drzava=t.get("drzava") or gradovi.get(t["grad"], {}).get("kod", ""), slug="", datum="")
    for o in ocekuju: r[kljuc(slug(o["naziv"]))] = dict(naziv=o["naziv"], naziv_en=o.get("naziv_en") or "", grad=o["grad"], drzava=o.get("drzava") or gradovi.get(o["grad"], {}).get("kod", ""), slug="", datum="", ceka=o)
    for t in sorted(buduce, key=lambda t: t["datum"], reverse=True): r[kljuc(t["slug"])] = dict(naziv=t["naziv"], naziv_en=t.get("naziv_en") or "", grad=t["grad"], drzava=t["g"]["kod"], slug=t["slug"], datum=str(t["datum"]))
    return r

def iz_price(p, slug):
    """Polja uz poslatu priču."""
    if not (p.get("trka") and (p.get("trka_k") or p.get("nova"))): return None
    return dict(trka=p.get("trka_k") or kljuc(slug(p["trka"])), kad=p.get("kad") or "", opet=p.get("opet") or "", **{k: v for k, v in (p.get("saveti") or {}).items() if v})

def skupi(price, izdvojeno):
    """Lista (ključ trke, priča, saveti). Izdvojeno iz teksta dopunjuje ono što je trkač sam upisao, nikad ga ne menja."""
    po, out = {b["slug"]: b for b in price}, []
    for b in price:
        if b.get("isk"): out.append(dict(b["isk"], b=b))
    for x in izdvojeno:
        b = po.get(x["prica"])
        if not b: continue
        ima = next((o for o in out if o["b"] is b and o["trka"] == x["trka"]), None)
        if ima is None: out.append(dict({k: v for k, v in x.items() if k != "prica"}, b=b))
        else:
            for k, v in x.items():
                if k not in ("prica", "trka") and not ima.get(k): ima[k] = v
    return out

def jos_ocekuju(sva, reg, nove, danas, meseci, months):
    """Trka iz priče koja nema budući datum sama ulazi u „Čekamo datum“, ako znamo mesec. nove = podaci koje je autor dao za trku koje nema kod nas."""
    out, bilo = [], set()
    for x in sva:
        k, r = x["trka"], reg.get(x["trka"]) or nove.get(x["trka"]); m = re.fullmatch(r"(20\d\d)-(\d\d)", str(x.get("kad") or ""))
        if not r or r.get("slug") or r.get("ceka") or k in bilo or not m: continue
        bilo.add(k); g, m = int(m[1]) + 1, int(m[2]); kraj = lambda g: date(g + m // 12, m % 12 + 1, 1) - timedelta(1)
        while kraj(g) < danas: g += 1
        out.append(dict(naziv=r["naziv"], naziv_en=r.get("naziv_en") or "", grad=r["grad"], drzava=r["drzava"], mesec=f"u {meseci[m - 1]} {g}.", mesec_en=f"in {months[m - 1]} {g}", do=kraj(g)))
    return out

def napravi(sva, reg, trke, en, gradovi):
    """Vraća (strane, po_trci). trke su na traženom jeziku; strana postoji kad o trci ima bar dva saveta."""
    po = {}
    for x in sva: po.setdefault(x["trka"], []).append(x)
    sledeca = {}
    for t in trke: sledeca.setdefault(kljuc(t["slug"]), t)
    strane, izvod = [], {}
    for k, lista in po.items():
        r = reg.get(k)
        if not r: continue
        t, g = sledeca.get(k), gradovi.get(r["grad"], {})
        ime = t["ime"] if t else (r["naziv_en"] if en and r["naziv_en"] else r["naziv"]); ime = re.sub(r"^\d+\.\s*|\s*20\d\d\.?$|^\d+(st|nd|rd|th)\s+", "", ime)
        redovi = []
        for kat, n, ne in KATEGORIJE:
            s = [dict(tekst=(x.get(kat + "_en") if en else None) or x[kat], orig=en and not x.get(kat + "_en"), ko=x["b"]["autor"], b=x["b"], kad=str(x.get("kad") or "")[:4]) for x in lista if x.get(kat)]
            if s: redovi.append(dict(ime=ne if en else n, saveti=s))
        price = list({x["b"]["slug"]: x["b"] for x in lista}.values()); broj = sum(len(x["saveti"]) for x in redovi); foto = g.get("foto")
        glasali = [x["opet"] for x in lista if x.get("opet") in ("da", "ne")]
        s = dict(kljuc=k, put=f"ideje/iskustva-{k}/", ime=ime, grad=(g.get("prikaz_en") or g.get("en") or r["grad"]) if en else r["grad"], redovi=redovi, broj=broj, price=price, opet=(glasali.count("da"), len(glasali)), t=t, ceka=r.get("ceka"),
                 naslov=f"{ime}: runners' experience" if en else f"{ime}: iskustva trkača", slika=next((b["slika"] for b in price if b["slika"] and not b["serijal"]), "") or (f"/gradovi/{foto['fajl']}" if foto else ""), foto=None,
                 uvod=("What the race is really like, from people who ran it: " if en else "Kakva je trka zaista, iz prve ruke: ") + ", ".join(x["ime"].lower() for x in redovi) + ".")
        izvod[k] = s
        if broj >= 2: strane.append(s)
    strane.sort(key=lambda s: (-len(s["price"]), -s["broj"], s["ime"])); return strane, izvod

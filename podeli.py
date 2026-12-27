"""Slike za Story kojima se deli ceo sajt, 1080x1920. Broj trka i mapa se osvežavaju svake noći; gotove slike su u .kes/."""
import hashlib, math, re, shutil
from PIL import Image, ImageDraw
from kartice import K, B, M, TAMNA, ZUTA, BELA, SIVA, slova, logo, prelomi
VERZIJA, W, H, X0 = "3", 1080, 1920, 84
# Instagram pokriva oko 250 px gore i 340 px dole. Prostor oko y=1400-1540 je prazan, za stiker sa linkom.

def oblik(n, jedan, dva, pet): return jedan if n % 10 == 1 and n % 100 != 11 else dva if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else pet

def mapa(im, y0, vis, tacke):
    z, i, s = -128, 156, 71.5; k = W / ((i - z) / 360); q = 3
    X = lambda o: (o - z) / 360 * k
    Y = lambda a: (math.log(math.tan(math.pi / 4 + s * math.pi / 360)) - math.log(math.tan(math.pi / 4 + a * math.pi / 360))) / (2 * math.pi) * k
    p = dict(re.findall(r'<path class="([^"]+)" d="([^"]+)"', (K / "static/mapa.svg").read_text()))["kopno"]; m = Image.new("L", (W * q, vis * q)); d = ImageDraw.Draw(m)
    dx, dy = -(z + 180) / 360 * k, -(.5 - math.log(math.tan(math.pi / 4 + s * math.pi / 360)) / (2 * math.pi)) * k
    for g in re.finditer(r"M(-?\d+) (-?\d+)l([^MZz]*)", p):
        b = [int(v) for v in re.findall(r"-?\d+", g[3])]; x, y = int(g[1]), int(g[2]); t = [(x, y)]
        for a, c in zip(b[::2], b[1::2]): x += a; y += c; t.append((x, y))
        t = [((a / 1e6 * k + dx) * q, (c / 1e6 * k + dy) * q) for a, c in t]
        if len(t) > 2: d.polygon(t, fill=255)
    im.paste("#4b3d35", (0, y0), m.resize((W, vis), Image.LANCZOS))
    c = Image.new("L", (W * q, vis * q)); o = Image.new("L", c.size)
    for lat, lon in tacke:
        x, y = X(lon) * q, Y(lat) * q
        ImageDraw.Draw(o).ellipse((x - 8 * q, y - 8 * q, x + 8 * q, y + 8 * q), fill=255); ImageDraw.Draw(c).ellipse((x - 6 * q, y - 6 * q, x + 6 * q, y + 6 * q), fill=255)
    im.paste(TAMNA, (0, y0), o.resize((W, vis), Image.LANCZOS)); im.paste(ZUTA, (0, y0), c.resize((W, vis), Image.LANCZOS))

def redovi(d, x, y, tekst, f, boja, korak):
    for r in tekst.split("\n"): d.text((x, y), r, font=f, fill=boja); y += korak
    return y

def potpis(im, d, y, tamna=True):
    if tamna: l = logo(430); im.paste(l, (X0, y), l)
    f = slova(B, 62); s = "myrunningpeople.com"; y += 104 if tamna else 0
    d.rounded_rectangle((X0 - (0 if tamna else 0), y, X0 + f.getlength(s) + 56, y + 96), 14, fill=ZUTA if tamna else TAMNA); d.text((X0 + 28, y + 9), s, font=f, fill=TAMNA if tamna else ZUTA)

def crtaj(vrsta, en, trka, zemalja, tacke):
    im = Image.new("RGB", (W, H), ZUTA if vrsta == "ponovi" else TAMNA); d = ImageDraw.Draw(im)
    if vrsta == "mapa":
        redovi(d, X0, 262, "Where will\nyou run next?" if en else "Gde trčiš\nsledeće?", slova(B, 166), BELA, 160)
        mapa(im, 640, 560, tacke)
        a = f"{trka} races in {zemalja} countries" if en else f"{trka} {oblik(trka, 'trka', 'trke', 'trka')} u {zemalja} {oblik(zemalja, 'zemlji', 'zemlje', 'zemalja')}"
        d.text((X0, 1216), a, font=slova(B, 92), fill=ZUTA)
        redovi(d, X0, 1330, "Entry, a place to stay and what to see." if en else "Prijava, smeštaj i šta da obiđeš.", slova(M, 46), BELA, 58)
    elif vrsta == "ponovi":
        x = Image.new("RGBA", (W, H))
        for r in range(150, 1500, 62): ImageDraw.Draw(x).ellipse((W - r, 1500 - r, W + r, 1500 + r), outline=(34, 21, 18, 60), width=5)
        im.paste(x, (0, 0), x); d = ImageDraw.Draw(im)
        redovi(d, X0 - 6, 262, "Run.\nTravel.\nRepeat." if en else "Trči.\nPutuj.\nPonovi.", slova(B, 280), TAMNA, 262)
        redovi(d, X0, 1130, "A race calendar, stories from\nrunners and ideas for a trip." if en else "Kalendar trka, priče trkača\ni ideje za put.", slova(M, 56), TAMNA, 72)
    else:
        redovi(d, X0, 262, "My next race" if en else "Moja sledeća trka", slova(B, 130), BELA, 150)
        d.rounded_rectangle((X0, 480, W - X0, 1250), 28, fill=BELA)
        for cx in (X0 + 60, W - X0 - 60): d.ellipse((cx - 16, 524, cx + 16, 556), fill=TAMNA)
        for n, t in enumerate(("Race", "When", "Distance", "With") if en else ("Trka", "Kada", "Dužina", "Sa kim")):
            y = 610 + n * 158; d.text((X0 + 50, y), t, font=slova(M, 42), fill="#655c57"); d.line((X0 + 50, y + 122, W - X0 - 50, y + 122), fill=TAMNA, width=4)
        d.text((X0, 1282), "And yours? Pick it here:" if en else "A tvoja? Izaberi je ovde:", font=slova(B, 80), fill=ZUTA)
    potpis(im, d, 1572 if vrsta == "ponovi" else 1470, vrsta != "ponovi") if vrsta == "ponovi" else potpis(im, d, 1440)
    return im

def za_link(put, en, trka, zemalja, tacke, moje):
    """Slika 1200x630 koja se vidi kad se link pošalje u Viber, WhatsApp, Instagram ili na Facebook."""
    put.mkdir(parents=True, exist_ok=True); tacke = sorted(set(tacke)); kes = K / ".kes" / ("link-" + hashlib.sha1(repr([VERZIJA, en, trka, zemalja, tacke]).encode()).hexdigest() + ".jpg"); kes.parent.mkdir(exist_ok=True); j = "-en" if en else ""
    if not kes.exists():
        x = Image.new("RGB", (W, H), TAMNA); mapa(x, 0, 560, tacke); im = Image.new("RGB", (1200, 630), TAMNA); im.paste(x.crop((0, 0, W, 560)).resize((1200, 622), Image.LANCZOS), (0, 8))
        sen = Image.new("L", (1200, 1)); sen.putdata([max(0, min(255, round(255 * (1 - (q - 430) / 150)))) for q in range(1200)]); im.paste(TAMNA, (0, 0), sen.resize((1200, 630)))
        d = ImageDraw.Draw(im); l = logo(330); im.paste(l, (56, 52), l)
        redovi(d, 56, 158, "Where will\nyou run next?" if en else "Gde trčiš\nsledeće?", slova(B, 118), BELA, 116)
        a = f"{trka} races in {zemalja} countries" if en else f"{trka} {oblik(trka, 'trka', 'trke', 'trka')} u {zemalja} {oblik(zemalja, 'zemlji', 'zemlje', 'zemalja')}"
        d.text((56, 414), a, font=slova(B, 58), fill=ZUTA); d.text((56, 496), "Entry, a place to stay, how to get there" if en else "Prijava, smeštaj i kako do trke", font=slova(M, 32), fill=BELA); d.text((56, 550), "myrunningpeople.com", font=slova(M, 28), fill=SIVA)
        im.save(kes, quality=88)
    shutil.copy(kes, put / f"deljenje{j}.jpg")
    im = Image.new("RGB", (1200, 630), ZUTA); x = Image.new("RGBA", im.size)
    for r in range(90, 1000, 46): ImageDraw.Draw(x).ellipse((1060 - r, 560 - r, 1060 + r, 560 + r), outline=(34, 21, 18, 60), width=4)
    im.paste(x, (0, 0), x); d = ImageDraw.Draw(im); redovi(d, 56, 60, "A race in every\nEuropean country" if en else "Trka u svakoj\nzemlji Evrope", slova(B, 116), TAMNA, 114)
    d.text((50, 300), str(moje), font=slova(B, 230), fill=TAMNA); w = slova(B, 230).getlength(str(moje)); redovi(d, 50 + w + 26, 410, "countries\nso far" if en else f"{oblik(moje, 'zemlja', 'zemlje', 'zemalja')}\ndo sada", slova(B, 62), TAMNA, 62); d.text((56, 566), "Rista MajPipl, myrunningpeople.com", font=slova(M, 28), fill=TAMNA)
    im.save(put / f"deljenje-evropa{j}.jpg", quality=88)

def moja_prica(put, en):
    """Slike za /moja-prica/: 1200x630 uz link i 1080x1920 za Story. Fotografija je kadar iz druge epizode, bez natpisa."""
    j = "-en" if en else ""; (put / "story/sajt").mkdir(parents=True, exist_ok=True)
    f = Image.open(K / "sadrzaj/slike/moja-trkacka-prica/2.jpg").convert("RGB"); naslov = "My running\nstory" if en else "Moja trkačka\npriča"
    pod = "From 800 metres to\nthe Athens Marathon" if en else "Od 800 metara do\nmaratona u Atini"; ep = "9 short videos" if en else "9 kratkih snimaka"
    im = Image.new("RGB", (1200, 630), TAMNA); im.paste(f.crop((140, 214, 540, 656)).resize((570, 630), Image.LANCZOS), (630, 0)); d = ImageDraw.Draw(im); d.rectangle((622, 0, 630, 630), fill=ZUTA)
    l = logo(330); im.paste(l, (52, 48), l); redovi(d, 52, 138, naslov, slova(B, 112), BELA, 108); redovi(d, 52, 398, pod, slova(B, 52), ZUTA, 56); d.text((52, 546), f"Rista MajPipl, {ep}", font=slova(M, 32), fill=BELA)
    im.save(put / f"deljenje-prica{j}.jpg", quality=88)
    im = Image.new("RGB", (W, H), TAMNA); im.paste(f.crop((6, 246, 570, 643)).resize((W, 760), Image.LANCZOS), (0, 0)); d = ImageDraw.Draw(im); d.rectangle((0, 760, W, 770), fill=ZUTA)
    redovi(d, X0, 796, naslov, slova(B, 170), BELA, 164); redovi(d, X0, 1172, pod, slova(B, 76), ZUTA, 80); potpis(im, d, 1400)
    im.save(put / "story/sajt" / f"moja-prica{j}.jpg", quality=88)

VRSTE = ("mapa", "moja-trka", "ponovi")
def napravi(put, en, trka, zemalja, tacke):
    put.mkdir(parents=True, exist_ok=True); tacke = sorted(set(tacke))
    for v in VRSTE:
        kes = K / ".kes" / ("sajt-" + hashlib.sha1(repr([VERZIJA, v, en] + ([trka, zemalja, tacke] if v == "mapa" else [])).encode()).hexdigest() + ".jpg"); kes.parent.mkdir(exist_ok=True)
        if not kes.exists(): crtaj(v, en, trka, zemalja, tacke).save(kes, quality=88)
        shutil.copy(kes, put / f"{v}{'-en' if en else ''}.jpg")
    with Image.open(put / f"mapa{'-en' if en else ''}.jpg") as f: f.resize((252, 448), Image.LANCZOS).save(put / f"mala{'-en' if en else ''}.jpg", quality=82)

# ---------- menja se svake nedelje
PRVA = __import__("datetime").date(2026, 12, 28)
def poruka_nedelje(spisak, danas): return spisak[max(0, (danas - PRVA).days // 7) % len(spisak)], max(0, (danas - PRVA).days // 7)

def crtaj_poruku(p, en, n):
    j = "en" if en else "sr"; red = p.get("redovi_en" if en else "redovi") or []; zuta = p["vrsta"] == "tekst" and n % 2 == 0
    im = Image.new("RGB", (W, H), ZUTA if zuta else TAMNA); d = ImageDraw.Draw(im)
    if p["vrsta"] == "tekst":
        x = Image.new("RGBA", (W, H)); boja = (34, 21, 18, 60) if zuta else (255, 217, 26, 60); cx, cy = (W, 1500) if n % 4 < 2 else (0, 1560)
        for r in range(150, 1700, 62): ImageDraw.Draw(x).ellipse((cx - r, cy - r, cx + r, cy + r), outline=boja, width=5)
        im.paste(x, (0, 0), x); d = ImageDraw.Draw(im); y = 290
        for i, rec in enumerate(re.split(r"(?<=\.) ", p[j])):
            f, linije, v = prelomi(rec, W - 2 * X0, range(210, 110, -10), 4 if len(rec) > 18 else 2)
            for l in linije: d.text((X0, y), l, font=f, fill=(TAMNA if zuta else BELA) if i == 0 else (TAMNA if zuta else ZUTA)); y += v * .98
            y += 40
    else:
        f, linije, v = prelomi(p[j], W - 2 * X0, range(150, 90, -6), 2); y = 256
        for l in linije: d.text((X0, y), l, font=f, fill=BELA); y += v
        y += 50; kor = min(158 if p["vrsta"] == "popuni" else 128, (1330 - y - 100) // len(red)); dno = y + 100 + kor * len(red); d.rounded_rectangle((X0, y, W - X0, dno), 28, fill=BELA)
        for cx in (X0 + 56, W - X0 - 56): d.ellipse((cx - 14, y + 32, cx + 14, y + 60), fill=TAMNA)
        for i, t in enumerate(red):
            q = y + 84 + i * kor
            if p["vrsta"] == "popuni": d.text((X0 + 50, q), t, font=slova(M, 42), fill="#655c57"); d.line((X0 + 50, q + kor - 34, W - X0 - 50, q + kor - 34), fill=TAMNA, width=4)
            else: d.rounded_rectangle((X0 + 50, q + 10, X0 + 122, q + 82), 12, outline=TAMNA, width=6); d.text((X0 + 156, q + 8), t, font=slova(B, 62), fill=TAMNA)
        if dno < 1320: d.text((X0, dno + 28), ("And you?" if en else "A ti?"), font=slova(B, 72), fill=ZUTA)
    potpis(im, d, 1572 if zuta else 1440, not zuta); return im

def crtaj_vikend(naslov, trke, ukupno, en):
    im = Image.new("RGB", (W, H), TAMNA); d = ImageDraw.Draw(im); f, linije, v = prelomi(naslov, W - 2 * X0, range(166, 100, -6), 2); y = 256
    for l in linije: d.text((X0, y), l, font=f, fill=BELA); y += v
    y += 44
    for dan, ime, gde in trke:
        d.rounded_rectangle((X0, y, X0 + 150, y + 128), 14, fill=ZUTA); s = slova(B, 72); d.text((X0 + 75, y + 60), dan, font=s, fill=TAMNA, anchor="mm")
        f, l, v = prelomi(ime, W - 2 * X0 - 184, range(54, 38, -2), 1); d.text((X0 + 184, y + 6), l[0], font=f, fill=BELA); f, l, v = prelomi(gde, W - 2 * X0 - 184, range(36, 26, -2), 1); q = slova(M, 34)
        while q.getlength(gde) > W - 2 * X0 - 184: gde = gde[:-2].rstrip("…") + "…"
        d.text((X0 + 184, y + 72), gde, font=q, fill=SIVA); y += 158
    jos = ukupno - len(trke)
    if jos > 0: d.text((X0, y + 6), f"and {jos} more" if en else f"i još {jos}", font=slova(B, 64), fill=ZUTA)
    potpis(im, d, 1440); return im

def sacuvaj(kljuc, crtez, cilj):
    kes = K / ".kes" / ("nedelja-" + hashlib.sha1(repr([VERZIJA, kljuc]).encode()).hexdigest() + ".jpg"); kes.parent.mkdir(exist_ok=True); cilj.parent.mkdir(parents=True, exist_ok=True)
    if not kes.exists(): crtez().save(kes, quality=88)
    shutil.copy(kes, cilj)

def nedeljne(put, en, danas, spisak, vikend):
    p, n = poruka_nedelje(spisak, danas); j = "-en" if en else ""; sacuvaj([p, en, n % 4], lambda: crtaj_poruku(p, en, n), put / f"nedelja{j}.jpg")
    if vikend: sacuvaj([vikend, en], lambda: crtaj_vikend(*vikend, en), put / f"vikend{j}.jpg")

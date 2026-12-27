"""Slike za Story kojima se deli ceo sajt, 1080x1920. Broj trka i mapa se osvežavaju svake noći; gotove slike su u .kes/."""
import hashlib, math, re, shutil
from PIL import Image, ImageDraw
from kartice import K, B, M, TAMNA, ZUTA, BELA, SIVA, slova, logo, prelomi
VERZIJA, W, H, X0 = "2", 1080, 1920, 84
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

VRSTE = ("mapa", "moja-trka", "ponovi")
def napravi(put, en, trka, zemalja, tacke):
    put.mkdir(parents=True, exist_ok=True); tacke = sorted(set(tacke))
    for v in VRSTE:
        kes = K / ".kes" / ("sajt-" + hashlib.sha1(repr([VERZIJA, v, en] + ([trka, zemalja, tacke] if v == "mapa" else [])).encode()).hexdigest() + ".jpg"); kes.parent.mkdir(exist_ok=True)
        if not kes.exists(): crtaj(v, en, trka, zemalja, tacke).save(kes, quality=88)
        shutil.copy(kes, put / f"{v}{'-en' if en else ''}.jpg")

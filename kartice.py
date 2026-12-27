"""Slika za deljenje (1200x630) i slika za Story (1080x1920) za svaku trku. Pravi ih sajt.py, a gotove čuva u .kes/ da ih ne crta ponovo."""
import hashlib, math, re, shutil
from io import BytesIO
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
K = Path(__file__).parent; TAMNA, ZUTA, BELA, SIVA, VERZIJA = "#221512", "#ffd91a", "#ffffff", "#c9beb4", "1"

@lru_cache(None)
def slova(ime, v): return ImageFont.truetype(str(K / "alat/fontovi" / ime), v)
B, M = "BarlowCondensed-Bold.ttf", "Barlow-Medium.ttf"

@lru_cache(None)
def logo(s):
    x = Image.open(K / "static/logo-mejl.png").convert("RGBA"); return x.resize((s, round(x.height * s / x.width)), Image.LANCZOS)

@lru_cache(None)
def okvir(story):
    """Tamna površina sa žutim linijama, kao na početnoj strani. Ista je za sve trke, pa se crta jednom."""
    w, h = (1080, 1920) if story else (1200, 630); s = 2; m = Image.new("L", (w * s, h * s)); linije = Image.new("L", m.size)
    def tacke(o):
        if story: return [(x * s, (900 - o - 90 * math.sin(math.pi * x / w)) * s) for x in range(-10, w + 11, 10)]
        return [((600 - o + 75 * math.sin(math.pi * y / h) - 60 * (y / h) ** 2) * s, y * s) for y in range(-10, h + 11, 10)]
    ImageDraw.Draw(m).polygon(tacke(0) + ([(w * s, h * s), (0, h * s)] if story else [(0, h * s), (0, 0)]), fill=255)
    for o in (0, -26, -52) if story else (0, 26, 52): ImageDraw.Draw(linije).line(tacke(o), fill=255, width=5 * s, joint="curve")
    return m.resize((w, h), Image.LANCZOS), linije.resize((w, h), Image.LANCZOS)

def prelomi(tekst, sirina, visine, redova):
    """Najveća slova sa kojima naziv staje u zadati broj redova."""
    for v in visine:
        f, redovi = slova(B, v), [""]
        for rec in re.sub(r"(?<!\S)(\w|na|do) ", "\\1\u00a0", tekst).split(" "):      # „u“, „i“, „na“ ne ostaju sami na kraju reda
            p = (redovi[-1] + " " + rec).strip()
            if f.getlength(p) <= sirina: redovi[-1] = p
            else: redovi.append(rec)
        if len(redovi) <= redova and all(f.getlength(r) <= sirina for r in redovi): return f, redovi, v
    while f.getlength(redovi[redova - 1] + "…") > sirina: redovi[redova - 1] = redovi[redova - 1][:-1]
    return f, redovi[:redova - 1] + [redovi[redova - 1] + "…"], v

CIR = dict(zip("абвгдђежзијклмнопрстћуфхцчшйщыэ", "a b v g d đ e ž z i j k l m n o p r s t ć u f h c č š j šč y e".split())) | {"љ": "lj", "њ": "nj", "џ": "dž", "ю": "ju", "я": "ja", "ь": "", "ъ": ""}
def latinicom(s): return "".join((CIR[c.lower()].capitalize() if c != c.lower() else CIR[c]) if c.lower() in CIR else c for c in s)
def ima_slova(s): return all(slova(M, 20).getmask(c).getbbox() != None and bytes(slova(M, 20).getmask(c)) != bytes(slova(M, 20).getmask("\uffff")) for c in s if not c.isspace())

def nacrtaj(t, story):
    w, h = (1080, 1920) if story else (1200, 630); im = Image.new("RGB", (w, h), TAMNA); d = ImageDraw.Draw(im); foto = t["foto"]; maska, linije = okvir(story)
    if foto:
        with Image.open(BytesIO(foto["bajtovi"]) if foto.get("bajtovi") else K / "podaci/slike" / foto["fajl"]) as f:
            f = ImageOps.exif_transpose(f)
            polje = (0, 0, w, 910) if story else (530, 0, w, h); im.paste(ImageOps.fit(f.convert("RGB"), (polje[2] - polje[0], polje[3] - polje[1]), Image.LANCZOS, centering=(.5, .35 if foto.get("bajtovi") else .5)), polje[:2])
    else:
        im.paste(ZUTA, (0, 0, w, h)); x = Image.new("RGBA", (w, h)); cx, cy = (w // 2, 420) if story else (1210, 300)
        for r in range(60, 900, 46): ImageDraw.Draw(x).ellipse((cx - r, cy - r, cx + r, cy + r), outline=(34, 21, 18, 90), width=3)
        im.paste(x, (0, 0), x)
    im.paste(TAMNA, (0, 0), maska); im.paste(ZUTA, (0, 0), linije)
    x0 = 72 if story else 56; f, redovi, v = prelomi(t["ime"], w - 2 * x0 if story else 490, range(118, 60, -6) if story else range(76, 40, -4), 3)
    mesto = f"{t['mesto']}, {t['drz']}" if t["drz"] and t["drz"] != t["mesto"] else t["mesto"]; duz = " / ".join(x.replace(" km", "") for x in t["distance"][:5]); duz = duz and duz + " km"
    pod = [(t["tekst"], B, 62 if story else 42, ZUTA)] + ([(mesto, M, 44 if story else 28, BELA)] if mesto else []) + ([(duz, M, 40 if story else 26, SIVA)] if duz else [])
    if story: y = 975
    else: y = 122 + max(0, (400 - len(redovi) * v * 1.04 - sum(q[2] * 1.4 for q in pod)) / 2)
    for r in redovi: d.text((x0, y), r, font=f, fill=BELA); y += v * 1.04
    y += 22
    for tekst, font, vel, boja in pod:
        while slova(font, vel).getlength(tekst) > (w - 2 * x0 if story else 500) and vel > 18: vel -= 2
        d.text((x0, y), tekst, font=slova(font, vel), fill=boja); y += vel * 1.4
    l = logo(430 if story else 290)
    if story: im.paste(l, (x0, int(min(y + 60, 1690))), l)
    else: im.paste(l, (x0, 46), l); d.text((x0, 560), "myrunningpeople.com", font=slova(M, 24), fill=SIVA)
    if foto and foto.get("autor"):                          # licence traže ime autora uz sliku
        autor = latinicom(foto["autor"]).replace(" ,", ","); s = f"Foto: {autor if ima_slova(autor) else 'Wikimedia Commons'}, {foto['licenca']}"[:90]; q = slova(M, 20 if story else 16); a = q.getlength(s); vis = 32 if story else 26
        gore = 250 if story else h - vis; d.rectangle((w - a - 24, gore, w, gore + vis), fill=TAMNA); d.text((w - a - 12, gore + 3), s, font=q, fill=BELA)
    return im

def za_pricu(b, trka, foto):
    """Priča ima istu karticu kao trka: naslov, ko piše i sa koje trke. foto: {bajtovi} za sliku autora ili fotografija grada."""
    return dict(ime=b["naslov"], tekst=f"Piše {b['autor']}", mesto="" if (trka or b["grad"]) == b["naslov"] else trka or b["grad"], drz="", distance=[], foto=foto)

def napravi(t, put, story=False):
    kljuc = [VERZIJA, story, t["ime"], t["tekst"], t["mesto"], t["drz"], t["distance"], t["foto"] and (hashlib.sha1(t["foto"]["bajtovi"]).hexdigest() if t["foto"].get("bajtovi") else [t["foto"][k] for k in ("fajl", "autor", "licenca")]), t["foto"] and not t["foto"].get("bajtovi") and (K / "podaci/slike" / t["foto"]["fajl"]).stat().st_size]
    kes = K / ".kes" / (hashlib.sha1(repr(kljuc).encode()).hexdigest() + ".jpg"); kes.parent.mkdir(exist_ok=True)
    if not kes.exists(): nacrtaj(t, story).save(kes, quality=84)
    put.parent.mkdir(parents=True, exist_ok=True); shutil.copy(kes, put)

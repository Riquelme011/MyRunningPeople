"""Pravi pozadine, stikere i list za štampu za MRP shop. Pokreće se ručno: python3 alat/shop.py FOLDER_SA_FONTOM
Font: npm pack @fontsource/barlow-condensed (900 italic). Rezultat ide u static/shop/."""
import base64, re, sys, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
K = Path(__file__).resolve().parent.parent; OUT = K / "static/shop"; F = Path(sys.argv[1]); OUT.mkdir(exist_ok=True)
FONT = "".join(f"@font-face{{font-family:B;font-weight:800;font-style:italic;src:url(data:font/woff2;base64,{base64.b64encode((F / f'barlow-condensed-{s}-800-italic.woff2').read_bytes()).decode()});unicode-range:{r}}}" for s, r in (("latin", "U+0000-00FF,U+2013-201E"), ("latin-ext", "U+0100-02AF")))
logo = (K / "static/logo.svg").read_text(); grupe = re.findall(r"<g transform[^>]*>.*?</g>", logo, re.S); BROJ = grupe[0]
OSTATAK = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", logo, flags=re.S).replace(BROJ, "")
Z, C, B = "#ffd91a", "#221512", "#fff"
LIN = re.search(r"<svg[^>]*>(.*)</svg>", (K / "static/linije.svg").read_text(), re.S)[1]

def broj(x, y, w, obrnuto=False):                      # startni broj, 90 x 74 u originalu
    b = BROJ.replace(Z, "#A").replace("#221512", "#C").replace("#15100e", "#C")
    b = b.replace("#A", C).replace("#C", Z) if obrnuto else b.replace("#A", Z).replace("#C", C)
    s = w / 90; return f'<g transform="translate({x - w / 2} {y - 37 * s}) scale({s}) translate(-2 -3.5)">{b}</g>'
def tekst(x, y, v, t, boja, sidro="middle"): return f'<text x="{x}" y="{y}" font-family="B" font-weight="800" font-style="italic" font-size="{v}" fill="{boja}" text-anchor="{sidro}">{t}</text>'
def linije(w, h, boja, prov, n=900): return f'<defs><pattern id="l" width="900" height="900" patternUnits="userSpaceOnUse" patternTransform="scale({n / 900})">{LIN}</pattern></defs>'.replace("<path ", f'<path fill="none" stroke="{boja}" ') + f'<rect width="{w}" height="{h}" fill="url(#l)" opacity="{prov}"/>'
def staza(w, h, boja, deb, razmak, br, cx, cy, r0): return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r0 + i * razmak}" fill="none" stroke="{boja}" stroke-width="{deb}"/>' for i in range(br))
def svg(w, h, telo, stil=""): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{telo}</svg>'

def pozadine(w, h):
    tel = h > w; cx = w / 2; cy = h * (.56 if tel else .5); m = w if tel else h; b = m * (.52 if tel else .42); p = lambda f: f'<rect width="{w}" height="{h}" fill="{f}"/>'
    v = m * (.17 if tel else .2)
    return {
        "mapa": p(C) + linije(w, h, Z, .3, m * .95) + broj(cx, cy, b),
        "staza": p(Z) + staza(w, h, C, m * .006, m * .085, 9, w * (1.05 if tel else .98), h * (.06 if tel else 1.05), m * .34) + broj(w * (.5 if tel else .3), h * (.68 if tel else .46), b, True),
        "bela": p(B) + linije(w, h, "#a88a10", .4, m * .95) + broj(cx, cy, b * .8, True),
        "ponovi": p(C) + staza(w, h, Z, m * .004, m * .06, 8, 0, h, m * (.14 if tel else .3)).replace("<circle", '<circle opacity=".55"') + "".join(tekst(w * .1 if tel else w * .52, h * (.42 if tel else .32) + i * v * .98, v, t, Z if i == 2 else B, "start") for i, t in enumerate(["Trči.", "Putuj.", "Ponovi."])) + broj(w * .1 + m * .09 if tel else w * .52 + m * .08, h * .42 + v * 2.7 if tel else h * .32 + v * 2.75, m * .16),
    }
def nalepnica(t1, t2="", pod=C, slova=Z, v=300, v2=150, y1=360, y2=530):    # u rasporedu 1000 x 760
    return IVICA + f'<rect x="60" y="60" width="880" height="640" rx="90" fill="{pod}"/>' + tekst(500, y1, v, t1, slova) + tekst(500, y2, v2, t2, B if pod == C else C) + f'<text x="500" y="640" font-family="B" font-weight="800" font-style="italic" font-size="50" letter-spacing="5" fill="{slova}" text-anchor="middle">MY RUNNING PEOPLE</text>'
def znak(obrnuto): return '<rect x="66" y="22" width="868" height="716" rx="104" fill="#fff"/>' + broj(500, 380, 778, obrnuto)
IVICA = '<rect x="22" y="22" width="956" height="716" rx="124" fill="#fff"/>'
STIKERI = {                                                # ime: (crtež, oblik ivice)
    "broj": znak(False), "broj-crni": znak(True),
    "21": nalepnica("21,1", "KILOMETAR", v=360), "42": nalepnica("42,2", "KILOMETRA", Z, C, v=360),
    "umirem": nalepnica("800 metara", "i umirem.", v=180, v2=180), "ponovi": nalepnica("Trči. Putuj.", "Ponovi.", Z, C, v=185, v2=185),
    "jos-malo": nalepnica("Još malo.", "Lažu te.", v=230, v2=190), "druzenje": nalepnica("Trka je izgovor", "za druženje", Z, C, v=150, v2=165),
}

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); g = b.new_page()
        def slikaj(s, w, h, f, providno=False):
            g.set_viewport_size(dict(width=w, height=h)); g.set_content(f"<style>{FONT}*{{margin:0}}svg{{display:block}}</style>{s}"); g.evaluate("document.fonts.ready"); g.wait_for_timeout(250); g.screenshot(path=str(f), omit_background=providno)
        for ime, w, h in (("telefon", 1440, 3120), ("laptop", 3840, 2160)):
            for k, telo in pozadine(w, h).items():
                f = OUT / f"mrp-{k}-{ime}.png"; slikaj(svg(w, h, telo), w, h, f); i = Image.open(f).convert("RGB"); i.quantize(128, method=Image.Quantize.MEDIANCUT, dither=0).save(f)
                m = i.resize((300, 650) if ime == "telefon" else (800, 450), Image.LANCZOS); m.save(OUT / f"mrp-{k}-{ime}-mala.webp", quality=86)
        for k, telo in STIKERI.items():
            f = OUT / f"mrp-stiker-{k}.png"; slikaj(svg(1500, 1140, f'<g transform="scale(1.5)">{telo}</g>'), 1500, 1140, f, True); Image.open(f).resize((500, 380), Image.LANCZOS).save(OUT / f"mrp-stiker-{k}-mala.webp", quality=88)
        # A4 list: 8 stikera od 85 x 64,6 mm sa tankom linijom za sečenje
        kut = "".join(f'<svg viewBox="0 0 1000 760" style="width:85mm;height:64.6mm">{t.replace('fill="#fff"/>', 'fill="#fff" stroke="#bbb" stroke-width="3"/>', 1)}</svg>' for t in STIKERI.values())
        g.set_content(f"<style>{FONT}@page{{size:A4;margin:0}}*{{margin:0}}body{{display:grid;grid-template-columns:85mm 85mm;gap:4mm 8mm;justify-content:center;align-content:center;height:296mm}}svg{{display:block}}</style>{kut}"); g.wait_for_timeout(300); g.pdf(path=str(OUT / "mrp-stikeri-za-stampu.pdf"), format="A4", print_background=True); b.close()
    with zipfile.ZipFile(OUT / "mrp-paket.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.glob("mrp-*")):
            if f.suffix in (".png", ".pdf"): z.write(f, f.name)
main()

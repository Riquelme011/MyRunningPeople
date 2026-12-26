"""Jednom pravi static/mapa.svg iz Natural Earth podataka (javno vlasništvo), iz npm paketa world-atlas.
   python3 alati/napravi_mapu.py <countries-50m.json>
   Sporne granice su isprekidane. Projekcija je Merkatorova, svet je širok 1000 jedinica."""
import json, math, sys
from collections import defaultdict
T = json.load(open(sys.argv[1])); s, p = T["transform"]["scale"], T["transform"]["translate"]
def proj(lon, lat):
    lat = max(-58, min(78, lat)); return ((lon + 180) / 360 * 1000, (0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)) * 1000)
def tolerancija(lon, lat):
    if 10 < lon < 32 and 36 < lat < 50: return .012
    if -13 < lon < 45 and 33 < lat < 72: return .045
    return .3
def dp(t, eps):
    if len(t) < 3: return t
    drzi = {0, len(t) - 1}; stek = [(0, len(t) - 1)]
    while stek:
        a, b = stek.pop(); (x1, y1), (x2, y2) = t[a], t[b]; L = math.hypot(x2 - x1, y2 - y1); naj, kad = 0, None
        for i in range(a + 1, b):
            x, y = t[i]; r = abs((y2 - y1) * x - (x2 - x1) * y + x2 * y1 - y2 * x1) / L if L else math.hypot(x - x1, y - y1)
            if r > naj: naj, kad = r, i
        if naj > eps: drzi.add(kad); stek += [(a, kad), (kad, b)]
    return [t[i] for i in sorted(drzi)]
lukovi, sredine = [], []
for a in T["arcs"]:
    x = y = 0; g = []
    for dx, dy in a: x += dx; y += dy; g.append((x * s[0] + p[0], y * s[1] + p[1]))
    lukovi.append(dp([proj(*t) for t in g], min(tolerancija(*t) for t in g))); sredine.append(g[len(g) // 2])
ko = defaultdict(set); prsteni = []
for z in T["objects"]["countries"]["geometries"]:
    if z["type"] is None or z["properties"]["name"] == "Antarctica": continue
    for poly in (z["arcs"] if z["type"] == "MultiPolygon" else [z["arcs"]]):
        for r in poly:
            prsteni.append(r)
            for i in r: ko[i if i >= 0 else ~i].add(z["properties"]["name"])
f = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
def put(t, zatvori=False):
    c = [(round(x * 1000), round(y * 1000)) for x, y in t]; o = [f"M{c[0][0]} {c[0][1]}l"]       # celi brojevi i razlike: upola manji fajl
    for (a, b), (x, y) in zip(c, c[1:]):
        dx, dy = str(x - a), str(y - b); o.append((" " if o[-1][-1] != "l" and dx[0] != "-" else "") + dx + ("" if dy[0] == "-" else " ") + dy)
    return "".join(o) + ("Z" if zatvori else "")
kopno = []
for r in prsteni:
    t = []
    for i in r: l = lukovi[i] if i >= 0 else lukovi[~i][::-1]; t += l if not t else l[1:]
    for i in range(1, len(t)):                         # Rusija i Fidži prelaze 180. meridijan
        while t[i][0] - t[i-1][0] > 500: t[i] = (t[i][0] - 1000, t[i][1])
        while t[i][0] - t[i-1][0] < -500: t[i] = (t[i][0] + 1000, t[i][1])
    o = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(t, t[1:] + t[:1]))) / 2
    lon = t[0][0] * .36 - 180
    if len(t) > 3 and o > (.004 if -13 < lon < 45 else .35): kopno.append(put(t, True))
SPORNE = [{"Kosovo", "Serbia"}, {"Cyprus", "N. Cyprus"}, {"Morocco", "W. Sahara"}, {"Somalia", "Somaliland"}]
krim = lambda m: 32 < m[0] < 36 and 45.7 < m[1] < 46.4
gran = {False: [], True: []}
for i, z in ko.items():
    if len(z) == 2: gran[z in SPORNE or (z == {"Ukraine", "Russia"} and krim(sredine[i]))].append(put(lukovi[i]))
print("sporne:", [sorted(z) for i, z in ko.items() if len(z) == 2 and (z in SPORNE or (z == {"Ukraine", "Russia"} and krim(sredine[i])))])
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="450 280 150 100"><g transform="scale(.001)"><path class="kopno" d="{"".join(kopno)}"/><path class="granice" d="{"".join(gran[False])}"/><path class="granice sporne" d="{"".join(gran[True])}"/></g></svg>'
open("static/mapa.svg", "w").write(svg); print(len(svg) // 1024, "KB")

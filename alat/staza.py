"""GPX sa Strave → crtež staze uz priču.  python3 alat/staza.py fajl.gpx slug-priče [km]
Pravi podaci/staze/<slug-priče>.json: samo linija, visina i zbir. Puls, kadenca, tačni sati i ime se NE upisuju, a GPX se ne čuva u repou (javan je).
Posle toga po želji dopiši "mesta": [[naziv, naziv_en, širina, dužina, "levo|desno|gore|dole"], ...] da se vidi kuda staza ide,
i "krak": [od km, do km, tekst, tekst_en, strana] za deo staze o kom priča govori (npr. promašeno skretanje).
Ako trčanje kreće od nečije kuće, prvo skrati početak u Stravi."""
import json, math, re, sys
from datetime import datetime
from pathlib import Path

def km(a, b):
    r = math.pi / 180
    return 6371 * math.hypot((b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r), (b[0] - a[0]) * r)

def prosek(v, n):
    return [sum(v[max(0, i - n):i + n + 1]) / len(v[max(0, i - n):i + n + 1]) for i in range(len(v))]

def procitaj(gpx, zvanicno=None):
    P = []
    for lat, lon, telo in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">(.*?)</trkpt>', gpx, re.S):
        e, t = re.search(r"<ele>([-\d.]+)", telo), re.search(r"<time>([^<]+)", telo)
        P.append((float(lat), float(lon), float(e[1]) if e else 0, datetime.fromisoformat(t[1].replace("Z", "+00:00")) if t else None))
    d = [0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + km(a, b))
    visine = [p[2] for p in P]
    if km(P[0], P[-1]) < .2:                              # start i cilj su na istom mestu: sat (barometar) usput „otpliva“, pa se razlika ravnomerno ispravlja
        r = visine[-1] - visine[0]; visine = [v - r * x / d[-1] for v, x in zip(visine, d)]
    vis = prosek(visine, 6)
    sirovo = visine; uspon, dno = 0, sirovo[0]                                # uspon se broji tek kad pređe 2 m, da šum merača ne pravi brda
    for v in sirovo:
        if v > dno + 2: uspon += v - dno; dno = v
        elif v < dno: dno = v
    def na(x):
        i = next((i for i, y in enumerate(d) if y >= x), len(d) - 1)
        return i
    N = 260; idx = sorted({na(d[-1] * i / N) for i in range(N + 1)} | {0, len(P) - 1})
    s = (P[-1][3] - P[0][3]).total_seconds() if P[0][3] and P[-1][3] else 0
    return dict(km=zvanicno or round(d[-1], 1), minuta=round(s / 60), uspon=round(uspon), linija=[[round(P[i][0], 5), round(P[i][1], 5)] for i in idx],
                profil=[[round(d[i], 2), round(vis[i])] for i in idx][::2] + [[round(d[-1], 2), round(vis[-1])]], oznake=[[k, *(round(c, 5) for c in P[na(k)][:2])] for k in range(5, int(d[-1]) + 1, 5) if d[-1] - k > 1])

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "podaci/staze"; out.mkdir(exist_ok=True)
    r = procitaj(Path(sys.argv[1]).read_text("utf-8"), float(sys.argv[3]) if len(sys.argv) > 3 else None); f = out / f"{sys.argv[2]}.json"
    if f.exists(): r |= {k: v for k, v in json.loads(f.read_text("utf-8")).items() if k in ("mesta", "krak")}
    f.write_text(json.dumps(r, ensure_ascii=False), "utf-8"); print(f, {k: r[k] for k in ("km", "minuta", "uspon")}, "visina", min(p[1] for p in r["profil"]), max(p[1] for p in r["profil"]))

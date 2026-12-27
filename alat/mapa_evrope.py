"""Iz static/mapa.svg izdvaja Evropu za stranu „Gde sam trčao“ (static/mapa-evropa.svg). Pokreće se ručno: python3 alat/mapa_evrope.py"""
import math, re
from pathlib import Path
K = Path(__file__).resolve().parent.parent; s = (K / "static/mapa.svg").read_text()
X = lambda o: (o + 180) / 360 * 1e6
Y = lambda a: (.5 - math.log(math.tan(math.pi / 4 + a * math.pi / 360)) / (2 * math.pi)) * 1e6
Z, J, I, S = -12.5, 29.5, 37, 71.3                       # isto kao MAPA40 u sajt.py
x0, x1, y0, y1 = X(Z), X(I), Y(S), Y(J)
def deo(d):
    out = []
    for m in re.finditer(r"M(-?\d+) (-?\d+)l([^MZz]*)([Zz]?)", d):
        b = [int(v) for v in re.findall(r"-?\d+", m[3])]; x, y = int(m[1]), int(m[2]); t = [(x, y)]
        for dx, dy in zip(b[::2], b[1::2]): x += dx; y += dy; t.append((x, y))
        if max(p[0] for p in t) < x0 or min(p[0] for p in t) > x1 or max(p[1] for p in t) < y0 or min(p[1] for p in t) > y1: continue
        q = [t[0]]
        for p in t[1:]:
            if abs(p[0] - q[-1][0]) + abs(p[1] - q[-1][1]) > 220 or p is t[-1]: q.append(p)
        r = [(round((a - x0) / 100), round((c - y0) / 100)) for a, c in q]
        out.append(f"M{r[0][0]} {r[0][1]}l" + "".join(f"{c - a} {e - b} " for (a, b), (c, e) in zip(r, r[1:])).strip() + ("z" if m[4] else ""))
    return "".join(out)
p = dict(re.findall(r'<path class="([^"]+)" d="([^"]+)"', s)); w, h = round((x1 - x0) / 100), round((y1 - y0) / 100)
(K / "static/mapa-evropa.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" fill="#15100e"/><path fill="#4b3d35" d="{deo(p["kopno"])}"/><g fill="none" stroke="#8a7869" stroke-width="2.4" stroke-linejoin="round"><path d="{deo(p["granice"])}"/><path stroke-dasharray="7 7" d="{deo(p["granice sporne"])}"/></g></svg>')
print(w, h, (K / "static/mapa-evropa.svg").stat().st_size)

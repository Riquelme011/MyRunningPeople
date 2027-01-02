"""Ispisuje vesti i radove iz Opreme koji još nemaju srpski naslov u podaci/prevodi-vesti.yml. Sa --ocisti briše prevode kojih više nema u oprema.json."""
import json, sys, yaml
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "podaci"; v = json.loads((P / "oprema.json").read_text()); f = P / "prevodi-vesti.yml"; ima = yaml.safe_load(f.read_text()) or {}
svi = {x["link"]: x for k in ("vesti", "starije", "oprema", "ishrana", "povrede") for x in v.get(k) or []}
if "--ocisti" in sys.argv:
    red = [r for r in f.read_text().splitlines() if r.startswith("#") or not r.strip() or next(iter(yaml.safe_load(r))) in svi]; f.write_text("\n".join(red) + "\n")
for l, x in svi.items():
    if l not in ima: print(json.dumps(dict(link=l, naslov=x["naslov"], opis=x.get("opis", ""), izvor=x["izvor"]), ensure_ascii=False))

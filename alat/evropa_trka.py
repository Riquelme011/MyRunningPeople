"""Dodaje istrčanu trku u podaci/zemlje.json (strana „Trka u svakoj zemlji Evrope“).
python3 alat/evropa_trka.py KOD "grad sr" "grad en" GGGG-MM-DD "naziv trke" km
U fajl ide samo ovo: naziv, grad, datum i dužina. Vreme, ruta i link ka Stravi se ne upisuju."""
import json, sys
from datetime import date
from pathlib import Path
F = Path(__file__).resolve().parent.parent / "podaci/zemlje.json"

def dodaj(j, kod, grad_sr, grad_en, datum, naziv, km):
    """Vraća kratku poruku, ili None ako je ta trka već upisana."""
    if date.fromisoformat(datum) > date.today() and __name__ == "__main__": raise SystemExit("Datum je u budućnosti.")
    z = next((z for z in j["zemlje"] if z["kod"] == kod.upper()), None)
    if not z: raise SystemExit(f"{kod} nije među {len(j['zemlje'])} zemalja. Pitaj Ristu.")
    if any(t["datum"] == datum for t in z.get("trke", [])) or datum in z.get("upisano", []): return None
    j["ponovo"] = [p for p in j.get("ponovo", []) if not (p["kod"] == z["kod"] and p["datum"] == datum)]
    nova = z["status"] != "istrcano"
    if nova:
        for k in ("grad_sr", "grad_en", "datum", "distanca", "napomena_sr", "napomena_en"): z.pop(k, None)
        z.update(status="istrcano", prvi_grad_sr=grad_sr, prvi_grad_en=grad_en, prvi_datum=datum, trke=[])
    if "broj_trka" in z: z["broj_trka"] += 1; z.setdefault("upisano", []).append(datum)      # Srbija: čuva se samo broj
    else: z["trke"] = sorted(z["trke"] + [dict(naziv=naziv, datum=datum, km=round(float(km), 1))], key=lambda t: t["datum"])
    j["azurirano"] = str(date.today()); n = sum(x["status"] == "istrcano" for x in j["zemlje"])
    return f"{z['naziv_sr']} dodata, {n}/{len(j['zemlje'])}" if nova else f"{z['naziv_sr']}: nova trka, ostaje {n}/{len(j['zemlje'])}"

if __name__ == "__main__":
    if len(sys.argv) != 7: raise SystemExit(__doc__)
    j = json.loads(F.read_text("utf-8")); p = dodaj(j, *sys.argv[1:])
    if p: F.write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(p or "Već upisano, ništa nije menjano.")

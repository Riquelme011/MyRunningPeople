"""Od brojeva sa sajta pravi podatke za jutarnji dashboard. Poziva ga zakazani zadatak:
python3 alat/dashboard.py sirovo.json zakljucci.json izlaz [stari_dani.json] [strava_clanova]
sirovo.json je tačan odgovor sa adrese /izvestaj/<ključ>; zakljucci.json je lista {tip, tekst, razlog, datum}, tip: zakljucak, predlog ili uradjeno."""
import datetime as dt, hashlib, json, sys
from pathlib import Path


def napravi(o, zakljucci, stari=(), strava=None):
    kontrola = o.pop('kontrola')
    if hashlib.sha256(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:12] != kontrola:
        raise SystemExit('GREŠKA: brojevi nisu tačno prepisani sa sajta (kontrola se ne slaže).')
    p, danas = o['posete'], dt.date.fromisoformat(o['danas'])
    povezano = p['stanje'] == 'ok'
    dani = {r['dan']: r for r in stari}
    for d, pregledi, posete in p.get('dani', []):
        if d >= '2026-12-27':                      # brojač je uključen 27. 12. 2026; pre toga nema podataka
            s = dani.get(d, {})                     # Cloudflare s vremenom zaokružuje stare dane, pa ostaje veći zapisan broj
            dani[d] = {'dan': d, 'pregledi': max(pregledi, s.get('pregledi', 0)), 'posete': max(posete, s.get('posete', 0)), 'prijave': s.get('prijave', 0)}
    for d, n in o['mejl']['poDanu']:
        if d in dani: dani[d]['prijave'] = n
    red = sorted(dani.values(), key=lambda r: r['dan'])
    def zbir(polje, od, do): return sum(r[polje] for r in red if str(danas - dt.timedelta(od)) <= r['dan'] <= str(danas - dt.timedelta(do)))
    prethodni = sum(1 for r in red if str(danas - dt.timedelta(14)) <= r['dan'] <= str(danas - dt.timedelta(8)))
    brojevi = {'danas': o['danas'], 'povezano': povezano, 'posete_juce': zbir('posete', 1, 1), 'pregledi_juce': zbir('pregledi', 1, 1), 'posete_7': zbir('posete', 7, 1), 'pregledi_7': zbir('pregledi', 7, 1),
               'posete_pre': zbir('posete', 14, 8) if prethodni == 7 else None, 'prijave_ukupno': o['mejl']['ukupno'], 'prijave_7': sum(n for d, n in o['mejl']['poDanu'] if d >= str(danas - dt.timedelta(7))),
               'ceka': sum(o['ceka'].values()), 'strava': strava}
    if not povezano: brojevi.update({k: None for k in ('posete_juce', 'pregledi_juce', 'posete_7', 'pregledi_7', 'posete_pre')})
    detalji = [{'grupa': g, 'ime': r[0], 'juce': r[1], 'sedam': r[2], 'posete_7': r[3], 'pre': r[4]} for g in ('delovi', 'strane', 'izvori', 'zemlje', 'uredjaji') for r in p.get(g, [])]
    return {'dani': red, 'detalji': detalji, 'brojevi': [brojevi], 'zakljucci': zakljucci}


if __name__ == '__main__':
    a = sys.argv[1:]; citaj = lambda f: json.loads(Path(f).read_text('utf-8'))
    stari = citaj(a[3]) if len(a) > 3 and a[3] != '-' else []
    out = napravi(citaj(a[0]), citaj(a[1]), stari['rows'] if isinstance(stari, dict) else stari, int(a[4]) if len(a) > 4 else None)
    Path(a[2]).mkdir(parents=True, exist_ok=True)
    for ime, r in out.items(): Path(a[2], ime + '.json').write_text(json.dumps({'rows': r}, ensure_ascii=False), 'utf-8')
    print(json.dumps(out['brojevi'][0], ensure_ascii=False))

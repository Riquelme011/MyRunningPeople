"""Od brojeva sa sajta pravi podatke za jutarnji dashboard. Poziva ga zakazani zadatak:
python3 alat/dashboard.py sirovo.json zakljucci.json izlaz [stari_dani.json]
sirovo.json je tačan odgovor sa adrese /izvestaj/<ključ>?danas=1 (bez ?danas=1 nema dana koji još traje, pa se danas.json ne pravi); zakljucci.json je lista {tip, tekst, razlog, datum}, tip: zakljucak, predlog ili uradjeno."""
import datetime as dt, hashlib, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo


ZEMLJE = {'RS': 'Srbija', 'HR': 'Hrvatska', 'BA': 'BiH', 'ME': 'Crna Gora', 'SI': 'Slovenija', 'MK': 'Severna Makedonija', 'HU': 'Mađarska', 'RO': 'Rumunija', 'BG': 'Bugarska', 'AT': 'Austrija', 'DE': 'Nemačka', 'CH': 'Švajcarska', 'US': 'SAD', 'GB': 'Velika Britanija', 'IT': 'Italija', 'FR': 'Francuska', 'SK': 'Slovačka', 'CZ': 'Češka', 'GR': 'Grčka', 'PL': 'Poljska', 'NL': 'Holandija', 'SE': 'Švedska'}
IZVORI = {'instagram': 'Instagram', 'tiktok': 'TikTok', 'google': 'Google', 'facebook': 'Facebook', 'strava': 'Strava', 'bing': 'Bing', 'duckduckgo': 'DuckDuckGo', 'chatgpt': 'ChatGPT', 'yahoo': 'Yahoo', 'whatsapp': 'WhatsApp'}


def lepse(grupa, ime):
    if grupa == 'zemlje': return ZEMLJE.get(ime, ime)
    if grupa == 'uredjaji': return {'mobile': 'Telefon', 'desktop': 'Računar', 'tablet': 'Tablet'}.get(ime, ime)
    if grupa == 'izvori':
        if ime.endswith('myrunningpeople.com'): return None          # prelazak sa strane na stranu, nije izvor
        return 'Direktno ili nepoznato' if ime == '(direktno)' else next((v for k, v in IZVORI.items() if k in ime), ime)
    return ime


def do_sada(o, presek):
    """Dan koji još traje. Stoji odvojeno i ne ulazi u zbirove. Prvi red je uvek ukupno, ostali su po grupama."""
    t, red = o['posete']['danas'], lambda g, ime, pregledi, posete: {'grupa': g, 'ime': ime, 'pregledi': pregledi, 'posete': posete}
    u = t['ukupno'][0] if t['ukupno'] else [o['danas'], 0, 0]
    out = [{**red('ukupno', 'Ukupno', u[1], u[2]), 'dan': o['danas'], 'presek': presek, 'prijave': dict(o['mejl']['poDanu']).get(o['danas'], 0)}]
    for g in ('izvori', 'strane'):
        z = {}
        for ime, pregledi, posete in t[g]:
            ime = lepse(g, ime)
            if not ime: continue
            x = z.setdefault(ime, red(g, ime, 0, 0)); x['pregledi'] += pregledi; x['posete'] += posete
        out += sorted(z.values(), key=lambda x: -x['posete' if g == 'izvori' else 'pregledi'])[:8]
    return out


def napravi(o, zakljucci, stari=(), presek=None):
    kontrola = o.pop('kontrola')
    if hashlib.sha256(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:12] != kontrola:
        raise SystemExit('GREŠKA: brojevi nisu tačno prepisani sa sajta (kontrola se ne slaže).')
    p, danas = o['posete'], dt.date.fromisoformat(o['danas'])
    povezano = p['stanje'] == 'ok'
    dani = {r['dan']: r for r in stari}
    for d, pregledi, posete in p.get('dani', []):
        if d >= '2026-12-27':                      # brojač je uključen 27. 12. 2026; pre toga nema podataka
            if d in dani and d < str(danas - dt.timedelta(14)): continue     # Cloudflare starije dane zaokružuje, pa ostaje ranije zapisan broj
            dani[d] = {'dan': d, 'pregledi': pregledi, 'posete': posete, 'prijave': dani.get(d, {}).get('prijave', 0)}
    for d, n in o['mejl']['poDanu']:
        if d in dani: dani[d]['prijave'] = n
    red = sorted(dani.values(), key=lambda r: r['dan'])
    def zbir(polje, od, do): return sum(r[polje] for r in red if str(danas - dt.timedelta(od)) <= r['dan'] <= str(danas - dt.timedelta(do)))
    prethodni = sum(1 for r in red if str(danas - dt.timedelta(14)) <= r['dan'] <= str(danas - dt.timedelta(8)))
    brojevi = {'danas': o['danas'], 'povezano': povezano, 'posete_juce': zbir('posete', 1, 1), 'pregledi_juce': zbir('pregledi', 1, 1), 'posete_7': zbir('posete', 7, 1), 'pregledi_7': zbir('pregledi', 7, 1),
               'posete_pre': zbir('posete', 14, 8) if prethodni == 7 else None, 'prijave_ukupno': o['mejl']['ukupno'], 'prijave_7': sum(n for d, n in o['mejl']['poDanu'] if d >= str(danas - dt.timedelta(7))),
               'ceka': sum(o['ceka'].values())}
    if not povezano: brojevi.update({k: None for k in ('posete_juce', 'pregledi_juce', 'posete_7', 'pregledi_7', 'posete_pre')})
    detalji = {}
    for g in ('delovi', 'strane', 'izvori', 'zemlje', 'uredjaji'):
        for r in p.get(g, []):
            ime = lepse(g, r[0])
            if not ime: continue
            x = detalji.setdefault((g, ime), {'grupa': g, 'ime': ime, 'juce': 0, 'sedam': 0, 'posete_7': 0, 'pre': 0 if prethodni == 7 else None})
            for polje, n in zip(('juce', 'sedam', 'posete_7', 'pre'), r[1:]):
                if x[polje] is not None: x[polje] += n
    detalji = sorted(detalji.values(), key=lambda x: -x['sedam'])
    out = {'dani': red, 'detalji': detalji, 'brojevi': [brojevi], 'zakljucci': zakljucci}
    if povezano and p.get('danas'): out['danas'] = do_sada(o, presek or dt.datetime.now(ZoneInfo('Europe/Belgrade')).strftime('%H:%M'))
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; citaj = lambda f: json.loads(Path(f).read_text('utf-8'))
    stari = citaj(a[3]) if len(a) > 3 and a[3] != '-' else []
    out = napravi(citaj(a[0]), citaj(a[1]), stari['rows'] if isinstance(stari, dict) else stari)
    Path(a[2]).mkdir(parents=True, exist_ok=True)
    for ime, r in out.items(): Path(a[2], ime + '.json').write_text(json.dumps({'rows': r}, ensure_ascii=False), 'utf-8')
    print(json.dumps(out['brojevi'][0], ensure_ascii=False))

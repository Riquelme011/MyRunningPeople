import hashlib, json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent.parent / 'alat'))
from dashboard import napravi

def odgovor():
    o = {'danas': '2027-01-10', 'mejl': {'ukupno': 5, 'engleski': 1, 'poDanu': [['2027-01-09', 2]], 'slanjeUkljuceno': False}, 'ceka': {'trke': 1, 'dopune': 2},
         'posete': {'stanje': 'ok', 'dani': [['2026-12-20', 0, 0]] + [[f'2027-01-{d:02}', 20, 10] for d in range(1, 10)], 'strane': [['/', 5, 9, 4, 3]], 'izvori': [], 'zemlje': [], 'uredjaji': [], 'delovi': [['Početna', 5, 9, 4, 3]]}}
    return {**o, 'kontrola': hashlib.sha256(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:12]}

def test_zbirovi_i_istorija():
    r = napravi(odgovor(), [], [{'dan': '2027-01-01', 'pregledi': 50, 'posete': 30, 'prijave': 1}], 14)
    b = r['brojevi'][0]
    assert (b['posete_juce'], b['posete_7'], b['posete_pre'], b['ceka'], b['prijave_7'], b['strava']) == (10, 70, None, 3, 2, 14)
    assert r['dani'][0] == {'dan': '2027-01-01', 'pregledi': 50, 'posete': 30, 'prijave': 1} and r['dani'][-1]['prijave'] == 2

def test_pogresno_prepisano():
    o = odgovor(); o['posete']['dani'][3][1] = 21
    with pytest.raises(SystemExit): napravi(o, [])

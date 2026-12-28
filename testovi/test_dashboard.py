import hashlib, json, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent.parent / 'alat'))
from dashboard import napravi

def odgovor():
    o = {'danas': '2027-01-10', 'mejl': {'ukupno': 5, 'engleski': 1, 'poDanu': [['2027-01-09', 2]], 'slanjeUkljuceno': False}, 'ceka': {'trke': 1, 'dopune': 2},
         'posete': {'stanje': 'ok', 'dani': [['2026-12-20', 0, 0], ['2026-12-26', 9, 9]] + [[f'2027-01-{d:02}', 20, 10] for d in range(1, 10)], 'strane': [['/', 5, 9, 4, 3]], 'izvori': [['l.instagram.com', 1, 2, 2, 0], ['instagram.com', 1, 3, 3, 0], ['myrunningpeople.com', 9, 9, 0, 0]], 'zemlje': [], 'uredjaji': [], 'delovi': [['Početna', 5, 9, 4, 3]]}}
    return {**o, 'kontrola': hashlib.sha256(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:12]}

def test_zbirovi_i_istorija():
    r = napravi(odgovor(), [], [{'dan': '2026-12-27', 'pregledi': 50, 'posete': 30, 'prijave': 1}])
    b = r['brojevi'][0]
    assert (b['posete_juce'], b['posete_7'], b['posete_pre'], b['ceka'], b['prijave_7']) == (10, 70, None, 3, 2)
    assert [x for x in r['detalji'] if x['grupa'] == 'izvori'] == [{'grupa': 'izvori', 'ime': 'Instagram', 'juce': 2, 'sedam': 5, 'posete_7': 5, 'pre': None}]
    assert r['dani'][0] == {'dan': '2026-12-27', 'pregledi': 50, 'posete': 30, 'prijave': 1} and r['dani'][-1]['prijave'] == 2

def test_pogresno_prepisano():
    o = odgovor(); o['posete']['dani'][3][1] = 21
    with pytest.raises(SystemExit): napravi(o, [])

def test_danas_je_odvojen():
    o = odgovor(); del o['kontrola']
    o['posete']['danas'] = {'ukupno': [['2027-01-10', 12, 7]], 'strane': [['/', 8, 5]], 'izvori': [['myrunningpeople.com', 5, 0], ['l.instagram.com', 1, 1], ['instagram.com', 3, 3]], 'zemlje': [], 'uredjaji': []}
    o['kontrola'] = hashlib.sha256(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()[:12]
    r = napravi(o, [], presek='13:00')
    assert r['danas'][0] == {'grupa': 'ukupno', 'ime': 'Ukupno', 'pregledi': 12, 'posete': 7, 'dan': '2027-01-10', 'presek': '13:00', 'prijave': 0}
    assert r['danas'][1] == {'grupa': 'izvori', 'ime': 'Instagram', 'pregledi': 4, 'posete': 4} and len(r['danas']) == 3
    assert r['brojevi'][0]['posete_7'] == 70 and r['dani'][-1]['dan'] == '2027-01-09' and 'danas' not in napravi(odgovor(), [])

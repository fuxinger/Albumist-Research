#!/usr/bin/env python3
"""Tests für welten.py (A148 B3): jeder Vergleich mit erfundenen Beobachtungen, grüner und roter Fall.

ChatGPTs Generatoren kommen genau von den gepinnten Commits (git archive). Fehlen sie im Klon:
`git fetch origin chatgpt/a148-vertrag-sollwerte-20261216 chatgpt/a137-kampagnen-port-20261215`.
Aufruf: `python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_welten.py'`.
"""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
V2 = ('b61339ea9b22200a4fbfd5be57e4c19368d40a8a', 'kampagnen/referenz-v2')
V1 = ('8c688aa02a31d3c6ca0f738a5493606a328cb2f5', 'kampagnen/linux/referenz-v1')
APP = 'c' * 40
W = M = ORDNER = None


def auspacken(ziel: Path, commit: str, pfad: str) -> Path:
    roh = subprocess.run(['git', '-C', str(REPO), 'archive', commit, pfad], capture_output=True)
    if roh.returncode != 0:
        raise RuntimeError(f'{commit[:8]} fehlt im Klon: git fetch origin chatgpt/a148-vertrag-sollwerte-20261216 '
                           'chatgpt/a137-kampagnen-port-20261215')
    subprocess.run(['tar', '-x', '-C', str(ziel)], input=roh.stdout, check=True)
    return ziel / pfad


def setUpModule():
    global W, M, ORDNER
    ORDNER = tempfile.TemporaryDirectory()
    ziel = Path(ORDNER.name)
    v2, v1 = auspacken(ziel, *V2), auspacken(ziel, *V1)
    spec = importlib.util.spec_from_file_location('welten', HIER / 'welten.py')
    W = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(W)
    W.pins_pruefen(v2, v1)
    M = W.module_laden(v2, v1)
    M['_pfade'] = (v2, v1)


def tearDownModule():
    ORDNER.cleanup()


def welt(name: str):
    for n, familie, roh, beiwerk in W.welten(M, APP):
        if n == name:
            return familie, roh, beiwerk
    raise KeyError(name)


def fall(name: str, roh: bytes, modus: str = 'zuhause') -> dict:
    return {'case': f'{name}-{modus}', 'welt': name, 'modus': modus, 'fixture_sha256': W.sha256(roh)}


def beobachtung(name: str, roh: bytes, modus: str = 'zuhause') -> dict:
    """Was eine App liefern würde, die genau ChatGPTs Wahrheit trifft."""
    d = json.loads(roh)
    ref = M['reference']
    folgen = [sorted(e['members']) for e in d['truth']['episodes']]
    return {'schema': 'a148-world-observation/1', 'app_commit': APP, 'case': f'{name}-{modus}',
            'fixture_sha256': W.sha256(roh), 'evaluation_clock': W.UHR,
            'run': {'paused_because': None, 'places_pending_online': 0, 'online_requests': 0},
            'all_ids': sorted(a['id'] for a in d['assets']), 'lookups': [],
            'local_days': {a['id']: ref.local_day(a).isoformat() for a in d['assets'] if ref.local_day(a)},
            'core_trips': folgen, 'home_ids': sorted(d['truth']['home_assets']),
            'proposals': [{'kind': 'trip', 'title': 't', 'folder_path': ['R'], 'members': f, 'optional_members': []}
                          for f in folgen], 'questions': []}


class Kontext(unittest.TestCase):
    def test_sauber_und_jede_verletzung(self):
        _, roh, _ = welt('g4-jahre-within')
        f, b = fall('g4-jahre-within', roh), beobachtung('g4-jahre-within', roh)
        self.assertEqual(W.kontext(M['reference'], f, b, roh, APP)[0], [])
        self.assertEqual(W.kontext(M['reference'], f, None, roh, APP)[0], ['KEINE_BEOBACHTUNG'])
        faelle = {
            'FALSCH_APP_COMMIT': lambda x: x.update(app_commit='d' * 40),
            'FALSCH_EVALUATION_CLOCK': lambda x: x.update(evaluation_clock='2026-12-18T00:00:00Z'),
            'PAUSIERT': lambda x: x['run'].update(paused_because='thermal'),
            'ORTE_OFFEN': lambda x: x['run'].update(places_pending_online=1),
            'INVENTAR': lambda x: x['all_ids'].pop(),
            'ORTSNAMEN': lambda x: x['lookups'].append({'lat': 0.0, 'lon': 0.0, 'known': True, 'city': 's-home'}),
            'TAGE': lambda x: x['local_days'].update({next(iter(x['local_days'])): '1999-01-01'}),
        }
        for problem, aendern in faelle.items():
            with self.subTest(problem=problem):
                b2 = copy.deepcopy(b)
                aendern(b2)
                self.assertEqual(W.kontext(M['reference'], f, b2, roh, APP)[0], [problem])

    def test_ortsname_richtig_und_falsch(self):
        _, roh, _ = welt('g4-jahre-within')
        f, b = fall('g4-jahre-within', roh), beobachtung('g4-jahre-within', roh)
        b['lookups'] = [{'lat': 48.001, 'lon': 11.0, 'known': True, 'city': 's-home'}]
        self.assertEqual(W.kontext(M['reference'], f, b, roh, APP)[0], [])
        b['lookups'][0]['city'] = 's-away'
        self.assertEqual(W.kontext(M['reference'], f, b, roh, APP)[0], ['ORTSNAMEN'])


class Familien(unittest.TestCase):
    def test_g1_namenloser_ort(self):
        _, roh, bei = welt('g1-unnamed')
        b = beobachtung('g1-unnamed', roh)
        self.assertEqual(W.g1(M, roh, bei, b, True)[0], 'PASS')
        b['proposals'].append({'kind': 'placeCollection(AlbumistCore.PlaceLevel.locality)', 'title': 's',
                               'folder_path': [], 'members': b['core_trips'][0][:1], 'optional_members': []})
        self.assertEqual(W.g1(M, roh, bei, b, True)[0], 'FINDING')
        self.assertEqual(W.g1(M, roh, bei, b, False)[0], 'UNMEASURED')

    def test_g2_eine_reise(self):
        _, roh, bei = welt('g2-luecke2-none')
        weg = sorted(k for k, v in bei['assignment'].items() if v['place'] != 's-home')
        b = beobachtung('g2-luecke2-none', roh)
        b['core_trips'] = [weg]
        b['proposals'] = [{'kind': 'trip', 'title': 't', 'folder_path': [], 'members': weg, 'optional_members': []}]
        self.assertEqual(W.g2(M, roh, bei, b, True)[0], 'PASS')
        b['core_trips'] = [weg[:12], weg[12:]]
        self.assertEqual(W.g2(M, roh, bei, b, True)[0], 'FINDING')
        _, roh4, bei4 = welt('g2-luecke4-none')
        self.assertEqual(W.g2(M, roh4, bei4, beobachtung('g2-luecke4-none', roh4), True)[0], 'UNMEASURED')

    def test_g4_jahre_mit_und_ohne_frage(self):
        _, roh, bei = welt('g4-jahre-within')
        b = beobachtung('g4-jahre-within', roh)
        b['questions'] = [{'members': b['core_trips'][0]}]
        self.assertEqual(W.g4_jahre(M, roh, bei, b, True)[0], 'PASS')
        b['questions'] = []
        self.assertEqual(W.g4_jahre(M, roh, bei, b, True)[0], 'FINDING')
        _, roh2, bei2 = welt('g4-jahre-outside')
        b2 = beobachtung('g4-jahre-outside', roh2)
        self.assertEqual(W.g4_jahre(M, roh2, bei2, b2, True)[0], 'PASS')
        b2['questions'] = [{'members': b2['core_trips'][0]}]
        self.assertEqual(W.g4_jahre(M, roh2, bei2, b2, True)[0], 'FINDING')
        b2['questions'], b2['home_ids'] = [], b2['home_ids'] + b2['core_trips'].pop()
        self.assertEqual(W.g4_jahre(M, roh2, bei2, b2, True)[1]['ist']['routine_episodes'], 1)

    def test_g10_uhr_tage(self):
        _, roh, bei = welt('g10-uhr-fall')
        b = beobachtung('g10-uhr-fall', roh)
        for e in bei['events']:
            b['local_days'][e['id']] = e['wall'][:10]
        self.assertEqual(W.g10_uhr(M, roh, bei, b, False)[0], 'PASS')
        b['local_days'][bei['events'][0]['id']] = '2024-10-26'
        self.assertEqual(W.g10_uhr(M, roh, bei, b, False)[0], 'FINDING')

    def test_g10_seltenes_zuhause(self):
        _, roh, bei = welt('g10-selten-30-2')
        b = beobachtung('g10-selten-30-2', roh)
        self.assertEqual(W.g10_selten(M, roh, bei, b, True)[0], 'PASS')
        b['home_ids'] += b['core_trips'].pop()
        self.assertEqual(W.g10_selten(M, roh, bei, b, True)[0], 'FINDING')

    def test_g7_bildschirmfoto_mit_gps(self):
        _, roh, bei = welt('g7-gps-screenshot')
        basis = beobachtung('basis', bei['basis'])
        basis['core_trips'] = [sorted(g) for g in bei['plan']['groups']]
        b = beobachtung('g7-gps-screenshot', roh)
        self.assertEqual(W.g7(M, roh, bei, b, basis, True)[0], 'PASS')
        b['proposals'][0]['optional_members'] = ['s-anomaly']
        self.assertEqual(W.g7(M, roh, bei, b, basis, True)[0], 'FINDING')
        self.assertEqual(W.g7(M, roh, bei, b, None, True)[0], 'UNMEASURED')

    def test_reihenfolge_gleiches_bild(self):
        _, roh, _ = welt('g10-grenze-resolved-forward')
        a = beobachtung('x', roh)
        b = copy.deepcopy(a)
        b['proposals'].reverse()
        self.assertEqual(W.bild(a), W.bild(b))
        b['proposals'][0]['title'] = 'anders'
        self.assertNotEqual(W.bild(a), W.bild(b))


class Eingabe(unittest.TestCase):
    def test_ohne_wahrheit_und_mit_zuhause(self):
        liste = [x for x in W.welten(M, APP) if x[0] in ('g2-luecke0-none', 'g4-jahre-within')]
        with tempfile.TemporaryDirectory() as t:
            faelle = W.eingabe_schreiben(Path(t), liste, {'G2': M['test_generator_g2_travel'].PLACES['s-home']})
            self.assertEqual(sorted(f['case'] for f in faelle), ['g2-luecke0-none-auto', 'g2-luecke0-none-zuhause',
                                                                  'g4-jahre-within-auto', 'g4-jahre-within-zuhause'])
            for f in faelle:
                daten = json.loads((Path(t) / 'fixtures' / (f['fixture'] + '.json')).read_bytes())
                self.assertFalse({'truth', 'provenance'} & set(daten))
            manifest = json.loads((Path(t) / 'manifest.json').read_bytes())
            self.assertEqual(manifest['clock'], W.UHR)
            heim = {c['case']: c['confirmed_home'] for c in manifest['cases']}
            self.assertEqual(heim['g2-luecke0-none-zuhause']['city'], 's-home')
            self.assertIsNone(heim['g4-jahre-within-auto'])

    def test_vertrag_nur_zum_passenden_modus(self):
        _, roh, _ = welt('g4-jahre-within')
        self.assertTrue(json.loads(roh)['truth']['confirmed_home_assets'])
        b = beobachtung('g4-jahre-within', roh, 'auto')
        self.assertEqual(W.vertrag(M, roh, fall('g4-jahre-within', roh, 'auto'), b, APP), {'status': 'NICHT_ANWENDBAR'})

    def test_pins_erkennen_veraenderung(self):
        v2, v1 = M['_pfade']
        with tempfile.TemporaryDirectory() as t:
            kopie = Path(t) / 'v2'
            subprocess.run(['cp', '-r', str(v2), str(kopie)], check=True)
            datei = kopie / 'generator_g4_years.py'
            datei.write_bytes(datei.read_bytes() + b'\n')
            with self.assertRaises(W.Abbruch):
                W.pins_pruefen(kopie, v1)


if __name__ == '__main__':
    unittest.main()

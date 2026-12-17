#!/usr/bin/env python3
"""Tests für zuhause.py (A148 G5: Umzug, bestätigt, durch die App), ohne Swift.

Die Spuren sind erfunden: so, wie `HomeWorldExportTests` sie schreibt, wenn die App alles so macht, wie ChatGPTs Welt
es verlangt, oder gezielt anders (so, wie die App am 17.12. tatsächlich abwich). ChatGPTs Code kommt von den gepinnten
Commits (git archive, wie test_welten.py). Aufruf:
`python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_zuhause.py'`.
"""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import test_welten as tw  # noqa: E402

Z = M = ORDNER = None
KOPF = 'c' * 40
FALL = 'g5-umzug'


def setUpModule():
    global Z, M, ORDNER
    ORDNER = tempfile.TemporaryDirectory()
    ziel = Path(ORDNER.name)
    v2, v1 = tw.auspacken(ziel, *tw.V2), tw.auspacken(ziel, *tw.V1)
    spec = importlib.util.spec_from_file_location('zuhause', HIER / 'zuhause.py')
    Z = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(Z)
    Z.pins(v2, v1)
    M = Z.module(v2, v1)


def tearDownModule():
    ORDNER.cleanup()


def roh() -> bytes:
    return dict(Z.welten(M, KOPF))[FALL]


def spur_wie_verlangt() -> dict:
    """Die Beobachtung, wenn die App alles so macht, wie ChatGPTs Welt es verlangt: Vorschlag Juni 2022, beide Besuche
    als Reisen, die Zuhause-Fotos der Welt als Zuhause, in allen drei ruhigen Ständen."""
    r = roh()
    sha = Z.w.sha256(r)
    welt = json.loads(r)
    alle = sorted(a['id'] for a in welt['assets'])
    ruhig = {'action': 'settle', 'settled': True, 'all_ids': alle, 'home_ids': sorted(welt['truth']['home_assets']),
             'trips': [M['umzug'].member_ids(b) for b, _, _ in M['umzug'].VISITS], 'effective_from': ['s-new', '2022-06'],
             'home_mode': 'confirmed'}
    spur = []
    for s in Z.schritte(M):
        o = {'step': s['step'], 'action': s['action'], 'fixture_sha256': sha}
        if s['action'] == 'offer':
            o.update(offer=['s-new', '2022-06'], analysis_complete=True)
        elif s['action'] == 'confirm':
            o.update(confirmed=['s-new', '2022-06'], executed=True)
        elif s['action'] == 'settle':
            o.update(copy.deepcopy(ruhig))
        else:
            o.update(executed=True)
        spur.append(o)
    return {'schema': 'a148-home-trace/1', 'case': FALL, 'app_commit': KOPF, 'fixture_sha256': sha, 'data_class': 'synthetic',
            'trace': spur}


def urteil(beob) -> dict:
    return Z.bewerten(M, [(FALL, roh())], {FALL: beob}, KOPF)[0]


class Schritte(unittest.TestCase):
    def test_folgen_chatgpts_schritten_mit_der_antwort_der_welt(self):
        s = Z.schritte(M)
        self.assertEqual([x['step'] for x in s], list(M['umzug'].STEPS))
        self.assertEqual(s[1], {'step': 'confirm', 'action': 'confirm', 'city': 's-new', 'from': '2022-06-01'})
        self.assertEqual([x['action'] for x in s], ['offer', 'confirm', 'settle', 'reanalyze', 'settle', 'restart', 'settle'])

    def test_manifest_ohne_wahrheit(self):
        with tempfile.TemporaryDirectory() as t:
            ein = Z.eingaben(Path(t), M, Z.welten(M, KOPF))
            m = json.loads((ein / 'manifest.json').read_bytes())
            self.assertEqual((m['schema'], len(m['cases'])), ('a148-home-manifest/1', 1))
            fall = m['cases'][0]
            self.assertEqual((fall['case'], fall['fixture_sha256']), (FALL, Z.w.sha256(roh())))
            fixture = json.loads((ein / 'fixtures' / (fall['fixture'] + '.json')).read_bytes())
            self.assertNotIn('truth', fixture)
            self.assertEqual(len(fixture['assets']), len(json.loads(roh())['assets']))


class Urteil(unittest.TestCase):
    def test_wie_verlangt_besteht(self):
        e = urteil(spur_wie_verlangt())
        self.assertEqual((e['status'], e['gruende'], e['vorschlag'], e['reisen']), ('PASS', [], ['s-new', '2022-06'], [2, 2, 2]))

    def test_vorschlag_vom_besuch_vor_dem_umzug(self):
        b = spur_wie_verlangt()
        b['trace'][0]['offer'] = ['s-new', '2022-03']
        e = urteil(b)
        self.assertEqual((e['status'], e['gruende']), ('FINDING', ['VORSCHLAG_ANDERS:["s-new", "2022-03"]']))

    def test_besuch_vor_dem_umzug_als_zuhause(self):
        """So wich die App am 17.12. ab: Der Besuch im März am späteren Wohnort zählt als Zuhause, nur eine Reise."""
        b = spur_wie_verlangt()
        vorher = M['umzug'].member_ids('before')
        for o in b['trace']:
            if o['action'] == 'settle':
                o['home_ids'] = sorted(o['home_ids'] + vorher)
                o['trips'] = [M['umzug'].member_ids('after')]
        e = urteil(b)
        self.assertEqual(e['status'], 'FINDING')
        self.assertEqual(e['gruende'], [f'settled#{i}:{g}' for i in (2, 4, 6) for g in ('REISEN 1 statt 2', 'ZUHAUSE 12 zu viel, 0 fehlen')])
        self.assertEqual(e['reisen'], [1, 1, 1])

    def test_gilt_ab_anders(self):
        b = spur_wie_verlangt()
        b['trace'][6]['effective_from'] = ['s-new', '2022-03']
        e = urteil(b)
        self.assertEqual((e['status'], e['gruende']), ('FINDING', ['settled#6:GILT_AB ["s-new", "2022-03"]']))

    def test_ohne_beobachtung_fehler_oder_falsch_gebunden(self):
        self.assertEqual(urteil(None)['unknown'], ['KEINE_BEOBACHTUNG'])
        e = urteil({'error': 'no home candidate in s-new'})
        self.assertEqual((e['status'], e['unknown']), ('UNMEASURED', ['APP_no home candidate in s-new']))
        b = spur_wie_verlangt()
        b['fixture_sha256'] = '0' * 64
        self.assertEqual(urteil(b)['unknown'], ['BEOBACHTUNG_FALSCH_GEBUNDEN'])
        b = spur_wie_verlangt()
        b['app_commit'] = 'd' * 40
        self.assertEqual(urteil(b)['status'], 'UNMEASURED')
        b = spur_wie_verlangt()
        b['trace'][3]['executed'] = False
        self.assertEqual(urteil(b)['status'], 'UNMEASURED')


if __name__ == '__main__':
    unittest.main()

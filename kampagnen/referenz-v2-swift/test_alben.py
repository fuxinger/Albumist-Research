#!/usr/bin/env python3
"""Tests für alben.py (A148 G6: eigene Alben des Nutzers durch die App), ohne Swift.

Die Spuren sind erfunden: so, wie `AlbumWorldExportTests` sie schreibt, wenn die App alles richtig macht, oder gezielt
falsch. Die Referenz kommt aus dem Ordner daneben (`kampagnen/referenz-v2`, seit A177 auf main). Aufruf:
`python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_alben.py'`.
"""
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import test_welten as tw  # noqa: E402

A = M = ORDNER = None
KOPF = 'c' * 40


def setUpModule():
    global A, M, ORDNER
    ORDNER = tempfile.TemporaryDirectory()
    ziel = Path(ORDNER.name)
    # Seit A177 liegt die Referenz mit ihren beiden alten Modulen daneben; eine Kopie, damit nichts in den Ordner schreibt.
    v2 = Path(shutil.copytree(HIER.parent / 'referenz-v2', ziel / 'referenz-v2'))
    v1 = v2 / 'v1'
    spec = importlib.util.spec_from_file_location('alben', HIER / 'alben.py')
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    A.pins(v2, v1)
    M = A.module(v2, v1)


def tearDownModule():
    ORDNER.cleanup()


def welt(modus: str):
    return next(x for x in A.welten(M, KOPF) if x[0] == 'g6-' + modus)


def spur_wie_die_app(modus: str) -> dict:
    """Die Beobachtung, wenn die App die Wahl genau ausführt; bei gleichem Namen im selben Ordner legt sie daneben an
    und nennt den Konflikt in der Vorschau (P2-02)."""
    name, roh, plan = welt(modus)
    sha = A.w.sha256(roh)
    ids = sorted(a['id'] for a in json.loads(roh)['assets'])
    alben = {k: dict(v, kind='userAlbum', members=sorted(v['members'])) for k, v in plan['albums'].items()}
    basis = {'albums': alben, 'folders': plan['folders'], 'all_ids': ids, 'fixture_sha256': sha}
    wahl, ziel = A.auswahl(M, plan), sorted(plan['target'])
    nachher = copy.deepcopy(alben)
    konflikte = []
    if wahl['kind'] == 'extend':
        alt = plan['albums'][wahl['album']]
        delta = sorted(set(ziel) - set(alt['members']))
        op = {'kind': 'add' if delta else 'none', 'album': wahl['album'], 'title': alt['title'], 'folder': alt['folder'],
              'members': delta, 'other_steps': []}
        nachher[wahl['album']]['members'] = sorted(set(alt['members']) | set(delta))
    else:
        op = {'kind': 'create', 'album': 'album-1', 'title': wahl['title'], 'folder': wahl['folder'], 'members': ziel,
              'other_steps': []}
        nachher['album-1'] = {'title': wahl['title'], 'folder': wahl['folder'], 'kind': 'userAlbum', 'members': ziel}
        for k, v in plan['albums'].items():
            if v['title'] == wahl['title'] and v['folder'] == wahl['folder']:
                konflikte.append(f'titleExistsInFolder(title: "{v["title"]}", existing: {k})')
    spur = [dict(copy.deepcopy(basis), step='before'),
            dict(copy.deepcopy(basis), step='preview', operation=copy.deepcopy(op), conflicts=konflikte),
            {'step': 'approved', 'fixture_sha256': sha, 'operation': copy.deepcopy(op), 'executed': True},
            dict(copy.deepcopy(basis), step='applied', albums=copy.deepcopy(nachher), settled=True),
            dict(copy.deepcopy(basis), step='reanalyzed', albums=copy.deepcopy(nachher), settled=True, repeat_operations=[],
                 match_status='alreadyComplete'),
            dict(copy.deepcopy(basis), step='undone', settled=True)]
    return {'schema': 'a148-album-trace/1', 'case': name, 'app_commit': KOPF, 'fixture_sha256': sha, 'trace': spur,
            'proposal_kind': 'trip', 'proposal_title': 's-ziel', 'proposal_folder_path': ['Reisen']}


def urteil(modus: str, beob) -> dict:
    liste = [x for x in A.welten(M, KOPF) if x[0] == 'g6-' + modus]
    return A.bewerten(M, liste, {'g6-' + modus: beob}, KOPF)[0]


class Eingaben(unittest.TestCase):
    def test_manifest_traegt_namen_ordner_und_wahl(self):
        with tempfile.TemporaryDirectory() as t:
            o = A.eingaben(Path(t), M, A.welten(M, KOPF))
            manifest = json.loads((o / 'manifest.json').read_bytes())
            faelle = {f['case']: f for f in manifest['cases']}
            self.assertEqual(manifest['schema'], 'a148-album-manifest/1')
            self.assertEqual(len(faelle), 6)
            self.assertEqual(faelle['g6-complete']['selection']['kind'], 'extend')
            self.assertEqual(faelle['g6-complete']['selection']['album'], 's-existing')
            kollision = faelle['g6-collision']['selection']
            self.assertEqual((kollision['kind'], kollision['title'], kollision['folder']), ('create', 'Travel', 's-country'))
            self.assertEqual(faelle['g6-large']['collections']['albums']['s-large']['title'], 'Large')
            roh = json.loads((o / 'fixtures' / (faelle['g6-partial']['fixture'] + '.json')).read_bytes())
            self.assertNotIn('truth', roh)
            self.assertNotIn('provenance', roh)
            self.assertIsNotNone(faelle['g6-partial']['confirmed_home'])


class Bewertung(unittest.TestCase):
    def test_app_wie_gewaehlt_mit_hinweis(self):
        for modus in M['g6'].MODES:
            with self.subTest(modus=modus):
                e = urteil(modus, spur_wie_die_app(modus))
                self.assertEqual((e['status'], e['gruende']), ('PASS', []))

    def test_gleicher_name_braucht_passenden_hinweis(self):
        for hinweise in ([], ['titleExistsInFolder(title: "Travel", existing: fremd)']):
            b = spur_wie_die_app('collision')
            b['trace'][1]['conflicts'] = hinweise
            e = urteil('collision', b)
            self.assertEqual((e['status'], e['gruende']), ('FINDING', ['GLEICHNAMIG_OHNE_PASSENDEN_HINWEIS']))
        b['trace'][1].pop('conflicts')
        self.assertEqual(urteil('collision', b)['status'], 'UNMEASURED')

    def test_spur_erst_auf_form_pruefen(self):
        b = spur_wie_die_app('empty')
        spur = b.pop('trace')
        self.assertEqual(urteil('empty', b)['status'], 'UNMEASURED')
        for teile in (None, {}, *[spur[:n] for n in range(6)], spur + spur[:1],
                      list(reversed(spur)), [None] + spur[1:]):
            e = urteil('empty', dict(b, trace=teile))
            self.assertEqual((e['status'], e['unknown']), ('UNMEASURED', ['SPUR_UNVOLLSTAENDIG']))

    def test_vorschau_aendert_fotos(self):
        b = spur_wie_die_app('partial')
        b['trace'][1]['albums']['s-existing']['members'].pop()
        e = urteil('partial', b)
        self.assertEqual(e['status'], 'FINDING')
        self.assertIn('VORSCHAU_AENDERT_FOTOS', e['gruende'])

    def test_rueckgaengig_unvollstaendig_und_zweite_planung(self):
        b = spur_wie_die_app('partial')
        b['trace'][5]['albums'] = copy.deepcopy(b['trace'][3]['albums'])
        b['trace'][4]['repeat_operations'] = ['addAssets(...)']
        e = urteil('partial', b)
        self.assertEqual(e['status'], 'FINDING')
        self.assertEqual(e['gruende'], ['ZWEITE_ANALYSE_PLANT_WIEDER', 'RUECKGAENGIG_UNVOLLSTAENDIG'])

    def test_fremdes_foto_im_neuen_album(self):
        b = spur_wie_die_app('nested')
        fremd = b['trace'][0]['albums']['s-existing']['members'][0]
        for i in (3, 4):
            b['trace'][i]['albums']['album-1']['members'].append(fremd)
        e = urteil('nested', b)
        self.assertEqual(e['status'], 'FINDING')
        self.assertIn('ANGELEGT_ANDERS_ALS_VORSCHAU', e['gruende'])

    def test_ohne_beobachtung_fehler_oder_falsch_gebunden(self):
        self.assertEqual(urteil('empty', None)['unknown'], ['KEINE_BEOBACHTUNG'])
        e = urteil('empty', {'error': 'no suggestion holds exactly the target\'s photos'})
        self.assertEqual((e['status'], e['unknown']), ('UNMEASURED', ["APP_no suggestion holds exactly the target's photos"]))
        b = spur_wie_die_app('empty')
        b['fixture_sha256'] = '0' * 64
        self.assertEqual(urteil('empty', b)['unknown'], ['BEOBACHTUNG_FALSCH_GEBUNDEN'])
        b = spur_wie_die_app('empty')
        b['app_commit'] = 'd' * 40
        self.assertEqual(urteil('empty', b)['status'], 'UNMEASURED')


if __name__ == '__main__':
    unittest.main()

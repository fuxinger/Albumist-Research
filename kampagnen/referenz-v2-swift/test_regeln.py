#!/usr/bin/env python3
"""Tests für regeln.py (A148: ChatGPTs Regeln R-M4b, R-M6, R-M7, R-M8 und die G3-Welten gegen die App), ohne Swift.

Beobachtungen sind erfunden (aus der Wahrheit der Welt gebaut oder gezielt falsch). ChatGPTs Code kommt von den gepinnten
Commits (git archive, wie test_welten.py). Aufruf: `python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p
'test_regeln.py'`.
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

R = M = ORDNER = None
KOPF = 'c' * 40


def setUpModule():
    global R, M, ORDNER
    ORDNER = tempfile.TemporaryDirectory()
    ziel = Path(ORDNER.name)
    v2, v1 = tw.auspacken(ziel, *tw.V2), tw.auspacken(ziel, *tw.V1)
    spec = importlib.util.spec_from_file_location('regeln', HIER / 'regeln.py')
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    R.pins(v2, v1)
    M = R.module(v2, v1)


def tearDownModule():
    ORDNER.cleanup()


def beob_aus_wahrheit(f: dict, reisen=None, heim=None, orte=(), titel='s-ziel') -> dict:
    """Eine Beobachtung, wie sie eine App liefert, die genau die Wahrheit trifft (oder die übergebenen Gruppen)."""
    ref = M['reference']
    d = ref.load(f['roh'])
    es = d['truth']['episodes']
    reisen = [e['members'] for e in es] if reisen is None else reisen
    heim = d['truth']['home_assets'] if heim is None else heim
    props = [{'kind': 'trip', 'title': titel, 'folder_path': ['Reisen'], 'members': sorted(g), 'optional_members': []}
             for g in reisen]
    props += [{'kind': 'frequentPlace', 'title': 'o', 'folder_path': ['Orte'], 'members': sorted(g),
               'optional_members': []} for g in orte]
    return {'schema': 'a148-world-observation/1', 'app_commit': KOPF, 'case': f['case'],
            'fixture_sha256': R.w.sha256(f['roh']), 'evaluation_clock': R.uhr(f['stunden']),
            'run': {'paused_because': None, 'places_pending_online': 0}, 'all_ids': [a['id'] for a in d['assets']],
            'lookups': [], 'local_days': {a['id']: ref.local_day(a).isoformat() for a in d['assets']},
            'core_trips': [sorted(g) for g in reisen], 'home_ids': sorted(heim), 'proposals': props, 'questions': []}


def regelwelt(luecke=8, heim=False, namenlos=False):
    return M['test_properties_r2'].fixture(gap=luecke, home_between=heim, unnamed=namenlos)


class Bausteine(unittest.TestCase):
    def test_etc_zone_und_zone_dazu(self):
        self.assertEqual([R.etc_zone(x) for x in (0, 60, 120, -480, 30, 900, None, 60.0)],
                         ['Etc/GMT', 'Etc/GMT-1', 'Etc/GMT-2', 'Etc/GMT+8', None, None, None, None])
        d = json.loads(R.w.nur_eingabe(regelwelt()))
        d['assets'][0]['offset_minutes'] = 90
        neu = json.loads(R.zone_dazu(R.w.kanonisch(d)))
        self.assertNotIn('timezone', neu['assets'][0]['location'])
        self.assertTrue(all(a['location']['timezone'] == 'Etc/GMT' for a in neu['assets'][1:]))
        self.assertNotIn('truth', neu)

    def test_kern_ordnet_arten_zu(self):
        f = {'case': 'x', 'stunden': 0, 'roh': regelwelt()}
        b = beob_aus_wahrheit(f, orte=[['s-h1']])
        b['proposals'] += [{'kind': 'chronology(AlbumistCore.ChronologyGranularity.month)', 'title': 'm', 'folder_path': [],
                            'members': ['s-h1'], 'optional_members': []},
                           {'kind': 'placeCollection(AlbumistCore.PlaceLevel.locality)', 'title': 's', 'folder_path': [],
                            'members': ['s-h2'], 'optional_members': []},
                           {'kind': 'trip', 'title': 'leer', 'folder_path': [], 'members': [], 'optional_members': ['s-h1']}]
        k = R.kern(b, f['roh'], KOPF)
        self.assertEqual(k['place_proposals'], [['s-h1'], ['s-h2']])
        self.assertEqual(len(k['trip_proposals']), 2)
        self.assertEqual(k['fixture_sha256'], R.w.sha256(f['roh']))

    def test_einzeln_und_stabil(self):
        ref = M['reference']
        d = ref.load(regelwelt())
        self.assertTrue(R.einzeln(d))
        d2 = copy.deepcopy(d)
        d2['assets'].append(dict(d2['assets'][0], id='s-kopie'))
        self.assertFalse(R.einzeln(d2))
        self.assertTrue(R.stabil(ref, d, 'add_home'))
        self.assertFalse(R.stabil(ref, ref.load(regelwelt(luecke=3)), 'add_home'))
        self.assertFalse(R.stabil(ref, ref.load(regelwelt(namenlos=True)), 'remove_trip'))   # dasselbe Ziel dreimal
        self.assertTrue(R.stabil(ref, d, 'duplicate'))
        self.assertTrue(R.stabil(ref, ref.load(regelwelt(luecke=3)), 'rotate_95'))


class Bewertung(unittest.TestCase):
    def lauf(self, welten, faelschen=None):
        liste = [(n, 'RM', roh, {}) for n, roh in welten]
        faelle, nicht = R.faelle_bauen(M, liste)
        for f in faelle:
            f['confirmed_home'], f['fixture_sha256'] = R.w.zuhause(f['roh']), R.w.sha256(f['roh'])
        beob = {}
        for f in faelle:
            b = beob_aus_wahrheit(f)
            beob[f['case']] = faelschen(f, b) if faelschen else b
        return R.bewerten(M, faelle, beob, KOPF, {n: {} for n, _ in welten}, True), nicht

    def test_app_wie_wahrheit_besteht_alles(self):
        erg, nicht = self.lauf([('w8', regelwelt())])
        z = R.zusammenfassen(erg['ergebnisse'])
        self.assertEqual(z['R-M4b']['status'], {'PASS': 4})
        self.assertEqual(z['R-M6']['status'], {'PASS': 1})
        self.assertEqual(z['R-M7']['status'], {'PASS': 1})
        self.assertEqual(z['R-M8']['status'], {'PASS': 7})
        self.assertEqual(nicht, [])

    def test_heimfoto_in_reise_und_verschobene_reise_sind_rot(self):
        def faelschen(f, b):
            if f['art'] == 'basis':
                b['core_trips'][0].append('s-h1')
                b['proposals'][0]['members'].append('s-h1')
            if f.get('h') == 11:
                b['core_trips'] = [sorted(b['core_trips'][0] + b['core_trips'][1])]
            return b
        erg, _ = self.lauf([('w8', regelwelt())], faelschen)
        z = R.zusammenfassen(erg['ergebnisse'])
        self.assertEqual(z['R-M6']['findings'], {'HOME_PHOTO_IN_TRIP_ALBUM': 1})
        self.assertEqual(z['R-M7']['status'], {'FINDING': 1})
        self.assertIn('TRIP_MEMBERS_CHANGED', z['R-M4b']['findings'])   # +11 h zusammengelegt, Basis hat s-h1 dazu

    def test_falscher_tag_macht_rahmen_unsauber(self):
        def faelschen(f, b):
            if f['art'] == 'basis':
                b['local_days'][b['all_ids'][0]] = '1999-01-01'
            return b
        erg, _ = self.lauf([('w8', regelwelt())], faelschen)
        z = R.zusammenfassen(erg['ergebnisse'])
        self.assertEqual(z['R-M7']['status'], {'UNMEASURED': 1})
        self.assertEqual(z['R-M4b']['status'], {'UNMEASURED': 4})
        self.assertEqual(z['R-M8']['status'], {'UNMEASURED': 7})

    def test_einordnung_drei_tage_und_offline_name(self):
        def getrennt(f, b):
            return b   # die Wahrheit hat bei drei Tagen eine Reise; die erfundene App trennt wie die Episoden
        erg, _ = self.lauf([('w3', regelwelt(luecke=3))], getrennt)
        e = [x for x in erg['ergebnisse'] if x['regel'] == 'R-M7'][0]
        self.assertEqual((e['status'], e['einordnung']['art']), ('FINDING', 'E30_69_ZWEI_ZIELE_GETRENNT'))

        def benannt(f, b):
            ids = [k for k in b['all_ids'] if k.startswith('s-e')]
            b['core_trips'] = []
            b['proposals'] = [{'kind': 'placeCollection(AlbumistCore.PlaceLevel.administrativeArea)', 'title': 'Karte',
                               'folder_path': ['Orte'], 'members': sorted(ids), 'optional_members': []}]
            return b
        erg, _ = self.lauf([('wn', regelwelt(namenlos=True))], benannt)
        e = [x for x in erg['ergebnisse'] if x['regel'] == 'R-M7'][0]
        self.assertEqual((e['status'], e['unknown']), ('UNMEASURED', ['ORT_AUF_OFFLINE_KARTE_BENANNT']))
        self.assertIn('UNNAMED_PLACE_ALBUM', e['chatgpt_findings'])


class G3(unittest.TestCase):
    def test_ideale_app_besteht_und_laenderordner_aus_koordinaten_misst_nicht(self):
        g3 = M['g3']
        roh, seite = g3.build(KOPF, 'long-14d')
        f = {'case': 'g3-long-14d--basis', 'welt': 'g3-long-14d', 'familie': 'G3', 'art': 'basis', 'stunden': 0,
             'roh': roh, 'confirmed_home': R.w.zuhause(roh), 'fixture_sha256': R.w.sha256(roh)}
        b = beob_aus_wahrheit(f, reisen=g3.ideal_observation(seite))
        land = {e['id']: e['country'] for e in seite['events']}
        for q in b['proposals']:
            q['folder_path'] = ['Reisen', max(sorted({land[k] for k in q['members']}),
                                              key=[land[k] for k in q['members']].count)]
        erg = R.bewerten(M, [f], {f['case']: b}, KOPF, {'g3-long-14d': {'seite': seite}}, True)
        e = [x for x in erg['ergebnisse'] if x['regel'] == 'G3'][0]
        self.assertEqual(e['status'], 'PASS')
        b['proposals'][0]['folder_path'] = ['Reisen', 'Spanien']
        erg = R.bewerten(M, [f], {f['case']: b}, KOPF, {'g3-long-14d': {'seite': seite}}, True)
        e = [x for x in erg['ergebnisse'] if x['regel'] == 'G3'][0]
        self.assertEqual(e['status'], 'PASS')
        self.assertIn('LAENDERORDNER_AUS_KOORDINATEN', e['unknown'])
        b['proposals'][0]['members'] = b['proposals'][0]['members'][1:]   # ein Foto der Reise fehlt
        erg = R.bewerten(M, [f], {f['case']: b}, KOPF, {'g3-long-14d': {'seite': seite}}, True)
        self.assertEqual([x for x in erg['ergebnisse'] if x['regel'] == 'G3'][0]['status'], 'FINDING')
        erg = R.bewerten(M, [f], {f['case']: b}, KOPF, {'g3-long-14d': {'seite': seite}}, False)   # Tagesausflüge aus
        self.assertEqual([x for x in erg['ergebnisse'] if x['regel'] == 'G3'][0]['status'], 'UNMEASURED')


if __name__ == '__main__':
    unittest.main()

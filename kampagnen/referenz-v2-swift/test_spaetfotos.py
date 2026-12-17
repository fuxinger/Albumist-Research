"""Tests für spaetfotos.py ohne Swift: unabhängige Wahl der Reise, drei geplante Fotos, Pins vor der Ankunft, Flags nur
aus Belegen, Bindung des Berichts, kein Swift bei falschem Pin."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import lebenszyklus as lz
import spaetfotos as sf

COMMIT = 'a' * 40
TAG = 86_400
ORT = {'latitude': 41.9, 'longitude': 12.5}


def foto(kennung, zeit, ort=ORT):
    a = {'id': kennung, 'kind': 'image', 'subtypes': 0, 'creation_date': zeit, 'duration': 0, 'is_favorite': False,
         'pixel_width': 4032, 'pixel_height': 3024}
    if ort:
        a['location'] = ort
    return a


def eingabe():
    """Zwei Reisen zu je 12 Fotos, 20 Tage auseinander, Zuhause dazwischen. Reise 0 ist sauber; Reise 1 hat ein Foto ohne
    Ort 2 Stunden nach ihrem letzten Foto."""
    beginn = 1_700_000_000
    reisen, fotos = [], []
    for r, start in enumerate((beginn, beginn + 20 * TAG)):
        ids = ['t%d-%02d' % (r, i) for i in range(12)]
        fotos += [foto(x, start + (i // 4) * TAG + (i % 4) * 2_220) for i, x in enumerate(ids)]
        reisen.append(ids)
    fotos += [foto('home-%d' % i, beginn - 2 * TAG + i * 5 * TAG + 9 * 3_600, {'latitude': 48.1, 'longitude': 11.6})
              for i in range(8)]
    fotos.append(foto('ohne-ort', beginn + 20 * TAG + 2 * TAG + 3 * 2_220 + 7_200, None))
    fixture = {'schema': 'a148-late-photo-fixture/1', 'data_class': 'synthetic', 'assets': sorted(fotos, key=lambda a: a['id']),
               'albums': [{'id': 'user-0', 'title': 'Mein Album 0', 'members': ['home-1']}],
               'settings': {'root_folder_title': '', 'title_language': 'german'}}
    return fixture, reisen


class Wahl(unittest.TestCase):
    def test_monatsanfang(self):
        """Erstes oder letztes Foto näher als 15 Stunden an einem Monatsanfang (UTC) ist nicht sauber, genau 15 Stunden
        sind es (Seed 136: ein neues Foto nach Mitternacht vor Ort ändert den Monat im Titel zu Recht)."""
        dezember = 1_701_388_800  # 2023-12-01 00:00 UTC
        self.assertTrue(sf.fern_vom_monatsanfang(dezember + 15 * 3_600))
        self.assertFalse(sf.fern_vom_monatsanfang(dezember + 15 * 3_600 - 1))
        self.assertTrue(sf.fern_vom_monatsanfang(dezember - 15 * 3_600))
        self.assertFalse(sf.fern_vom_monatsanfang(dezember - 15 * 3_600 + 1))
        self.assertFalse(sf.fern_vom_monatsanfang(1_704_067_200 - 600), 'Silvester 23:50 UTC')
        november = 1_698_796_800  # 2023-11-01 00:00 UTC
        for stunden, erwartet in ((10, None), (15, 0)):
            fixture, reisen = eingabe()
            verschiebung = november + stunden * 3_600 - 1_700_000_000
            for a in fixture['assets']:
                if a['id'].startswith('t0-'):
                    a['creation_date'] += verschiebung
            self.assertEqual(sf.saubere_reise(fixture, reisen, 10), erwartet, stunden)

    def test_erste_saubere_reise(self):
        fixture, reisen = eingabe()
        self.assertEqual(sf.saubere_reise(fixture, reisen, 10), 0)
        self.assertIsNone(sf.saubere_reise(fixture, reisen, 13), 'zu wenige Fotos')

    def test_fremdes_foto_reise_abstand_und_album(self):
        fixture, reisen = eingabe()
        fotos = {a['id']: a for a in fixture['assets']}
        self.assertFalse(sf.sauber(fotos, fixture['albums'], reisen, 1, 10), 'Foto ohne Ort im 12-Stunden-Fenster')
        nah = copy.deepcopy(fixture)
        for a in nah['assets']:
            if a['id'].startswith('t1-'):
                a['creation_date'] -= 15 * TAG
        self.assertIsNone(sf.saubere_reise(nah, reisen, 10), 'zweite Reise 5 Tage nach der ersten: keine ist isoliert')
        album = copy.deepcopy(fixture)
        album['albums'][0]['members'].append('t0-03')
        self.assertIsNone(sf.saubere_reise(album, reisen, 10), 'Reise 0 liegt in einem Album des Nutzers')

    def test_ohne_ort_nie_sauber(self):
        fixture, reisen = eingabe()
        for a in fixture['assets']:
            if a['id'] == 't0-05':
                del a['location']
        self.assertIsNone(sf.saubere_reise(fixture, reisen, 10))


class Planen(unittest.TestCase):
    def wahl(self, reisen, chosen=0, album='album-1'):
        return {'app_commit': COMMIT, 'library': 'test', 'trips': reisen, 'chosen': chosen, 'unsupported': [],
                'rule': {'window_seconds': sf.FENSTER, 'trip_gap_seconds': sf.REISE_ABSTAND,
                         'month_margin_seconds': sf.MONATSRAND, 'min_photos': 10},
                'made': {'album_id': album, 'why': [], 'decision': 'createNew'}}

    def test_drei_fotos_vor_zwischen_nach(self):
        fixture, reisen = eingabe()
        neu = sf.spaete_fotos(fixture, reisen[0])
        zeiten = sorted(a['creation_date'] for a in fixture['assets'] if a['id'] in reisen[0])
        self.assertEqual([a['id'] for a in neu], list(sf.SPAET))
        self.assertTrue(neu[0]['creation_date'] < zeiten[0] < neu[1]['creation_date'] < zeiten[-1] < neu[2]['creation_date'])
        self.assertTrue(all(a['location'] == ORT and set(a) == set(fixture['assets'][0]) for a in neu))

    def test_pinnen_schreibt_danach_plan_und_pins(self):
        fixture, reisen = eingabe()
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp)
            for ordner in ('picks', 'fixture'):
                (export / ordner).mkdir()
            roh = lz.kanonisch(fixture) + b'\n'
            (export / 'fixture' / '1.json').write_bytes(roh)
            (export / 'picks' / '1.json').write_text(json.dumps(self.wahl(reisen)))
            (export / 'fixture' / '2.json').write_bytes(roh)
            (export / 'picks' / '2.json').write_text(json.dumps(self.wahl(reisen, chosen=1)))
            (export / 'fixture' / '3.json').write_bytes(roh)
            (export / 'picks' / '3.json').write_text(json.dumps(self.wahl(reisen, album=None)))
            ergebnis = sf.pinnen(export, [1, 2, 3, 4], 10)
            self.assertEqual(ergebnis[1]['status'], 'GEPINNT')
            plan_roh = (export / 'plan' / '1.json').read_bytes()
            plan, nachher = json.loads(plan_roh), json.loads((export / 'after' / '1.json').read_bytes())
            self.assertEqual(set(plan), {'schema', 'data_class', 'app_commit', 'before_fixture_sha256', 'after_fixture_sha256',
                                         'baseline_asset_ids', 'original_times', 'late_times', 'album_id'})
            self.assertEqual(plan['before_fixture_sha256'], hashlib.sha256(roh).hexdigest())
            self.assertEqual(ergebnis[1]['pins']['plan_sha256'], hashlib.sha256(plan_roh).hexdigest())
            self.assertTrue(sf.nur_geplant(fixture, nachher, plan))
            self.assertEqual(len(plan['original_times']), 12)
            self.assertEqual(ergebnis[2]['status'], 'FEHLER', 'Swift wählte eine andere Reise als die Regel')
            self.assertEqual(ergebnis[3]['status'], 'OHNE_ANLAGE')
            self.assertFalse((export / 'plan' / '3.json').exists())
            self.assertEqual(ergebnis[4]['status'], 'FEHLER')

    def test_nur_geplant_erkennt_jede_abweichung(self):
        fixture, reisen = eingabe()
        neu = sf.spaete_fotos(fixture, reisen[0])
        nachher = json.loads(sf.danach(fixture, neu))
        plan = {'late_times': {a['id']: sf.mikro(a['creation_date']) for a in neu}}
        self.assertTrue(sf.nur_geplant(fixture, nachher, plan))
        mehr = copy.deepcopy(nachher)
        mehr['assets'].append(foto('late-4', 1))
        geaendert = copy.deepcopy(nachher)
        geaendert['assets'][0]['creation_date'] += 1
        spaeter = copy.deepcopy(plan)
        spaeter['late_times']['late-2'] += 1
        for falsch in ((mehr, plan), (geaendert, plan), (nachher, spaeter)):
            self.assertFalse(sf.nur_geplant(fixture, *falsch))


def plan_fakt(pid, **mehr):
    return dict({'id': pid, 'reverts': None, 'status': 'completed', 'finalized': True, 'steps': 2, 'conflicts': 0,
                 'states': {'succeeded': 2, 'failed': 0, 'skipped': 0, 'unfinished': 0}}, **mehr)


def welt():
    """Ein stimmiger Satz: alle Flags wahr."""
    fixture, reisen = eingabe()
    neu = sf.spaete_fotos(fixture, reisen[0])
    nachher = json.loads(sf.danach(fixture, neu))
    wahl = Planen.wahl(None, reisen)
    plan = json.loads(sf.plan_schreiben(wahl, fixture, 'f' * 64, 'g' * 64, neu))
    app = {'kopf': COMMIT, 'sauber': True, 'export_test': True}
    vorher = [{'id': 'user-0', 'title': 'Mein Album 0', 'folder': [], 'members': ['home-1']},
              {'id': 'album-1', 'title': 'Rom', 'folder': ['Reisen', 'Italien'], 'members': sorted(reisen[0])}]
    spur = {'app_commit': COMMIT, 'baseline_proposals': [{'id': 'p', 'title': 'Rom', 'members': sorted(reisen[0])}],
            'reanalyzed_proposals': [{'id': 'p', 'title': 'Rom', 'members': sorted(reisen[0] + list(sf.SPAET))}],
            'before_inventory': {'albums': vorher, 'folders': []}}
    beleg = {'app_commit': COMMIT, 'analyses_complete': [True, True], 'arrived': list(sf.SPAET), 'photos_known': len(fixture['assets']) + 3,
             'settings': {'title_language': 'german', 'root_folder_title': '', 'trip_min_photos': 10}, 'overrides': 0,
             'made': {'proposal_id': 'p', 'decision': 'createNew', 'album_check_found_changes': False, 'plan': plan_fakt('x')},
             'taken': {'proposal_id': 'p', 'decision': 'extendExisting', 'album_check_found_changes': False, 'plan': plan_fakt('y')},
             'taken_sources': ['p'], 'history': [plan_fakt('y'), plan_fakt('x')], 'interrupted_plan_open': False,
             'trip_suggestions': {'first': 1, 'second': 1, 'first_with_optional': 1, 'second_with_optional': 1},
             'optional_in_trip': {'first': [], 'second': []}}
    return app, fixture, nachher, wahl, plan, spur, beleg


class Flaggen(unittest.TestCase):
    def flaggen(self, app, fixture, nachher, wahl, plan, spur, beleg, gut=True, unveraendert=True):
        return sf.flaggen(app, gut, 10, fixture, nachher, wahl, plan, spur, beleg, unveraendert)

    def test_stimmig_alle_wahr(self):
        flags = self.flaggen(*welt())
        self.assertEqual(tuple(flags), sf.FLAGS)
        self.assertTrue(all(flags.values()), flags)

    def pruefe(self, aendern, falsch, **kw):
        teile = list(copy.deepcopy(welt()))
        aendern(*teile)
        flags = self.flaggen(*teile, **kw)
        self.assertEqual({k for k, v in flags.items() if not v}, set(falsch))

    def test_bau_und_kopf(self):
        self.pruefe(lambda *_: None, ['build_verified'], gut=False)
        self.pruefe(lambda app, *_: app.update(kopf='b' * 40), ['build_verified'])

    def test_reise(self):
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: plan['original_times'].update({'t0-00': 1}),
                    ['clean_independent_trip'])

    def test_nur_geplant(self):
        self.pruefe(lambda *_: None, ['only_planned_import'], unveraendert=False)
        for aenderung in (lambda b: b.update(overrides=1), lambda b: b.update(photos_known=b['photos_known'] + 1),
                          lambda b: b['history'].append(plan_fakt('z')), lambda b: b['made'].update(album_check_found_changes=True),
                          lambda b: b['settings'].update(trip_min_photos=5), lambda b: b.update(arrived=['late-1'])):
            self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: aenderung(beleg), ['only_planned_import'])

    def test_vorschlaege_inventar_ruhe(self):
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg['optional_in_trip'].update(second=['late-2']),
                    ['complete_proposals'])
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg['trip_suggestions'].update(first=2),
                    ['complete_proposals'])
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: spur['before_inventory']['albums'][0].update(members=[]),
                    ['inventory_complete'])
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg.update(analyses_complete=[True, False]), ['quiescent'])

    def test_erweitern_ausgefuehrt(self):
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg['taken'].update(decision='createNew'), ['extend_applied'])
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg.update(taken_sources=['p', 'q']), ['extend_applied'])
        self.pruefe(lambda app, fixture, nachher, wahl, plan, spur, beleg: beleg['taken']['plan']['states'].update(failed=1),
                    ['extend_applied'])


class BerichtUndAbbruch(unittest.TestCase):
    def test_bericht_gebunden_und_stimmig(self):
        pins, plan = {'plan_sha256': 'p' * 64}, {'app_commit': COMMIT}
        spur_roh, kontext_roh = b'{"spur":1}\n', b'{"kontext":1}\n'
        bericht = {'schema': 'a148-late-photo-report/1', 'comparison_commit': 'c' * 40, 'app_commit': COMMIT, 'plan_sha256': 'p' * 64,
                   'trace_sha256': hashlib.sha256(spur_roh).hexdigest(), 'context_sha256': hashlib.sha256(kontext_roh).hexdigest(),
                   'checks': 8, 'findings': [], 'unknown': [], 'status': 'PASS'}
        rest = (pins, plan, spur_roh, kontext_roh, 'c' * 40)
        self.assertTrue(sf.bericht_vollstaendig(bericht, *rest))
        for aenderung in ({'plan_sha256': 'q' * 64}, {'trace_sha256': '0' * 64}, {'context_sha256': '0' * 64},
                          {'comparison_commit': 'd' * 40}, {'app_commit': 'b' * 40}, {'status': 'FINDING'}, {'checks': 0},
                          {'schema': 'a148-lifecycle-report/1'}):
            self.assertFalse(sf.bericht_vollstaendig(dict(bericht, **aenderung), *rest), aenderung)

    def test_kontext_bindet_spur(self):
        k = sf.kontext({'plan_sha256': 'p' * 64}, b'spur', {f: True for f in sf.FLAGS})
        self.assertEqual(set(k), {'schema', 'data_class', 'plan_sha256', 'trace_sha256', 'evidence_kind', 'flags'})
        self.assertEqual(k['trace_sha256'], hashlib.sha256(b'spur').hexdigest())

    def test_kein_swift_bei_falschem_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'neu'
            blobs = iter(sf.VERGLEICH_BLOBS.values())
            with mock.patch.object(lz, 'git', side_effect=lambda *a: next(blobs)), \
                    mock.patch.object(sf, 'app_pruefen', return_value={'kopf': 'b' * 40, 'sauber': True, 'export_test': True}), \
                    mock.patch.object(lz, 'swift', side_effect=AssertionError('Swift gestartet')):
                with self.assertRaises(lz.Abbruch):
                    sf.main(['--app', tmp, '--app-commit', COMMIT, '--out', str(out), '--seeds', '1-2', '--vergleich', tmp,
                             '--comparison-commit', 'c' * 40])
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()

"""Tests für lebenszyklus.py ohne Swift: Plan aus der Wahl, Pins vor dem Anwenden, Flags nur aus Belegen."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import lebenszyklus as lz

COMMIT = 'a' * 40
STUFEN = lz.STUFEN


def schnappschuss(alben, ordner, offen):
    ring = {'library': 3, 'total': 2, 'fully': 0, 'partial': 0, 'unsorted': 2, 'open': 0, 'outside': 1, 'ignored': 0,
            'excluded': 0, 'fully_ids': []}
    return {'albums': alben, 'folders': ordner, 'proposals': [], 'ring': ring, 'pending_safe_ids': offen,
            'remembered_album_ids': []}


def plan_fakt(pid, reverts=None):
    return {'id': pid, 'reverts': reverts, 'status': 'completed', 'finalized': True, 'steps': 2, 'conflicts': 0,
            'states': {'succeeded': 2, 'failed': 0, 'skipped': 0, 'unfinished': 0}}


def welt():
    """Ein stimmiger Satz aus App, Pins, Plan, Eingabe, Spur und Beleg: alle Flags wahr."""
    app = {'kopf': COMMIT, 'sauber': True, 'export_test': True}
    pins = {'fixture_sha256': 'f' * 64, 'plan_sha256': 'p' * 64}
    plan = {'schema': 'a148-lifecycle-plan/1', 'data_class': 'synthetic', 'app_commit': COMMIT, 'fixture_sha256': 'f' * 64,
            'asset_ids': ['a1', 'a2', 'a3'], 'actions': [{'proposal_id': 'p1', 'op': 'create', 'album_id': None}]}
    fixture = {'albums': [{'id': 'user-0', 'title': 'Mein Album 0', 'members': ['a1']}]}
    alt = [{'id': 'user-0', 'title': 'Mein Album 0', 'folder': [], 'members': ['a1']}]
    spur = {'app_commit': COMMIT, 'fixture_sha256': 'f' * 64, 'plan_sha256': 'p' * 64,
            'snapshots': {k: schnappschuss(alt, [], ['p1'] if k in ('before', 'undone', 'final') else []) for k in STUFEN}}
    stufe = {'album_check_found_changes': False, 'overrides': 0, 'safe_open': 1, 'planned_changes': 1, 'plan_steps': 2}
    beleg = {'app_commit': COMMIT, 'analyses_complete': [True, True, True], 'apply': plan_fakt('x'),
             'undo': plan_fakt('y', reverts='x'), 'history': [plan_fakt('y', reverts='x'), plan_fakt('x')],
             'interrupted_plan_open': False, 'photos_unchanged': True, 'stages': {k: dict(stufe) for k in STUFEN}}
    return app, pins, plan, fixture, spur, beleg


def flaggen(app, pins, plan, fixture, spur, beleg, swift_gut=True, unveraendert=True):
    return lz.flaggen(app, swift_gut, pins, plan, fixture, spur, beleg, unveraendert)


class PlanUndPins(unittest.TestCase):
    def test_plan_nur_aus_der_wahl_kanonisch(self):
        wahl = {'app_commit': COMMIT, 'asset_ids': ['a1', 'a2'], 'actions': [{'proposal_id': 'p', 'op': 'create', 'album_id': None}],
                'unsupported': [], 'safe_open': 1, 'starter_limit': 10, 'library': 'seed 1'}
        roh = lz.plan_aus_wahl(wahl, 'f' * 64)
        plan = json.loads(roh)
        self.assertEqual(set(plan), {'schema', 'data_class', 'app_commit', 'fixture_sha256', 'asset_ids', 'actions'})
        self.assertEqual(plan['schema'], 'a148-lifecycle-plan/1')
        self.assertEqual(roh, lz.kanonisch(plan) + b'\n')

    def test_pinnen_vor_dem_anwenden(self):
        with tempfile.TemporaryDirectory() as tmp:
            export = Path(tmp) / 'export'
            for ordner in ('picks', 'fixture'):
                (export / ordner).mkdir(parents=True)
            gut = {'app_commit': COMMIT, 'asset_ids': ['a1'], 'actions': [{'proposal_id': 'p', 'op': 'extend', 'album_id': 'user-0'}],
                   'unsupported': [], 'safe_open': 12, 'starter_limit': 10, 'library': 'seed 1'}
            leer = dict(gut, actions=[], unsupported=['no suggestion to apply unseen'], safe_open=0)
            (export / 'picks' / '1.json').write_text(json.dumps(gut))
            (export / 'fixture' / '1.json').write_bytes(b'{"fixture":1}\n')
            (export / 'picks' / '2.json').write_text(json.dumps(leer))
            ergebnis = lz.pinnen(export, [1, 2, 3])
            self.assertEqual(ergebnis[1]['status'], 'GEPINNT')
            self.assertTrue(ergebnis[1]['ueber_startpaket'])
            self.assertEqual(ergebnis[1]['aktionen'], {'create': 0, 'extend': 1})
            pins = json.loads((export / 'pins' / '1.json').read_bytes())
            self.assertEqual(pins['fixture_sha256'], hashlib.sha256(b'{"fixture":1}\n').hexdigest())
            self.assertEqual(pins['plan_sha256'], hashlib.sha256((export / 'plan' / '1.json').read_bytes()).hexdigest())
            self.assertEqual(ergebnis[2]['status'], 'NICHT_IM_VERTRAG')
            self.assertFalse((export / 'plan' / '2.json').exists() or (export / 'pins' / '2.json').exists())
            self.assertEqual(ergebnis[3]['status'], 'FEHLER')


class Flaggen(unittest.TestCase):
    def test_stimmiger_lauf_alle_wahr(self):
        flags = flaggen(*welt())
        self.assertEqual(set(flags), set(('build_verified', 'synthetic_input_replayed', 'action_plan_executed', 'inventory_complete',
                                          'ring_complete', 'quiescent', 'history_controlled', 'all_safe_selected')))
        self.assertTrue(all(flags.values()), flags)

    def pruefe(self, aendern, falsch, **kw):
        teile = list(copy.deepcopy(welt()))
        aendern(*teile)
        flags = flaggen(*teile, **kw)
        self.assertEqual({k for k, v in flags.items() if not v}, set(falsch))

    def test_bau_und_kopf(self):
        self.pruefe(lambda app, *_: app.update(sauber=False), ['build_verified'])
        self.pruefe(lambda app, *_: app.update(kopf='b' * 40), ['build_verified'])
        self.pruefe(lambda *_: None, ['build_verified'], swift_gut=False)

    def test_pins_nach_dem_lauf(self):
        self.pruefe(lambda *_: None, ['synthetic_input_replayed', 'action_plan_executed'], unveraendert=False)
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: spur.update(plan_sha256='q' * 64),
                    ['synthetic_input_replayed', 'action_plan_executed'])

    def test_anwenden_nicht_ganz(self):
        def kaputt(app, pins, plan, fixture, spur, beleg):
            beleg['apply']['states']['failed'] = 1
        self.pruefe(kaputt, ['action_plan_executed'])

    def test_inventar_und_ring(self):
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: fixture['albums'][0].update(members=['a1', 'a2']),
                    ['inventory_complete'])
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: spur['snapshots']['undone']['ring'].update(fully_ids=None),
                    ['ring_complete'])

    def test_ruhe_und_geschichte(self):
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: beleg.update(analyses_complete=[True, False, True]), ['quiescent'])
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: beleg['stages']['applied'].update(overrides=1), ['history_controlled'])
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: beleg['history'].append(plan_fakt('z')), ['history_controlled'])
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: beleg.update(photos_unchanged=False), ['history_controlled'])
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: beleg['undo'].update(reverts='z'), ['history_controlled'])

    def test_alle_sicheren_gewaehlt(self):
        self.pruefe(lambda app, pins, plan, fixture, spur, beleg: spur['snapshots']['before'].update(pending_safe_ids=['p1', 'p2']),
                    ['all_safe_selected'])

    def test_kontext_bindet_spur_und_pins(self):
        app, pins, plan, fixture, spur, beleg = welt()
        roh = lz.kanonisch(spur)
        k = lz.kontext(pins, plan, roh, flaggen(app, pins, plan, fixture, spur, beleg))
        self.assertEqual(k['trace_sha256'], hashlib.sha256(roh).hexdigest())
        self.assertEqual((k['schema'], k['evidence_kind'], k['app_commit']), ('a148-lifecycle-context/1', 'native_reported', COMMIT))
        self.assertEqual((k['fixture_sha256'], k['plan_sha256']), (pins['fixture_sha256'], pins['plan_sha256']))


class SwiftUndBericht(unittest.TestCase):
    """Lehren aus der Transportkorrektur am Grenzfall-Harness (ChatGPT @7626689), hier von Anfang an."""

    def test_vorpruefen_vor_swift(self):
        gut = {'kopf': COMMIT, 'sauber': True, 'export_test': True}
        self.assertIsNone(lz.vorpruefen(gut, COMMIT))
        for aenderung, code in (({'export_test': False}, 'EXPORT_TEST_FEHLT'), ({'kopf': 'b' * 40}, 'APP_PIN'),
                                ({'sauber': False}, 'APP_NICHT_SAUBER')):
            with self.assertRaises(lz.Abbruch) as fehler:
                lz.vorpruefen(dict(gut, **aenderung), COMMIT)
            self.assertTrue(str(fehler.exception).startswith(code))

    def test_main_startet_swift_nie_bei_falschem_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'neu'
            app = {'kopf': 'b' * 40, 'sauber': True, 'export_test': True}
            with mock.patch.object(lz, 'git', return_value=lz.VERGLEICH_BLOB), \
                    mock.patch.object(lz, 'app_pruefen', return_value=app), \
                    mock.patch.object(lz, 'swift', side_effect=AssertionError('Swift gestartet')):
                with self.assertRaises(lz.Abbruch):
                    lz.main(['--app', tmp, '--app-commit', COMMIT, '--out', str(out), '--seeds', '1-2',
                             '--vergleich', tmp, '--comparison-commit', 'c' * 40])
            self.assertFalse(out.exists())

    def test_rc_nur_als_ganze_null(self):
        self.assertTrue(lz.rc_null({'rc': 0}))
        for schritt in ({'rc': 1}, {'rc': False}, {'rc': '0'}, {'rc': None}, {}, None):
            self.assertFalse(lz.rc_null(schritt), schritt)

    def test_swift_ok_braucht_alle_drei_schritte_und_denselben_stand(self):
        app = {'kopf': COMMIT, 'sauber': True, 'export_test': True}
        laeufe = {k: {'rc': 0, 'sekunden': 1.0} for k in ('bau', 'plan', 'run')}
        self.assertTrue(lz.swift_ok(laeufe, app, dict(app)))
        for k in ('bau', 'plan', 'run'):
            self.assertFalse(lz.swift_ok(dict(laeufe, **{k: {'rc': 1}}), app, dict(app)))
        self.assertFalse(lz.swift_ok({'bau': {'rc': 0}}, app, dict(app)))
        self.assertFalse(lz.swift_ok(laeufe, app, dict(app, sauber=False)))
        self.assertFalse(lz.swift_ok(laeufe, app, dict(app, kopf='b' * 40)))

    def bericht(self):
        app, pins, plan, fixture, spur, beleg = welt()
        spur_roh = lz.kanonisch(spur) + b'\n'
        kontext_roh = lz.kanonisch(lz.kontext(pins, plan, spur_roh, flaggen(app, pins, plan, fixture, spur, beleg))) + b'\n'
        bericht = {'schema': 'a148-lifecycle-report/1', 'comparison_commit': 'c' * 40, 'app_commit': COMMIT,
                   'fixture_sha256': pins['fixture_sha256'], 'plan_sha256': pins['plan_sha256'],
                   'trace_sha256': hashlib.sha256(spur_roh).hexdigest(), 'context_sha256': hashlib.sha256(kontext_roh).hexdigest(),
                   'checks': 30, 'findings': [], 'unknown': [], 'status': 'PASS'}
        return bericht, (pins, plan, spur_roh, kontext_roh, 'c' * 40)

    def test_bericht_gebunden_und_stimmig(self):
        bericht, rest = self.bericht()
        self.assertTrue(lz.bericht_vollstaendig(bericht, *rest))
        self.assertTrue(lz.bericht_vollstaendig(dict(bericht, findings=['F6_X'], status='FINDING'), *rest))
        self.assertTrue(lz.bericht_vollstaendig(dict(bericht, unknown=['F8_UNMEASURED'], status='UNMEASURED'), *rest))
        for aenderung in ({'plan_sha256': 'q' * 64}, {'fixture_sha256': 'g' * 64}, {'trace_sha256': '0' * 64},
                          {'context_sha256': '0' * 64}, {'comparison_commit': 'd' * 40}, {'app_commit': 'b' * 40},
                          {'schema': 'a148-lifecycle-report/2'}, {'status': 'OK'}, {'findings': ['F6_X']},
                          {'checks': 0}, {'checks': '30'}, {'unknown': None}):
            self.assertFalse(lz.bericht_vollstaendig(dict(bericht, **aenderung), *rest), aenderung)
        ohne = dict(bericht)
        del ohne['status']
        self.assertFalse(lz.bericht_vollstaendig(ohne, *rest))


class Bestanden(unittest.TestCase):
    def test_nur_mit_gemessenem_ergebnis(self):
        self.assertTrue(lz.bestanden(True, {'PASS': 3, 'NICHT_IM_VERTRAG': 9}))
        self.assertFalse(lz.bestanden(True, {'NICHT_IM_VERTRAG': 12}))
        self.assertFalse(lz.bestanden(True, {}))
        self.assertFalse(lz.bestanden(True, {'PASS': 3, 'UNMEASURED': 1}))
        self.assertFalse(lz.bestanden(True, {'PASS': 3, 'FINDING': 1}))
        self.assertFalse(lz.bestanden(False, {'PASS': 3}))


if __name__ == '__main__':
    unittest.main()

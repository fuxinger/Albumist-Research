"""Tests für inhalte.py ohne Swift: jeder Weg gegen die Mediathek, Pins vor dem Lauf, Flags nur aus Belegen, Bindung
des Berichts, kein Swift bei falschem Pin."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import inhalte as ih
import lebenszyklus as lz

COMMIT = 'a' * 40
STUNDE = 3_600
ORT = {'latitude': 41.9, 'longitude': 12.5}


def mediathek():
    fotos = [{'id': 'asset-%06d' % i, 'kind': 'image', 'subtypes': 0, 'creation_date': 1_700_000_000 + i * 3_600, 'duration': 0,
              'is_favorite': False, 'pixel_width': 4032, 'pixel_height': 3024, 'location': ORT} for i in range(1, 9)]
    fotos.append({'id': 'asset-000009', 'kind': 'image', 'subtypes': 0, 'duration': 0, 'is_favorite': False,
                  'pixel_width': 10, 'pixel_height': 10})
    return {'schema': 'a148-outcome-fixture/1', 'data_class': 'synthetic', 'seed': 7, 'description': 'seed 7: 9 photos',
            'settings': {'calendar': 'UTC', 'title_language': 'german', 'root_folder_title': ''}, 'assets': fotos,
            'albums': [{'id': 'user-0', 'title': 'Mein Album 0', 'members': ['asset-000002', 'asset-000001']},
                       {'id': 'user-1', 'title': 'Mein Album 1', 'members': ['asset-000005']}]}


def weg(modus, **felder):
    return dict({'schema': 'a148-outcome-way/1', 'data_class': 'synthetic', 'app_commit': COMMIT, 'seed': 7, 'mode': modus}, **felder)


def wege(fixture):
    ids = sorted(a['id'] for a in fixture['assets'])
    return {
        'repeat': weg('repeat', later_seconds=STUNDE + 60),
        'permutation': weg('permutation', asset_order=list(reversed(ids)), album_order=['user-1', 'user-0']),
        'timezone': weg('timezone', zone='Asia/Tokyo'),
        'append': weg('append', cut=ih.mikro(1_700_000_000 + 4 * 3_600),
                      early=['asset-000001', 'asset-000002', 'asset-000003', 'asset-000009'], later_seconds=STUNDE + 60),
        'delete': weg('delete', extra=[{'id': 'extra-000001', 'copy_of': 'asset-000004',
                                        'creation_date': ih.mikro(1_700_000_000 + 4 * 3_600) + 1_000_000}], later_seconds=STUNDE + 60),
        'resume': weg('resume', checks=40, pauses=[3] + [5] * 59, later_seconds=STUNDE + 60),
    }


def lauf(fertig=True, uhr=0, zeit=0.0, offen=0, pause=None, gedrosselt=False):
    """Ein Lauf, während dessen beide Uhren stehen (so in der Welt der Eigenschaftstests)."""
    return {'complete': fertig, 'paused': pause, 'clock_start': uhr, 'clock_end': uhr, 'time_start': zeit, 'time_end': zeit,
            'places_pending_online': offen, 'places_throttled': gedrosselt, 'online_requests': 0}


def seite(fixture, laeufe, zone='UTC'):
    return {'zone': zone, 'settings': {'titleLanguage': 'de', 'rootFolderTitle': ''},
            'user': {'overrides': 0, 'rules': 0, 'ignored': 0, 'managed_albums': 0, 'plans': 0},
            'geocoder': 'FakeGeocoder', 'content': 'FakeContentAnalyzer without labels or text', 'runs': laeufe,
            'final_photos': sorted(a['id'] for a in fixture['assets']),
            'final_albums': sorted(({'id': a['id'], 'members': sorted(a['members'])} for a in fixture['albums']), key=lambda a: a['id'])}


def beleg(fixture, modus='repeat'):
    spaeter = lauf(True, 3_660_000_000, 3_660.0)
    rechts = {'repeat': [lauf(), spaeter], 'append': [lauf(), dict(spaeter)], 'delete': [lauf(), dict(spaeter)],
              'resume': [lauf(False, pause='thermal'), lauf(False, 10, 1.0, pause='thermal'), lauf(True, 10 + 3_660_000_000, 3_661.0)]}
    return {'schema': 'a148-outcome-evidence/1', 'data_class': 'synthetic', 'app_commit': COMMIT, 'seed': 7, 'mode': modus,
            'settings_equal': True, 'left': seite(fixture, [lauf()]),
            'right': seite(fixture, rechts.get(modus, [lauf()]), 'Asia/Tokyo' if modus == 'timezone' else 'UTC')}


APP = {'kopf': COMMIT, 'sauber': True, 'export_test': True}
SEITEN = ({'app_commit': COMMIT, 'snapshot': {}}, {'app_commit': COMMIT, 'snapshot': {}})


def flaggen(fixture, w, b, unveraendert=True, welt=True, seiten=SEITEN):
    plan = {'app_commit': COMMIT, 'mode': w['mode']}
    return ih.flaggen(APP, True, fixture, w, plan, b, seiten, unveraendert, welt, STUNDE)


class Wege(unittest.TestCase):
    def test_jeder_modus_passt(self):
        fixture = mediathek()
        for modus, w in wege(fixture).items():
            self.assertEqual(ih.weg_pruefen(fixture, w, modus, COMMIT, STUNDE), ('GEPRUEFT', []), modus)

    def test_kopf_grund_und_felder(self):
        fixture = mediathek()
        self.assertEqual(ih.weg_pruefen(fixture, weg('repeat', app_commit='b' * 40), 'repeat', COMMIT, STUNDE)[0], 'FEHLER')
        self.assertEqual(ih.weg_pruefen(fixture, weg('append', unsupported='kein Tag'), 'append', COMMIT, STUNDE),
                         ('NICHT_IM_VERTRAG', ['kein Tag']))
        self.assertEqual(ih.weg_pruefen(fixture, weg('append', unsupported='x', cut=1), 'append', COMMIT, STUNDE)[0], 'FEHLER')
        self.assertEqual(ih.weg_pruefen(fixture, weg('repeat', zone='Asia/Tokyo'), 'repeat', COMMIT, STUNDE)[0], 'FEHLER')

    def test_falsche_wege(self):
        fixture = mediathek()
        ids = sorted(a['id'] for a in fixture['assets'])
        falsch = {
            'permutation': [dict(wege(fixture)['permutation'], asset_order=ids), dict(wege(fixture)['permutation'], asset_order=ids[1:])],
            'timezone': [weg('timezone', zone='Europe/Berlin')],
            'append': [dict(wege(fixture)['append'], early=['asset-000001']), dict(wege(fixture)['append'], cut=0, early=[])],
            'delete': [dict(wege(fixture)['delete'], extra=[{'id': 'asset-000001', 'copy_of': 'asset-000004', 'creation_date': 0}]),
                       dict(wege(fixture)['delete'], extra=[{'id': 'extra-000001', 'copy_of': 'asset-000004', 'creation_date': 1}]),
                       dict(wege(fixture)['delete'], extra=[])],
            'resume': [dict(wege(fixture)['resume'], pauses=[40] + [5] * 59), dict(wege(fixture)['resume'], pauses=[3] * 59),
                       dict(wege(fixture)['resume'], later_seconds=STUNDE)],
            'repeat': [weg('repeat'), weg('repeat', later_seconds=STUNDE), weg('repeat', later_seconds=float(STUNDE + 60))],
        }
        falsch['append'].append({k: v for k, v in wege(fixture)['append'].items() if k != 'later_seconds'})
        falsch['delete'].append(dict(wege(fixture)['delete'], later_seconds=str(STUNDE + 60)))
        for modus, liste in falsch.items():
            for w in liste:
                self.assertEqual(ih.weg_pruefen(fixture, w, modus, COMMIT, STUNDE)[0], 'FEHLER', (modus, w))


class Pinnen(unittest.TestCase):
    def test_plan_und_pins_vor_dem_lauf(self):
        fixture = mediathek()
        with tempfile.TemporaryDirectory() as ordner:
            export = Path(ordner)
            (export / 'fixture').mkdir()
            (export / 'ways').mkdir()
            roh = json.dumps(fixture).encode()
            (export / 'fixture' / '7.json').write_bytes(roh)
            alle = wege(fixture)
            alle['append'] = weg('append', unsupported='kein Tag')
            for modus, w in alle.items():
                if modus != 'delete':
                    (export / 'ways' / ('7-%s.json' % modus)).write_bytes(json.dumps(w).encode())
            ergebnis = ih.pinnen(export, [7], COMMIT, STUNDE)
            self.assertEqual(ergebnis['7-append']['status'], 'NICHT_IM_VERTRAG')
            self.assertEqual(ergebnis['7-delete']['status'], 'FEHLER')
            self.assertFalse((export / 'pins' / '7-append.json').exists())
            pins = json.loads((export / 'pins' / '7-resume.json').read_bytes())
            plan_roh = (export / 'plan' / '7-resume.json').read_bytes()
            self.assertEqual(pins, {'plan_sha256': lz.sha256(plan_roh), 'final_input_sha256': lz.sha256(roh),
                                    'way_sha256': lz.sha256((export / 'ways' / '7-resume.json').read_bytes())})
            plan = json.loads(plan_roh)
            self.assertEqual(plan['asset_ids'], sorted(a['id'] for a in fixture['assets']))
            self.assertEqual((plan['mode'], plan['final_input_sha256']), ('resume', lz.sha256(roh)))


class Flaggen(unittest.TestCase):
    def test_alle_wahr_je_modus(self):
        fixture = mediathek()
        for modus, w in wege(fixture).items():
            self.assertTrue(all(flaggen(fixture, w, beleg(fixture, modus)).values()), modus)

    def test_jede_flagge_einzeln(self):
        fixture = mediathek()
        w = wege(fixture)['repeat']

        def bruch(aendern, **weiter):
            b = beleg(fixture)
            aendern(b)
            return {k for k, v in flaggen(fixture, w, b, **weiter).items() if not v}

        self.assertEqual(bruch(lambda b: b.update(app_commit='b' * 40)), {'build_verified'})
        self.assertEqual(bruch(lambda b: None, seiten=({'app_commit': 'b' * 40, 'snapshot': {}}, SEITEN[1])), {'build_verified'})
        self.assertEqual(bruch(lambda b: None, unveraendert=False), {'same_final_input'})
        self.assertEqual(bruch(lambda b: b['right']['final_photos'].append('extra-000001')), {'same_final_input'})
        self.assertEqual(bruch(lambda b: b['left']['final_albums'][0]['members'].pop()), {'same_final_input'})
        self.assertEqual(bruch(lambda b: b['right']['settings'].update(rootFolderTitle='X')), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b.update(settings_equal=False)), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b.pop('settings_equal')), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: [s['settings'].update(enabledAreas=['trips', 'places']) for s in (b['left'], b['right'])]
                               + [b['right']['settings'].update(enabledAreas=['places', 'trips'])]), set())
        self.assertEqual(bruch(lambda b: [b['left']['settings'].update(enabledAreas=['trips', 'places']),
                                          b['right']['settings'].update(enabledAreas=['trips'])]), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b['right']['user'].update(overrides=1)), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b['right'].update(zone='Asia/Tokyo')), {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b['right']['runs'][0].update(complete=False, paused='thermal')), {'complete_analysis'})
        self.assertEqual(bruch(lambda b: None, seiten=(SEITEN[0], {'app_commit': COMMIT, 'snapshot': None})), {'complete_analysis'})
        self.assertEqual(bruch(lambda b: b['left']['runs'][0].update(places_throttled=True)), {'cooldown_complete'})
        self.assertEqual(bruch(lambda b: b['right']['runs'][1].update(places_throttled=True)), {'cooldown_complete'})
        self.assertEqual(bruch(lambda b: b['right']['runs'][1].update(clock_start=1_000)), {'cooldown_complete'})
        self.assertEqual(bruch(lambda b: b['right']['runs'][1].update(time_start=10.0)), {'cooldown_complete'})
        self.assertEqual(bruch(lambda b: b['right']['runs'][0].update(time_end='0')), {'cooldown_complete'})
        self.assertEqual(bruch(lambda b: [s['settings'].update(titleLanguage='german') for s in (b['left'], b['right'])]),
                         {'same_settings_and_decisions'})
        self.assertEqual(bruch(lambda b: b['right'].update(geocoder='Apple')), {'same_controlled_geocoder'})
        self.assertEqual(bruch(lambda b: None, welt=False), {'same_controlled_geocoder'})

    def test_resume_braucht_eine_tatsaechliche_thermische_pause(self):
        fixture = mediathek()
        w = wege(fixture)['resume']
        b = beleg(fixture, 'resume')
        self.assertEqual(ih.thermische_pausen(b['right']['runs']), 2)
        for vorher in ([], [lauf()], [lauf(False)], [lauf(True, pause='thermal')], [lauf(False, pause='thermal')]):
            with self.subTest(vorher=vorher):
                b['right']['runs'] = vorher + [lauf(True, 3_660_000_000, 3660)]
                soll = vorher == [lauf(False, pause='thermal')]
                self.assertEqual(flaggen(fixture, w, b)['complete_analysis'], soll)
                self.assertEqual(ih.thermische_pausen(b['right']['runs']), int(soll))

    def test_pause_braucht_die_stunde_auf_beiden_uhren(self):
        fixture = mediathek()
        w = wege(fixture)['resume']
        for uhr, zeit, abgelaufen in ((10 + 3_000_000_000, 3_661.0, False), (10 + 3_660_000_000, 3_000.0, False),
                                      (10 + 3_600_000_000, 3_601.0, True), (9 + 3_600_000_000, 3_601.0, False),
                                      (10 + 3_600_000_000, 3_600.5, False)):
            b = beleg(fixture, 'resume')
            b['right']['runs'][-1].update(clock_start=uhr, clock_end=uhr, time_start=zeit, time_end=zeit)
            self.assertEqual(flaggen(fixture, w, b)['cooldown_complete'], abgelaufen, (uhr, zeit))
        b = beleg(fixture, 'resume')
        b['right']['runs'][0]['paused'] = 'userPaused'
        self.assertFalse(flaggen(fixture, w, b)['complete_analysis'], 'nur die gezählte Pause der Bedingungen')

    def test_offene_orte_allein_brechen_die_stunde_nicht(self):
        """Orte, die nach einer Antwort offen bleiben, starten die Stunde nicht (A148 Probelauf p1: 148, 337, 15 offen)."""
        fixture = mediathek()
        for modus, w in wege(fixture).items():
            b = beleg(fixture, modus)
            for s in (b['left'], b['right']):
                for r in s['runs']:
                    r['places_pending_online'] = 148
            self.assertTrue(flaggen(fixture, w, b)['cooldown_complete'], modus)

    def test_einstellungen_wie_die_mediathek_sie_nennt(self):
        fixture = mediathek()
        self.assertTrue(ih.einstellungen_wie_fixture({'titleLanguage': 'de', 'rootFolderTitle': ''}, fixture))
        for einstellungen in ({'titleLanguage': 'en', 'rootFolderTitle': ''}, {'titleLanguage': 'de', 'rootFolderTitle': 'Albumist'},
                              {'titleLanguage': 'de'}):
            self.assertFalse(ih.einstellungen_wie_fixture(einstellungen, fixture), einstellungen)
        fremd = copy.deepcopy(fixture)
        fremd['settings']['title_language'] = 'klingonisch'
        self.assertFalse(ih.einstellungen_wie_fixture({'titleLanguage': 'de', 'rootFolderTitle': ''}, fremd))


class Geocoder(unittest.TestCase):
    """Beide Schreibweisen des Test-Geocoders sind ein Beleg, ein anderer Geocoder im Export nicht."""
    VORGABE = 'init(calendar: Calendar, geocoder: any ReverseGeocoding = FakeGeocoder()) {\n  geocoder: geocoder, map: m\n}'

    def belegt(self, quelle, export=ih.WELT, teil=''):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)
            (app / ih.ANALYSE).parent.mkdir(parents=True)
            (app / ih.ANALYSE).write_text(quelle)
            (app / ih.EXPORT_TEST).write_text(export)
            (app / ih.EXPORT_TEST.replace('.swift', '+Way.swift')).write_text(teil)
            return ih.welt_belegt(app)

    def test_fest_eingetragen_oder_vorgabe(self):
        self.assertTrue(self.belegt('geocoder: FakeGeocoder(), map: m'))
        self.assertTrue(self.belegt(self.VORGABE, teil='try Analysis(assets, albums: albums)'))

    def test_anderer_geocoder_oder_andere_welt_ist_kein_beleg(self):
        self.assertFalse(self.belegt(self.VORGABE, teil='try Analysis(assets, geocoder: Echt())'))
        self.assertFalse(self.belegt(self.VORGABE.replace('FakeGeocoder', 'Echt')))
        self.assertFalse(self.belegt(self.VORGABE, export='kein typealias'))


class Umfang(unittest.TestCase):
    def test_zaehlt_was_der_vergleich_sah(self):
        album = {'albumID': 'user-0'}
        snapshot = {'open': [{}, {}], 'dismissed': [], 'withheld': [{}], 'standins': [{}],
                    'matches': [{'proposal': 'a', 'content': {'best': album, 'alternatives': [], 'same_name_albums': []}},
                                {'proposal': 'b', 'content': {'best': None, 'alternatives': [], 'same_name_albums': []}},
                                {'proposal': 'c', 'content': {'best': None, 'alternatives': [album], 'same_name_albums': []}}]}
        self.assertEqual(ih.umfang(snapshot), {'open': 2, 'dismissed': 0, 'withheld': 1, 'standins': 1, 'matches_with_album': 2})
        self.assertEqual(ih.umfang(None), {})


class Bericht(unittest.TestCase):
    def test_bindung_und_status(self):
        pins = {'plan_sha256': 'c' * 64}
        plan = {'app_commit': COMMIT, 'mode': 'repeat'}
        roh = {'left': b'L', 'right': b'R'}
        bericht = {'schema': 'a148-outcome-report/1', 'comparison_commit': 'd' * 40, 'app_commit': COMMIT, 'plan_sha256': 'c' * 64,
                   'left_sha256': lz.sha256(b'L'), 'right_sha256': lz.sha256(b'R'), 'context_sha256': lz.sha256(b'K'),
                   'mode': 'repeat', 'not_a_gate': True, 'checks': 9, 'findings': {}, 'unknown': [], 'status': 'PASS'}
        self.assertTrue(ih.bericht_vollstaendig(bericht, pins, plan, roh, b'K', 'd' * 40))
        for aenderung in ({'left_sha256': lz.sha256(b'X')}, {'mode': 'delete'}, {'status': 'FINDING'},
                          {'findings': {'F5_OPEN': 1}}, {'findings': []}, {'not_a_gate': False}):
            self.assertFalse(ih.bericht_vollstaendig(dict(bericht, **aenderung), pins, plan, roh, b'K', 'd' * 40), aenderung)
        self.assertTrue(ih.bericht_vollstaendig(dict(bericht, findings={'F5_OPEN': 1}, status='FINDING'), pins, plan, roh, b'K',
                                                'd' * 40))


class Abbruch(unittest.TestCase):
    def test_kein_swift_bei_falschem_pin(self):
        with tempfile.TemporaryDirectory() as ordner:
            vergleich = Path(ordner) / 'v'
            vergleich.mkdir()
            with mock.patch.object(lz, 'git', side_effect=lambda pfad, *args: ih.VERGLEICH_BLOBS.get(args[-1], 'x')), \
                    mock.patch.object(ih, 'app_pruefen', return_value={'kopf': 'b' * 40, 'sauber': True, 'export_test': True}), \
                    mock.patch.object(lz, 'swift') as swift:
                with self.assertRaises(lz.Abbruch):
                    ih.main(['--app', ordner, '--app-commit', COMMIT, '--out', str(Path(ordner) / 'neu'), '--seeds', '1',
                             '--vergleich', str(vergleich), '--comparison-commit', 'd' * 40])
                swift.assert_not_called()
            self.assertFalse((Path(ordner) / 'neu').exists())


if __name__ == '__main__':
    unittest.main()

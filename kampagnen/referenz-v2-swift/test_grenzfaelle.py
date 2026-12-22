"""Tests des Harness ohne Swift: Pins, die Kopie ohne Wahrheit, die Uhr am Zuhause und die Bindung des Kontexts."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import grenzfaelle as g

HEIM = {'city': 's-home', 'country': 's-land1', 'lat': 20, 'lon': 10}


def foto(ident, versatz, lat=20):
    return {'id': ident, 'captured_at': '2024-03-31T12:00:00Z', 'offset_minutes': versatz, 'kind': 'photo', 'subtypes': [],
            'location': {'city': None, 'country': None, 'lat': lat, 'lon': 10}, 'ignored': False, 'excluded': False}


class Satz(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.panel = Path(self.tmp.name) / 'panel'
        for ordner in ('input', 'actions', 'reference', 'truth'):
            (self.panel / ordner).mkdir(parents=True)
            (self.panel / ordner / 'fall.json').write_bytes(b'{"ordner": "%s"}' % ordner.encode())
        zeile = {'case': 'fall'}
        for ordner, feld in (('input', 'input_sha256'), ('actions', 'actions_sha256')):
            zeile[feld] = hashlib.sha256((self.panel / ordner / 'fall.json').read_bytes()).hexdigest()
        manifest = {'schema': 'a141-boundary-manifest/1', 'app_commit': 'a' * 40, 'cases': [zeile]}
        (self.panel / 'manifest.json').write_bytes(json.dumps(manifest).encode())
        self.pin = hashlib.sha256((self.panel / 'manifest.json').read_bytes()).hexdigest()

    def tearDown(self):
        self.tmp.cleanup()

    def test_pins_stimmen(self):
        self.assertEqual(g.satz_pruefen(self.panel, self.pin)['app_commit'], 'a' * 40)

    def test_falscher_manifest_pin_bricht_ab(self):
        with self.assertRaisesRegex(g.Abbruch, 'MANIFEST_PIN'):
            g.satz_pruefen(self.panel, 'b' * 64)

    def test_veraenderte_eingabe_bricht_ab(self):
        (self.panel / 'input' / 'fall.json').write_bytes(b'{"ordner": "anders"}')
        with self.assertRaisesRegex(g.Abbruch, 'DATEI_PIN:input/fall'):
            g.satz_pruefen(self.panel, self.pin)

    def test_swift_bekommt_keine_wahrheit(self):
        ziel = Path(self.tmp.name) / 'eingabe'
        g.nur_eingabe(self.panel, ziel)
        self.assertEqual(sorted(p.name for p in ziel.iterdir()), ['actions', 'input', 'manifest.json'])


class Heimuhr(unittest.TestCase):
    def test_ziel_mit_sommerzeit_stoert_nicht(self):
        eingabe = {'assets': [foto('h', 0), foto('z1', 60, lat=40), foto('z2', 120, lat=40)]}
        self.assertTrue(g.heimuhr_utc(eingabe, {'confirmed_home_locations': [HEIM]}))

    def test_eigene_uhr_am_zuhause_ist_nicht_kontrolliert(self):
        eingabe = {'assets': [foto('h', 60), foto('z', 0, lat=40)]}
        self.assertFalse(g.heimuhr_utc(eingabe, {'confirmed_home_locations': [HEIM]}))

    def test_ohne_bestaetigtes_zuhause_zaehlt_jedes_foto(self):
        self.assertFalse(g.heimuhr_utc({'assets': [foto('h', 0), foto('z', 120, lat=40)]}, {'confirmed_home_locations': []}))
        self.assertTrue(g.heimuhr_utc({'assets': [foto('h', 0), foto('o', None)]}, {'confirmed_home_locations': []}))


class Kontext(unittest.TestCase):
    APP = {'kopf': 'a' * 40, 'kopf_gleich': True, 'sauber': True, 'kern_fuenf': True, 'album_fuenf': True,
           'export_test': True}
    ZEILE = {'case': 'fall', 'input_sha256': 'c' * 64, 'actions_sha256': 'd' * 64}

    def kontext(self, app=None, bau_ok=True, heime=(HEIM,), vorschlaege=False):
        return g.kontext(self.ZEILE, 'a' * 40, b'{"x":1}', {'assets': [foto('h', 0)]},
                         {'confirmed_home_locations': list(heime)}, app or self.APP, bau_ok, vorschlaege)

    def test_bindung_an_eingabe_und_export(self):
        k = self.kontext()
        self.assertEqual((k['schema'], k['case'], k['app_commit'], k['evidence_kind']),
                         ('a148-boundary-context/1', 'fall', 'a' * 40, 'native_reported'))
        self.assertEqual(k['observation_sha256'], hashlib.sha256(b'{"x":1}').hexdigest())
        self.assertEqual((k['input_sha256'], k['actions_sha256']), ('c' * 64, 'd' * 64))

    def test_nur_belegte_flags_sind_wahr(self):
        f = self.kontext()['flags']
        # genau die zehn Flags von boundary_compare.CONTEXT (@1692af8)
        self.assertEqual(set(f), set('build_verified input_replayed clock_geocoder_controlled home_context_controlled '
                                     'classification_complete core_scope_complete core_config_five '
                                     'proposal_scope_complete r2_active shared_actor_controlled'.split()))
        self.assertFalse(f['proposal_scope_complete'] or f['shared_actor_controlled'])
        self.assertTrue(all(f[k] for k in ('build_verified', 'input_replayed', 'clock_geocoder_controlled',
                                           'home_context_controlled', 'classification_complete', 'core_scope_complete',
                                           'core_config_five', 'r2_active')))

    def test_alben_nur_mit_der_ganzen_analyse_und_der_schwelle_im_quelltext(self):
        self.assertTrue(self.kontext(vorschlaege=True)['flags']['proposal_scope_complete'])
        self.assertFalse(self.kontext(app=dict(self.APP, album_fuenf=False))['flags']['r2_active'])

    def test_fremder_stand_oder_roter_bau_ist_nicht_belegt(self):
        self.assertFalse(self.kontext(app=dict(self.APP, kopf_gleich=False))['flags']['build_verified'])
        self.assertFalse(self.kontext(app=dict(self.APP, sauber=False))['flags']['build_verified'])
        self.assertFalse(self.kontext(bau_ok=False)['flags']['build_verified'])
        self.assertFalse(self.kontext(app=dict(self.APP, kern_fuenf=False))['flags']['core_config_five'])
        self.assertFalse(self.kontext(heime=(HEIM, HEIM))['flags']['home_context_controlled'])


class Alben(unittest.TestCase):
    KERN = g.kanonisch({'core_trips': [['a', 'b']], 'place_proposals': None, 'trip_proposals': None})
    WELT = {'proposals': [{'kind': 'trip', 'members': ['a', 'b']}, {'kind': 'trip', 'members': []},
                          {'kind': 'placeCollection(AlbumistCore.PlaceLevel.locality)', 'members': ['a']},
                          {'kind': 'frequentPlace', 'members': ['c']},
                          {'kind': 'chronology(AlbumistCore.ChronologyGranularity.month)', 'members': ['a', 'b', 'c']}]}

    def test_vorschlaege_ergaenzen_die_erkennung(self):
        roh, mit = g.vorschlaege_ergaenzen(self.KERN, self.WELT, [])
        self.assertTrue(mit)
        self.assertEqual(json.loads(roh), {'core_trips': [['a', 'b']], 'trip_proposals': [['a', 'b']],
                                           'place_proposals': [['a'], ['c']]})

    def test_gestoerte_oder_fehlende_analyse_bleibt_ungemessen(self):
        self.assertEqual(g.vorschlaege_ergaenzen(self.KERN, self.WELT, ['PAUSIERT']), (self.KERN, False))
        self.assertEqual(g.vorschlaege_ergaenzen(self.KERN, None, []), (self.KERN, False))

    def test_auch_die_ganze_analyse_bekommt_keine_wahrheit(self):
        with tempfile.TemporaryDirectory() as tmp:
            panel, ziel = Path(tmp) / 'panel', Path(tmp) / 'welten'
            dateien = {'reference': {'assets': [], 'truth': {'home_assets': ['h']}, 'provenance': {'seed': '0'}},
                       'actions': {'confirmed_home_locations': [HEIM]}, 'input': {'test_clock': '2025-01-01T00:00:00Z'}}
            for ordner, inhalt in dateien.items():
                (panel / ordner).mkdir(parents=True)
                (panel / ordner / 'fall.json').write_bytes(g.kanonisch(inhalt))
            pin = g.sha256((panel / 'reference' / 'fall.json').read_bytes())
            satz = g.welten_schreiben(panel, {'cases': [{'case': 'fall', 'fixture_sha256': pin}]}, ziel)
            self.assertEqual(json.loads((ziel / 'fixtures' / 'fall.json').read_bytes()), {'assets': []})
            zeile = json.loads((ziel / 'manifest.json').read_bytes())
            self.assertEqual((zeile['clock'], zeile['cases'][0]['confirmed_home']), ('2025-01-01T00:00:00Z', HEIM))
            self.assertEqual(satz['uhr'], '2025-01-01T00:00:00Z')
            with self.assertRaisesRegex(g.Abbruch, 'DATEI_PIN:reference/fall'):
                g.welten_schreiben(panel, {'cases': [{'case': 'fall', 'fixture_sha256': 'e' * 64}]}, Path(tmp) / 'zwei')


if __name__ == '__main__':
    unittest.main()

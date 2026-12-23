#!/usr/bin/env python3
"""Tests für a141.py (A148 B3: ChatGPTs Generator A141 r3 durch die App), ohne Swift.

ChatGPTs Generator kommt vom gepinnten Commit seines r3-Zweigs (git archive, wie test_welten.py). Die Beobachtungen sind
erfunden: so, wie `WorldExportTests` sie schreibt, wenn die App alles nach Fuchs' Regeln macht („perfekt“), oder gezielt
anders, damit jede Art von Fund einmal auftritt. Aufruf:
`python3 -I -m unittest discover -s kampagnen/referenz-v2-swift -p 'test_a141.py'`.
"""
import copy
from collections import defaultdict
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

GENERATOR = ('b710436171c3caa46d0db9065bf62de7b2b2c22c', 'kampagnen/generator-v2')
KOPF = 'c' * 40
A = G = PINS = BEISPIELE = ORDNER = PFAD = None
WELTEN = {}


def setUpModule():
    global A, G, PINS, BEISPIELE, ORDNER, PFAD
    ORDNER = tempfile.TemporaryDirectory()
    PFAD = tw.auspacken(Path(ORDNER.name), *GENERATOR)
    spec = importlib.util.spec_from_file_location('a141', HIER / 'a141.py')
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    G, PINS, BEISPIELE = A.generator_laden(PFAD)


def tearDownModule():
    for name in ('generator_r3', 'plan_r3'):
        sys.modules.pop(name, None)
    ORDNER.cleanup()


def welt(seed: int):
    """Mediathek, Wahrheit und `Welt` eines Seeds (einmal je Lauf erzeugt)."""
    if seed not in WELTEN:
        library, truth, roh, serien = A.erzeugen(G, BEISPIELE, seed)
        WELTEN[seed] = (library, truth, roh, serien)
    library, truth, roh, serien = WELTEN[seed]
    return library, truth, A.Welt(library, truth)


def perfekt(w, modus: str = 'auto') -> dict:
    """Was die App nach Fuchs' Regeln zeigt: jede eigene Reise mit ihren Fotos, die Routine-Besuche im Ortsalbum ihrer
    Stadt, die Frage, wo sie verlangt ist, das Zuhause am Wohnort, seine Fotos „zu Hause“."""
    reisen, orte = [], defaultdict(set)
    for i in w.reihe:
        x = w.soll[i]
        sauber = set(x['required_clean_members'])
        if x['decision'] == 'own_trip' and sauber:
            reisen.append({'kind': 'trip', 'members': sorted(sauber)})
        elif x['decision'].startswith('routine_city'):
            orte[w.ort[i]] |= sauber
    alben = [{'kind': 'placeCollection(AlbumistCore.PlaceLevel.locality)', 'members': sorted(m)} for m in orte.values()]
    fragen = [{'members': sorted(w.soll[i]['required_clean_members'])} for i in w.reihe
              if w.soll[i]['question'] == 'required']
    heim = w.assets[sorted(w.heim & w.mit_ort)[0]]['location']
    return {'proposals': reisen + alben, 'questions': fragen, 'home_ids': sorted(w.heim & w.mit_ort),
            'home': {'mode': 'confirmed' if modus == 'zuhause' else 'automatic',
                     'detected': {'lat': heim['lat'], 'lon': heim['lon']}}}


def funde(w, beob: dict, modus: str = 'auto') -> set:
    return {(p[3].get('art', p[0]) if p[0] in ('ROUTINE', 'FRAGE') else p[0]) for p in A.pruefen(w, beob, modus)
            if p[2] == 'FINDING'}


def unbestimmt(w, beob: dict, modus: str = 'auto') -> list:
    return [p for p in A.pruefen(w, beob, modus) if p[2] == 'UNBESTIMMT']


def reise_von(beob: dict, members: set) -> dict:
    return next(p for p in beob['proposals'] if p['kind'] == 'trip' and set(p['members']) & members)


class Pins(unittest.TestCase):
    def test_gepinnter_generator_laedt(self):
        self.assertEqual(PINS, A.PINS)
        self.assertEqual(len(BEISPIELE), 20)

    def test_veraenderter_generator_bricht_ab(self):
        with tempfile.TemporaryDirectory() as tmp:
            kopie = Path(tmp) / 'generator-v2'
            shutil.copytree(PFAD, kopie)
            with open(kopie / 'generator_r3.py', 'a') as datei:
                datei.write('\n# anders\n')
            with self.assertRaisesRegex(A.Abbruch, 'PIN generator_r3.py'):
                A.generator_laden(kopie)
        A.generator_laden(PFAD)  # wieder der gepinnte für die übrigen Tests

    def test_zonen_stimmen_mit_der_uhr_des_generators(self):
        self.assertEqual(A.zonen_pruefen(G), len(G.PLACES) * G.N)

    def test_beispiele_werden_nachgerechnet(self):
        welt(0)
        falsch = copy.deepcopy(BEISPIELE)
        falsch[0]['truth_sha256'] = '0' * 64
        with self.assertRaisesRegex(A.Abbruch, 'Seed 0 weicht'):
            A.erzeugen(G, falsch, 0)


class Eingabe(unittest.TestCase):
    def test_swift_sieht_keine_wahrheit_und_jede_zone(self):
        library, truth, w = welt(69)
        daten = json.loads(A.eingabe(G, library))
        self.assertNotIn('truth', daten)
        self.assertNotIn('provenance', daten)
        self.assertEqual([a['id'] for a in daten['assets']], [a['id'] for a in library['assets']])
        for a in daten['assets']:
            if a['location'] is not None:
                self.assertEqual(a['location']['timezone'], A.zone(G, a['location']))
        self.assertNotIn('timezone', json.dumps(library['assets'][0]))

    def test_fall_und_manifest_mit_serien(self):
        with tempfile.TemporaryDirectory() as tmp:
            faelle, _ = A.schreiben(G, BEISPIELE, [69, 4], Path(tmp) / 'eingabe')
            manifest = json.loads((Path(tmp) / 'eingabe' / 'manifest.json').read_bytes())
            # seed 4 (semester) hat zwei Wohnorte: nur ohne Antwort
            self.assertEqual([f['case'] for f in faelle], ['a141-69-auto', 'a141-69-zuhause', 'a141-4-auto'])
            for f, m in zip(faelle, manifest['cases']):
                self.assertEqual(m['bursts'], f['fixture'] + '.bursts')
                serien = (Path(tmp) / 'eingabe' / 'fixtures' / (m['bursts'] + '.json')).read_bytes()
                self.assertEqual(A.sha256(serien), m['bursts_sha256'])
                self.assertEqual(json.loads(serien)['library_sha256'], m['fixture_sha256'])
            self.assertIsNone(manifest['cases'][0]['confirmed_home'])
            self.assertIn('timezone', manifest['cases'][1]['confirmed_home'])


class Regeln(unittest.TestCase):
    def test_perfekte_app_hat_keinen_fund(self):
        for seed in (69, 10):
            library, truth, w = welt(seed)
            for modus in ('auto', 'zuhause'):
                self.assertEqual(funde(w, perfekt(w, modus), modus), set(), (seed, modus))

    def test_jede_art_von_fund(self):
        library, truth, w = welt(69)
        e = {i: set(w.soll[i]['required_clean_members']) for i in w.reihe}
        faelle = {}
        b = perfekt(w)
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e['s-e5']]
        faelle['REISE_FEHLT'] = b
        b = perfekt(w)
        r = reise_von(b, e['s-e5'])
        teile = sorted(r['members'])
        r['members'] = teile[:10]
        b['proposals'].append({'kind': 'trip', 'members': teile[10:]})
        faelle['REISE_GETEILT'] = b
        b = perfekt(w)
        reise_von(b, e['s-e5'])['members'].pop()
        faelle['REISE_UNVOLLSTAENDIG'] = b
        b = perfekt(w)
        reise_von(b, e['s-e8'])['members'] += sorted(e['s-e5'])  # Foto zu Hause dazwischen
        faelle['REISEN_VERMISCHT'] = b
        b = perfekt(w)
        reise_von(b, e['s-e5'])['members'].append(sorted(w.heim & w.mit_ort)[0])
        faelle['HEIMFOTO_IN_REISE'] = b
        b = perfekt(w)
        b['home_ids'].append(sorted(e['s-e5'])[0])
        faelle['REISEFOTO_ZUHAUSE'] = b
        b = perfekt(w)
        b['questions'] = []
        faelle['FRAGE_FEHLT'] = b
        b = perfekt(w)
        b['questions'].append({'members': sorted(e['s-e4'])})
        faelle['FRAGE_UNERWARTET'] = b
        b = perfekt(w)
        b['proposals'] = [p for p in b['proposals'] if p['kind'] == 'trip'] + [{'kind': 'trip', 'members': sorted(e['s-e3'])}]
        faelle['ROUTINE_ALS_REISE'] = b
        b = perfekt(w)
        b['home']['detected'] = dict(w.reisen['s-e5']['destination'])
        faelle['ZUHAUSE'] = b
        for art, beob in faelle.items():
            self.assertIn(art, funde(w, beob), art)
        self.assertEqual(funde(w, faelle['ZUHAUSE'], 'zuhause') - {'ZUHAUSE'}, set())

    def test_zu_kleine_reise_ist_keine_eigene(self):
        library, truth, w = welt(10)
        klein = next(i for i in w.reihe if w.soll[i]['decision'] == 'no_own_trip')
        b = perfekt(w)
        b['proposals'].append({'kind': 'trip', 'members': sorted(w.soll[klein]['required_clean_members'])})
        self.assertEqual(funde(w, b), {'EIGENE_REISE_ZU_KLEIN'})

    def test_zwei_aufenthalte_ohne_foto_zu_hause_in_einer_reise(self):
        library, truth, w = welt(69)
        self.assertEqual(w.paar('s-e1', 's-e2'), 'ERLAUBT')
        self.assertEqual(w.paar('s-e5', 's-e8'), 'VERBOTEN')
        b = perfekt(w)
        e1, e2 = set(w.soll['s-e1']['required_clean_members']), set(w.soll['s-e2']['required_clean_members'])
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e2]
        reise_von(b, e1)['members'] += sorted(e2)
        b['questions'] = []
        self.assertEqual(funde(w, b), set())
        frage = [p for p in unbestimmt(w, b) if p[0] == 'FRAGE']
        self.assertEqual(len(frage), 4)
        self.assertIn('3 Ankünfte', frage[0][3]['grund'])
        # mit Foto zu Hause dazwischen fehlt die Frage wirklich
        b = perfekt(w)
        e5, e8 = set(w.soll['s-e5']['required_clean_members']), set(w.soll['s-e8']['required_clean_members'])
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e8]
        reise_von(b, e5)['members'] += sorted(e8)
        b['questions'] = []
        self.assertEqual(funde(w, b), {'REISEN_VERMISCHT', 'FRAGE_FEHLT'})

    def test_bildschirmfoto_ohne_ort_trennt_keine_reisen(self):
        """Seed 5459: zwischen zwei Aufenthalten in einer Stadt liegt in sechs Tagen nur ein Bildschirmfoto ohne Ort."""
        library, truth, w = welt(5459)
        ende = max(w.zeit[k] for k in w.mitglieder('s-e3') if k in w.zeit)
        start = min(w.zeit[k] for k in w.mitglieder('s-e4') if k in w.zeit)
        dazwischen = [k for k in w.heim if k in w.zeit and ende < w.zeit[k] < start]
        self.assertEqual([w.assets[k]['location'] for k in dazwischen], [None])
        self.assertEqual(w.paar('s-e3', 's-e4'), 'OFFEN')

    def test_zusammengelegte_routine_besuche(self):
        library, truth, w = welt(629)
        self.assertEqual(w.paar('s-e6', 's-e7'), 'ERLAUBT')
        ort = w.ort['s-e4']
        self.assertEqual([i for i in w.reihe if w.ort[i] == ort and w.soll[i]['decision'].startswith('routine_city')],
                         ['s-e3', 's-e4', 's-e6', 's-e7'])
        e4, e6, e7 = (set(w.soll[i]['required_clean_members']) for i in ('s-e4', 's-e6', 's-e7'))
        # Die App legt e6 und e7 (kein Foto dazwischen) in eine Reise von fünf Tagen; dann bleiben zwei kurze Besuche,
        # und auch e4 wird eine Reise (Lauf vom 17.12.2026, Seed 629).
        b = perfekt(w)
        b['proposals'] += [{'kind': 'trip', 'members': sorted(e4)}, {'kind': 'trip', 'members': sorted(e6 | e7)}]
        self.assertEqual(funde(w, b), set())
        offen = [p for p in unbestimmt(w, b) if p[0] == 'ROUTINE']
        self.assertEqual([p[1] for p in offen], ['s-e4'])
        self.assertEqual(offen[0][3]['statt'], 'ROUTINE_AUCH_ALS_REISE')
        self.assertIn('2 kurze Besuche', offen[0][3]['grund'])
        # Ohne das Zusammenlegen bleibt eine Reise für einen Routine-Besuch ein Fund, verlorene Fotos sowieso.
        b = perfekt(w)
        b['proposals'].append({'kind': 'trip', 'members': sorted(e4)})
        self.assertEqual(funde(w, b), {'ROUTINE_AUCH_ALS_REISE'})
        b = perfekt(w)
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e4]
        b['proposals'].append({'kind': 'trip', 'members': sorted(e6 | e7)})
        self.assertIn('ROUTINE_VERLOREN', funde(w, b))

    def test_besuche_mit_weniger_als_fuenf_aufnahmen(self):
        library, truth, w = welt(1719)
        ort = w.ort['s-e1']
        gleich = [i for i in w.reihe if w.ort[i] == ort and w.soll[i]['decision'].startswith('routine_city')]
        self.assertEqual([len(w.soll[i]['required_clean_members']) >= A.REISE_AB for i in gleich], [True, True, False, False])
        # Zwei Reisen und zwei Besuche mit vier Aufnahmen: für die App keine drei kurzen Reisen (Lauf 50978193054).
        e1, e2 = (set(w.soll[i]['required_clean_members']) for i in gleich[:2])
        b = perfekt(w)
        b['proposals'] += [{'kind': 'trip', 'members': sorted(e1)}, {'kind': 'trip', 'members': sorted(e2)}]
        self.assertEqual(funde(w, b), set())
        offen = [p for p in unbestimmt(w, b) if p[0] == 'ROUTINE']
        self.assertEqual([p[1] for p in offen], gleich[:2])
        self.assertIn('2 mit weniger als 5 Aufnahmen: 2 kurze Besuche', offen[0][3]['grund'])
        # Verlorene Fotos bleiben ein Fund.
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e1]
        self.assertIn('ROUTINE_VERLOREN', funde(w, b))

    def test_reise_und_routine_besuch_in_einer_reise(self):
        library, truth, w = welt(2355)
        ort = w.ort['s-e6']
        self.assertEqual([(i, w.soll[i]['decision']) for i in w.reihe if w.ort[i] == ort],
                         [('s-e2', 'routine_city'), ('s-e4', 'routine_city'), ('s-e6', 'own_trip'), ('s-e7', 'routine_city')])
        self.assertEqual(w.paar('s-e6', 's-e7'), 'ERLAUBT')
        e2, e4, e6, e7 = (set(w.soll[i]['required_clean_members']) for i in ('s-e2', 's-e4', 's-e6', 's-e7'))
        # Zwischen e6 (Reise) und e7 (Besuch) liegt kein Foto: für die App ein Aufenthalt von neun Tagen. Es bleiben drei
        # Ankünfte und zwei kurze Besuche (Dauertest-Lauf 51080520904, Seed 2355).
        def beob(zusammen: bool) -> dict:
            b = perfekt(w)
            b['proposals'] = [p for p in b['proposals'] if not (p['kind'] == 'trip' and set(p['members']) & e6)]
            b['proposals'] += [{'kind': 'trip', 'members': sorted(m)} for m in
                               ([e2, e4, e6 | e7] if zusammen else [e2, e4, e6, e7])]
            b['questions'] = [q for q in b['questions'] if not set(q['members']) & e6]
            return b
        self.assertEqual(funde(w, beob(True)), set())
        self.assertEqual({(p[0], p[1]) for p in unbestimmt(w, beob(True))},
                         {('ROUTINE', 's-e2'), ('ROUTINE', 's-e4'), ('FRAGE', 's-e6')})
        # Getrennt sind es vier Ankünfte und drei kurze Besuche: Dann fehlt die Frage wirklich.
        self.assertEqual(funde(w, beob(False)), {'FRAGE_FEHLT', 'ROUTINE_AUCH_ALS_REISE'})

    def test_besuch_am_ende_einer_reise_anderswohin(self):
        library, truth, w = welt(4635)
        paris = A.am_selben_ort(w, 's-e0')
        self.assertEqual([(w.reisen[i]['start'], w.reisen[i]['end'], w.soll[i]['decision']) for i in paris],
                         [('2024-02-07', '2024-02-09', 'routine_city'), ('2024-06-26', '2024-06-27', 'routine_city'),
                          ('2024-09-06', '2024-09-14', 'own_trip'), ('2024-12-11', '2024-12-12', 'routine_city')])
        rom = w.reihe[w.reihe.index(paris[1]) - 1]
        self.assertNotEqual(w.ort[rom], w.ort[paris[1]])
        eigen = {i: set(w.soll[i]['required_clean_members']) for i in w.reihe}

        # Rom bis 24. Juni, Paris am 26. und 27., kein Foto zu Hause dazwischen: für die App eine Reise von 16 Tagen, und
        # Paris hat nur zwei kurze Besuche, jeder eine Reise (Dauertest-Lauf 51279711610, Seed 4635).
        def beob(zusammen: bool) -> dict:
            b = perfekt(w)
            b['proposals'] = [p for p in b['proposals'] if not (p['kind'] == 'trip' and set(p['members']) & eigen[rom])]
            juni = [eigen[rom] | eigen[paris[1]]] if zusammen else [eigen[rom], eigen[paris[1]]]
            b['proposals'] += [{'kind': 'trip', 'members': sorted(m)} for m in [eigen['s-e0'], eigen['s-e7'], *juni]]
            return b
        self.assertEqual(funde(w, beob(True)), set())
        self.assertIn(('ROUTINE', 's-e0'), {(p[0], p[1]) for p in unbestimmt(w, beob(True))})
        # Getrennt sind es drei kurze Besuche in einem Jahr: Dann steht das Ortsalbum für sie, eine Reise ist zu viel.
        self.assertEqual(funde(w, beob(False)), {'ROUTINE_AUCH_ALS_REISE'})

    def test_routine_besuch_waehrend_des_zweiten_wohnorts(self):
        library, truth, w = welt(2484)
        self.assertFalse(w.ein_wohnort)
        e1, e3 = (set(w.soll[i]['required_clean_members']) for i in ('s-e1', 's-e3'))
        # Ohne Antworten ist das Semester in der anderen Stadt für die App eine lange Reise, der Besuch e3 liegt darin
        # (Dauertest-Lauf 51080520904, Seed 2484). Verlorene Fotos bleiben ein Fund.
        b = perfekt(w)
        b['proposals'].append({'kind': 'trip', 'members': sorted(e1)})
        self.assertEqual(funde(w, b), set())
        self.assertIn(('ROUTINE', 's-e1', 'UNBESTIMMT'), {tuple(p[:3]) for p in unbestimmt(w, b)})
        b['proposals'] = [p for p in b['proposals'] if not set(p['members']) & e3]
        self.assertIn('ROUTINE_VERLOREN', funde(w, b))

    def test_pendeln_und_zwei_wohnorte_bleiben_offen(self):
        library, truth, w = welt(1)
        b = perfekt(w)
        reise_von(b, set(w.soll[w.reihe[0]]['required_clean_members']))['members'] += sorted(w.pendeln)[:3]
        self.assertIn(('PENDELN', 'UNBESTIMMT'), {(p[0], p[2]) for p in A.pruefen(w, b, 'auto')})
        library, truth, w = welt(6)
        self.assertFalse(w.ein_wohnort)
        b = perfekt(w)
        b['questions'] = []
        self.assertEqual(funde(w, b), set())


class Kontext(unittest.TestCase):
    def beob(self, fall: dict, library: dict, w) -> dict:
        b = perfekt(w, fall['modus'])
        tage = {a['id']: A.tag_vor_ort(G, a) for a in library['assets'] if A.tag_vor_ort(G, a)}
        b.update(schema='a148-world-observation/1', app_commit=KOPF, case=fall['case'],
                 fixture_sha256=fall['fixture_sha256'], evaluation_clock=A.UHR, bursts_sha256=fall['bursts_sha256'],
                 run={'paused_because': None, 'places_pending_online': 0}, all_ids=[a['id'] for a in library['assets']],
                 lookups=[], local_days=tage)
        return b

    def test_kontext_und_bericht(self):
        with tempfile.TemporaryDirectory() as tmp:
            faelle, welten_ = A.schreiben(G, BEISPIELE, [69], Path(tmp) / 'eingabe')
        library, truth, w = welt(69)
        beob = {f['case']: self.beob(f, library, w) for f in faelle}
        zeilen = A.auswerten(G, faelle, welten_, beob, KOPF)
        self.assertEqual([z['urteil'] for z in zeilen], ['PASS', 'PASS'])
        self.assertEqual([z['kontext'] for z in zeilen], [[], []])
        falsch = copy.deepcopy(beob)
        auto = falsch['a141-69-auto']
        auto['bursts_sha256'] = '0' * 64
        auto['run']['paused_because'] = 'thermal'
        erstes = next(iter(auto['local_days']))
        auto['local_days'][erstes] = '1999-01-01'
        falsch['a141-69-zuhause']['home']['mode'] = 'automatic'
        zeilen = A.auswerten(G, faelle, welten_, falsch, KOPF)
        self.assertEqual(zeilen[0]['kontext'], ['FALSCH_BURSTS_SHA256', 'PAUSIERT', 'TAGE'])
        self.assertEqual(zeilen[0]['urteil'], 'UNMEASURED')
        self.assertEqual(zeilen[1]['kontext'], ['ZUHAUSE_MODUS'])
        ohne = A.auswerten(G, faelle, welten_, {}, KOPF)
        self.assertEqual(A.zusammenfassen(ohne)['kontext'], {'KEINE_BEOBACHTUNG': 2})


if __name__ == '__main__':
    unittest.main()

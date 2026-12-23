"""Tests für .github/scripts/vergleiche.py (A177, jede Nacht): grüner und roter Fall je Grund.

Die Zahlen der Vorlage sind die des Laufs vom 22.12.2026 auf App-main 33a277a00 (vergleiche.sh, Startwerte 1-60), gekürzt.

Start: python3 -m unittest discover -s .github/scripts/tests
"""
import contextlib
import copy
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..'))
import vergleiche  # noqa: E402

WURZEL = os.path.join(HIER, '..', '..', '..')
BEKANNT = os.path.join(WURZEL, 'kampagnen', 'referenz-v2-swift', 'bekannt.json')
HEUTE = dt.date(2026, 12, 23)
RC = {'bau': {'rc': 0, 'sekunden': 3.1}, 'run': {'rc': 0, 'sekunden': 60.0}}
E116 = 'E116_PLACE_OF_TRIPS_'
# Ein bekannter Fund als Beispiel; die echte Liste ist seit A178 leer und darf es bleiben.
BEISPIEL = {'bekannt': [{'befund': 'A178 (E30-116)', 'arten': [E116 + 'IN_SELECTION', E116 + 'OPEN_LEFT', E116 + 'OPEN_RIGHT'],
                         'bis': '2027-01-31'}]}


def eintraege(**je):
    """{'PASS': 3, 'FINDING': (2, funde)} -> die Mediatheken eines Berichts."""
    zeilen = []
    for urteil, wert in je.items():
        zahl, funde = wert if isinstance(wert, tuple) else (wert, [])
        zeilen += [{'status': urteil, 'funde': copy.deepcopy(funde)} for _ in range(zahl)]
    return {str(nummer): zeile for nummer, zeile in enumerate(zeilen)}


def vorlage():
    return {
        'grenzfaelle/lauf.json': {'swift': RC, 'vergleich_rc': 0},
        'grenzfaelle/bericht.json': {'records': [{'status': 'PASS', 'findings': []}] * 24 + [{'status': 'UNMEASURED', 'findings': []}] * 7},
        'alben/bericht.json': {'lauf': RC, 'ergebnisse': [{'status': 'PASS', 'gruende': []}] * 6},
        'lebenszyklus/lauf.json': {'swift_ok': True, 'seeds': eintraege(PASS=35, NICHT_IM_VERTRAG=18, FINDING=(7, [E116 + 'IN_SELECTION']))},
        'spaetfotos/lauf.json': {'swift_ok': True, 'seeds': eintraege(PASS=10, NICHT_IM_VERTRAG=50)},
        'inhalte/lauf.json': {'swift_ok': True, 'wege': eintraege(PASS=163, UNMEASURED=155, FINDING=(42, {E116 + 'OPEN_LEFT': 1, E116 + 'OPEN_RIGHT': 1}))},
    }


class UrteilTests(unittest.TestCase):
    def urteil(self, dateien, heute=HEUTE, bekannt=None):
        with tempfile.TemporaryDirectory() as ordner:
            liste = bekannt or os.path.join(ordner, 'beispiel.json')
            for name, inhalt in {**dateien, 'beispiel.json': BEISPIEL}.items():
                pfad = os.path.join(ordner, name)
                os.makedirs(os.path.dirname(pfad), exist_ok=True)
                with open(pfad, 'w', encoding='utf-8') as datei:
                    json.dump(inhalt, datei)
            aus, fehler = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(aus), contextlib.redirect_stderr(fehler):
                ende = vergleiche.main(['urteil', ordner, '--bekannt', liste, '--tag', heute.isoformat()])
            return ende, aus.getvalue(), fehler.getvalue()

    def test_der_lauf_vom_22_12_ist_in_ordnung_und_nennt_das_bekannte(self):
        ende, aus, fehler = self.urteil(vorlage())
        self.assertEqual((ende, fehler), (0, ''))
        self.assertIn('Referenz: OK', aus)
        self.assertIn('| lebenszyklus | 35 | 7 | 0 | A178 (E30-116) 7 | in Ordnung |', aus)
        self.assertIn('| inhalte | 163 | 42 | 155 | A178 (E30-116) 42, A178 (E30-116) 42 | in Ordnung |', aus)

    def test_jeder_grund_ist_ein_befund(self):
        def ohne(name):
            return lambda d: d.pop(name)

        def setzen(name, **werte):
            return lambda d: d[name].update(werte)

        faelle = {
            'Bericht fehlt': (ohne('inhalte/lauf.json'), 'inhalte: kein Bericht (FileNotFoundError)'),
            'Bericht ohne Form': (setzen('spaetfotos/lauf.json', seeds=None), 'spaetfotos: kein Bericht (AttributeError)'),
            'Swift scheiterte': (setzen('lebenszyklus/lauf.json', swift_ok=False), 'lebenszyklus: der Swift-Lauf'),
            'Swift der Alben scheiterte': (setzen('alben/bericht.json', lauf={'bau': {'rc': 1}}), 'alben: der Swift-Lauf'),
            'Vergleicher brach ab': (setzen('grenzfaelle/lauf.json', vergleich_rc=1), 'grenzfaelle: der Swift-Lauf'),
            'nichts gemessen': (setzen('spaetfotos/lauf.json', seeds=eintraege(NICHT_IM_VERTRAG=60)), 'spaetfotos: keine Mediathek bestand'),
            # Vom 18. bis 22.12.2026 waren alle Wege der Inhalte ungemessen, und niemand sah hin.
            'alles ungemessen': (setzen('inhalte/lauf.json', wege=eintraege(UNMEASURED=360)), 'inhalte: 360 von 360 ungemessen, erlaubt sind 60%'),
            'mehr ungemessen': (setzen('inhalte/lauf.json', wege=eintraege(PASS=100, UNMEASURED=260)), 'inhalte: 260 von 360 ungemessen'),
            'neue Art': (setzen('spaetfotos/lauf.json', seeds=eintraege(PASS=11, FINDING=(1, ['F11_PHOTO_MISSING']))),
                         'spaetfotos: neue Art von Fund: F11_PHOTO_MISSING (1)'),
            'Album falsch': (setzen('alben/bericht.json', ergebnisse=[{'status': 'PASS'}, {'status': 'FAIL', 'gruende': ['WRONG_ALBUM']}]),
                             'alben: neue Art von Fund: WRONG_ALBUM (1)'),
            'Abweichung ohne Art': (setzen('alben/bericht.json', ergebnisse=[{'status': 'PASS'}, {'status': 'FAIL', 'gruende': []}]),
                                    'alben: Abweichungen ohne Art'),
            'Fehler des Vergleichers': (setzen('lebenszyklus/lauf.json', seeds=eintraege(PASS=30, FEHLER=2)), 'lebenszyklus: 2 mit „FEHLER“'),
        }
        for name, (aendern, grund) in faelle.items():
            with self.subTest(name):
                dateien = vorlage()
                aendern(dateien)
                ende, aus, fehler = self.urteil(dateien)
                self.assertEqual(ende, 1)
                self.assertIn('Referenz: BEFUND', aus)
                self.assertIn('- ' + grund, aus)
                self.assertIn('::error title=Vergleich mit der Referenz (A177)::' + grund, fehler)

    def test_ein_bekannter_fund_ist_nach_seinem_datum_wieder_ein_befund(self):
        letzter = dt.date(2027, 1, 31)
        self.assertEqual(self.urteil(vorlage(), letzter)[0], 0)
        ende, aus, _ = self.urteil(vorlage(), letzter + dt.timedelta(days=1))
        self.assertEqual(ende, 1)
        self.assertIn(f'war als A178 (E30-116) nur bis {letzter} bekannt', aus)

    def test_die_echte_liste_ist_lesbar_und_ein_orts_album_nur_aus_reisen_ist_wieder_ein_befund(self):
        for eintrag in vergleiche.bekannte(BEKANNT).values():
            self.assertTrue(eintrag['befund'] and dt.date.fromisoformat(eintrag['bis']))
        ende, aus, _ = self.urteil(vorlage(), bekannt=BEKANNT)
        self.assertEqual(ende, 1)
        self.assertIn(f'lebenszyklus: neue Art von Fund: {E116}IN_SELECTION (7)', aus)


class UmfangTests(unittest.TestCase):
    def test_jede_nacht_neue_startwerte_sonntags_die_festen(self):
        self.assertEqual(vergleiche.umfang(dt.date(2026, 12, 23)), '1001-1120')
        self.assertEqual(vergleiche.umfang(dt.date(2026, 12, 24)), '1121-1240')
        self.assertEqual(vergleiche.umfang(dt.date(2026, 12, 27)), '1-411')
        self.assertEqual(vergleiche.umfang(dt.date(2026, 12, 28)), '1601-1720')


class PruefsummenTests(unittest.TestCase):
    def test_die_vergleiche_kennen_den_stand_der_vergleicher(self):
        # Sonst bricht jede Nacht mit VERGLEICH_BLOB ab: Am 23.12.2026 fehlte das nach der neuen Regel E30-116.
        ordner = os.path.join(WURZEL, 'kampagnen')
        gefunden = 0
        for programm in ('lebenszyklus.py', 'inhalte.py', 'spaetfotos.py'):
            with open(os.path.join(ordner, 'referenz-v2-swift', programm), encoding='utf-8') as datei:
                text = datei.read()
            paare = re.findall(r"'(\w+_compare\.py)': '([0-9a-f]{40})'", text)
            paare += [('lifecycle_compare.py', summe) for summe in re.findall(r"^VERGLEICH_BLOB = '([0-9a-f]{40})'", text, re.M)]
            for name, summe in paare:
                with self.subTest(f'{programm}: {name}'), open(os.path.join(ordner, 'referenz-v2', name), 'rb') as datei:
                    inhalt = datei.read()
                    self.assertEqual(summe, hashlib.sha1(b'blob %d\0' % len(inhalt) + inhalt).hexdigest())
                gefunden += 1
        self.assertEqual(gefunden, 5)


class AblaufTests(unittest.TestCase):
    def test_der_ablauf_urteilt_aus_den_berichten_und_startet_keinen_mac(self):
        with open(os.path.join(WURZEL, '.github', 'workflows', 'referenz-vergleiche.yml'), encoding='utf-8') as datei:
            text = datei.read()
        with open(os.path.join(WURZEL, 'kampagnen', 'referenz-v2-swift', 'vergleiche.sh'), encoding='utf-8') as datei:
            programme = datei.read()
        self.assertNotIn('macos', text)
        self.assertNotIn('xcode', text)
        self.assertIn('vergleiche.sh app research ergebnis "$startwerte" || true', text)
        urteil = text.split('- name: Urteil\n', 1)[1].split('- name:', 1)[0]
        self.assertIn('set -o pipefail', urteil)
        self.assertNotIn('continue-on-error', text)
        for name in ('grenzfaelle', 'alben', *vergleiche.GROSS):
            self.assertIn(name, programme)
            self.assertIn(name, vergleiche.HOECHSTENS_UNGEMESSEN)


if __name__ == '__main__':
    unittest.main()

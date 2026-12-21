"""Tests für probe_b7.py ohne Swift: Mutanten-Datei nur als Daten, Einordnung gegen die Kontrolle, Zusammenfassung."""
import json
import tempfile
import unittest
from pathlib import Path

import probe_b7 as p

HIER = Path(__file__).resolve().parent

LOG = """◇ Test run started.
✘ Test undoRemovesOnlyOwnAlbums() recorded an issue at UndoTests.swift:12:5: Expectation failed
✘ Test undoRemovesOnlyOwnAlbums() failed after 0.2 seconds with 1 issue.
✘ Test theNumberSortedIsTheSameInEveryView(seed:) recorded an issue with 1 argument seed → 3 at LibraryPropertyTests+Shrinking.swift:18:21: Issue recorded
Test Case 'PurchaseRulesTests.testRefund' failed (0.01 seconds).
✘ Test run with 2 tests in 2 suites failed after 3.1 seconds with 2 issues.
"""


class Probe(unittest.TestCase):
    def test_mutanten_sind_nur_daten(self):
        alle = p.mutanten_laden(HIER / 'mutanten.py')
        self.assertGreaterEqual(len([m for m in alle if not m['reserve']]), 20)
        self.assertEqual(len({m['id'] for m in alle}), len(alle))
        for m in alle:
            self.assertTrue(m['file'].startswith('Sources/') and m['old'] != m['new'], m['id'])
        with tempfile.TemporaryDirectory() as t:
            boese = Path(t) / 'm.py'
            boese.write_text("import os\nMUTANTS = []\n")
            with self.assertRaises(ImportError):
                p.mutanten_laden(boese)

    def test_fehler_und_einordnung(self):
        f = p.fehler(LOG)
        self.assertEqual(f['tests'], ['theNumberSortedIsTheSameInEveryView(seed:)', 'undoRemovesOnlyOwnAlbums()'])
        self.assertEqual(f['dateien'], ['LibraryPropertyTests+Shrinking.swift', 'UndoTests.swift'])
        self.assertEqual(f['xctest'], ['PurchaseRulesTests.testRefund'])
        e = p.einordnen(1, f, dict(rc=0, tests=[], xctest=[], dateien=[]))
        self.assertEqual((e['alle'], e['zufallstests']), ('GEFANGEN', 'GEFANGEN'))
        # Was in der Kontrolle schon rot war, fängt nichts.
        e = p.einordnen(1, f, dict(rc=1, tests=f['tests'], xctest=f['xctest'], dateien=f['dateien']))
        self.assertEqual((e['alle'], e['zufallstests']), ('NICHT_MESSBAR', 'NICHT_MESSBAR'))
        e = p.einordnen(0, p.fehler(''), dict(rc=0, tests=[], xctest=[], dateien=[]))
        self.assertEqual(e['alle'], 'ÜBERLEBT')
        self.assertTrue(p.zufallstest('LibraryRuleTests+Counts.swift') and not p.zufallstest('UndoTests.swift'))

    def test_abbruch_und_fehlende_kontrolle_geben_keinen_treffer(self):
        gruen = dict(rc=0, tests=[], xctest=[], dateien=[])
        for rc, log, kontrolle in (
            (137, '', gruen), (-9, LOG, gruen), (1, '', gruen),
            ('ZEITLIMIT', LOG, gruen), (1, LOG, {}), (0, LOG, gruen),
        ):
            with self.subTest(rc=rc, kontrolle=kontrolle):
                e = p.einordnen(rc, p.fehler(log), kontrolle)
                self.assertEqual((e['alle'], e['zufallstests']), ('NICHT_MESSBAR', 'NICHT_MESSBAR'))

    def test_zusammenfassung(self):
        with tempfile.TemporaryDirectory() as t:
            m = dict(id='B7-01', area='anlegen', file='Sources/X.swift', what='w', reserve=False, status='GEMESSEN',
                     alle='GEFANGEN', zufallstests='ÜBERLEBT', neu_tests=['a()'], bauen=dict(rc=0, s=1), testen=dict(rc=1, s=2))
            r = dict(m, id='B7-R01', reserve=True, alle='ÜBERLEBT', neu_tests=[], testen=dict(rc=0, s=2))
            (Path(t) / 'ergebnis-0.json').write_text(json.dumps(dict(pin='a' * 40, teil=0, teile=1, kontrolle=dict(rc=0, tests=[]),
                                                                     mutanten=[m, r])))
            text = p.zusammenfassen(Path(t))
        self.assertIn('Gefangen von allen Linux-Tests: 1 von 1 messbaren regulären Mutanten', text)
        self.assertIn('| B7-R01 | anlegen | ja |', text)

    def test_zusammenfassung_bereinigt_alte_abbrueche(self):
        def eintrag(nr, status, rc, neu):
            return dict(id=f'B7-{nr:02}', area='anlegen', reserve=False, status=status,
                        alle='GEFANGEN', zufallstests='GEFANGEN', testen=dict(rc=rc), neu_tests=neu)
        with tempfile.TemporaryDirectory() as t:
            data = dict(pin='a' * 40, teil=0, teile=1, kontrolle=dict(rc=0), mutanten=[
                eintrag(1, 'GEMESSEN', 1, ['named()']),
                eintrag(2, 'ZEITLIMIT', 'ZEITLIMIT', []),
                eintrag(3, 'GEMESSEN', 137, []),
            ])
            (Path(t) / 'ergebnis-0.json').write_text(json.dumps(data))
            text = p.zusammenfassen(Path(t))
        self.assertIn('1 von 1 messbaren regulären Mutanten', text)
        self.assertIn('regulär ohne Messurteil: 2 von 3', text)
        self.assertIn('Zeitlimit: 1', text)

    def test_zusammenfassung_unvollstaendige_teile_oder_kontrollen(self):
        mutant = dict(id='B7-01', area='anlegen', reserve=False, status='GEMESSEN',
                      alle='GEFANGEN', zufallstests='ÜBERLEBT', testen=dict(rc=1), neu_tests=['a()'])
        teil = dict(pin='a' * 40, teil=0, teile=1, kontrolle=dict(rc=0), mutanten=[mutant])
        for daten in (
            [dict(teil, teile=2)],
            [dict(teil, kontrolle={})],
            [dict(teil, kontrolle=dict(rc=1, tests=['broken()']))],
            [dict(teil, erwartete_mutanten=['B7-01', 'B7-02'])],
            [dict(teil, teile=2), dict(teil, teil=1, teile=2)],
        ):
            with self.subTest(daten=daten), tempfile.TemporaryDirectory() as t:
                for i, eintrag in enumerate(daten):
                    (Path(t) / f'ergebnis-{i}.json').write_text(json.dumps(eintrag))
                self.assertIn('Keine Gesamtquote', p.zusammenfassen(Path(t)))


if __name__ == '__main__':
    unittest.main()

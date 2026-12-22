"""Neuvergleich ohne Swift: nur fertige Läufe, nur die gebundenen Beobachtungen, nichts wird überschrieben."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import inhalte as ih
import lebenszyklus as lz
import neu_vergleichen as nv

NEU = 'd' * 40


def lauf(ordner: Path, swift_ok=True) -> Path:
    alt = ordner / 'alt'
    for unter in (*nv.FERTIG, 'context', 'report'):
        (alt / 'export' / unter).mkdir(parents=True)
    kontext = {}
    for seite in ('left', 'right'):
        (alt / 'export' / seite / '1-repeat.json').write_bytes(seite.encode())
        kontext[seite + '_sha256'] = lz.sha256(seite.encode())
    (alt / 'export' / 'context' / '1-repeat.json').write_text(json.dumps(kontext))
    wege = {'1-repeat': {'mediathek': 'm', 'grund': [], 'pins': {}, 'status': 'PASS', 'funde': {}},
            '2-repeat': {'status': 'FEHLER', 'grund': ['fehlt']}}
    app = {'kopf': 'b' * 40}
    (alt / 'lauf.json').write_text(json.dumps({'swift_ok': swift_ok, 'app': app, 'app_nachher': app, 'welt_belegt': True,
                                               'pause_stunde': 10, 'comparison_commit': 'c' * 40, 'wege': wege}))
    return alt


class Neu(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ordner = Path(tmp.name)
        self.out = self.ordner / 'neu'

    def rechnen(self, alt):
        with mock.patch.object(ih, 'vergleichen', side_effect=lambda e, n, kern, *rest: dict(kern, status='FINDING')) as lauf_neu:
            return nv.neu_vergleichen(alt, self.out, self.ordner, NEU), lauf_neu

    def test_neues_urteil_ersetzt_das_alte(self):
        neu, _ = self.rechnen(lauf(self.ordner))
        self.assertEqual(neu['zaehlung'], {'FINDING': 1, 'FEHLER': 1})
        self.assertNotIn('funde', neu['wege']['1-repeat'])
        self.assertEqual((neu['comparison_commit'], neu['neu_verglichen']), (NEU, 'c' * 40))

    def test_veraenderte_beobachtung_wird_nicht_verglichen(self):
        alt = lauf(self.ordner)
        (alt / 'export' / 'left' / '1-repeat.json').write_bytes(b'anders')
        neu, vergleich = self.rechnen(alt)
        self.assertEqual(neu['zaehlung'], {'FEHLER': 2})
        vergleich.assert_not_called()

    def test_halber_lauf_und_vorhandenes_ziel_brechen_ab(self):
        alt = lauf(self.ordner, swift_ok=False)
        with self.assertRaises(lz.Abbruch):
            self.rechnen(alt)
        self.assertFalse(self.out.exists())
        (self.out / 'export').mkdir(parents=True)
        (alt / 'lauf.json').write_text((alt / 'lauf.json').read_text().replace('"swift_ok": false', '"swift_ok": true'))
        with self.assertRaises(FileExistsError):
            self.rechnen(alt)


if __name__ == '__main__':
    unittest.main()

"""Tests für namen.py ohne Swift: die Übersetzung der App-Empfehlung und je Welt ein richtiges und ein falsches Angebot."""
import unittest
from pathlib import Path

import alben
import namen as n
import welten as w

HIER = Path(__file__).resolve().parent
COMMIT = 'a' * 40
NAME = 's-away, Dezember 2022 – Januar 2023'
MIT_TAGEN = 's-away, 25. Dezember 2022 – 2. Januar 2023'


def beob(entscheidung, erstellt=(), gefuellt=(), **mehr):
    return dict({'schema': 'a177-name-offer/1', 'app_commit': COMMIT, 'proposal_title': NAME, 'decision': entscheidung,
                 'match_status': 'x', 'created': list(erstellt), 'filled': list(gefuellt), 'safe_unseen': False}, **mehr)


NEU = beob('createNew(title: nil, folderPath: nil)', [MIT_TAGEN])
NEU_GLEICH = beob('createNew(title: nil, folderPath: nil)', [NAME])
FUELLEN = beob('extendExisting(s-existing)', gefuellt=['s-existing'])
BEHALTEN = beob('keepExisting(s-existing)')


class Angebot(unittest.TestCase):
    def test_neues_album_mit_tagen_und_mit_dem_vergebenen_namen(self):
        self.assertEqual(n.angebot(NEU, 'Travel')['title'], 'Travel, 25. Dezember 2022 – 2. Januar 2023')
        self.assertEqual(n.angebot(NEU_GLEICH, 'Travel')['title'], 'Travel')

    def test_vorhandenes_album(self):
        self.assertEqual((n.angebot(FUELLEN, 'Travel')['kind'], n.angebot(FUELLEN, 'Travel')['album']), ('extend', 's-existing'))
        self.assertEqual(n.angebot(BEHALTEN, 'Travel')['album'], 's-existing')

    def test_was_nicht_zusammenpasst_ist_kein_angebot(self):
        self.assertIsNone(n.angebot(beob('undecided'), 'Travel'))
        self.assertIsNone(n.angebot(beob('createNew(title: nil, folderPath: nil)', ['A', 'B']), 'Travel'))
        self.assertIsNone(n.angebot(beob('extendExisting(s-existing)', gefuellt=['s-other']), 'Travel'))
        self.assertIsNone(n.angebot(beob('extendExisting(s-existing)', erstellt=[NAME]), 'Travel'))


class Welten(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        chatgpt = HIER.parent / 'referenz-v2'
        cls.m = alben.module(chatgpt, chatgpt / 'v1')
        cls.liste = [x for x in alben.welten(cls.m, COMMIT) if x[2]['mode'] in n.MODI]

    def urteile(self, je_modus):
        b = {name: dict(je_modus[plan['mode']], fixture_sha256=w.sha256(roh)) for name, roh, plan in self.liste}
        return {e['case'][3:]: e['status'] for e in n.bewerten(self.m, self.liste, b, COMMIT)}

    def test_richtige_angebote(self):
        gut = {'complete': BEHALTEN, 'partial': FUELLEN, 'collision': NEU, 'nested': NEU, 'empty': NEU}
        self.assertEqual(set(self.urteile(gut).values()), {'PASS'})

    def test_gleicher_name_gewinnt_immer_ist_die_alte_regel(self):
        self.assertEqual(self.urteile({k: FUELLEN for k in n.MODI}),
                         {'complete': 'PASS', 'partial': 'PASS', 'collision': 'FINDING', 'nested': 'FINDING', 'empty': 'FINDING'})

    def test_immer_neu_und_ohne_tage_faellt_auf(self):
        self.assertEqual(self.urteile({k: NEU for k in n.MODI})['partial'], 'FINDING')
        self.assertEqual(self.urteile({k: NEU_GLEICH for k in n.MODI})['collision'], 'FINDING')

    def test_fremde_oder_fehlende_beobachtung_ist_ungemessen(self):
        self.assertEqual({e['status'] for e in n.bewerten(self.m, self.liste, {}, COMMIT)}, {'UNMEASURED'})
        self.assertEqual({e['status'] for e in n.bewerten(self.m, self.liste, {name: dict(FUELLEN, fixture_sha256='0')
                                                                               for name, _, _ in self.liste}, COMMIT)}, {'UNMEASURED'})


if __name__ == '__main__':
    unittest.main()

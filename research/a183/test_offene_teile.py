import json, subprocess, sys, tempfile, unittest
from pathlib import Path

from offene_teile import offen

AUFTRAG = {"teile": 4, "dazu": ["mac26"], "ende": "2026-12-24T08:00"}


def job(name, schluss):
    return {"name": name, "conclusion": schluss}


class OffeneTeile(unittest.TestCase):
    def test_am_anfang_alle(self):
        self.assertEqual(offen(AUFTRAG, [], []), ["0", "1", "2", "3", "mac26"])

    def test_fertige_und_echte_fehler_nicht_noch_einmal(self):
        artefakte = [{"name": "a183-apple-0", "expired": False}, {"name": "a183-apple-3", "expired": True}]
        jobs = [job("runde1 (0) / apple", "success"), job("runde1 (1) / apple", "cancelled"), job("runde1 (2) / apple", "failure"),
                job("runde1 (3) / frei", "failure"), job("runde1 (mac26) / apple", "failure")]
        self.assertEqual(offen(AUFTRAG, artefakte, jobs), ["1", "3"])

    def test_nur_einzelne(self):
        self.assertEqual(offen(AUFTRAG | {"nur": [2, "mac26"]}, [], []), ["2", "mac26"])

    def test_aufruf_mit_mehreren_seiten(self):
        with tempfile.TemporaryDirectory() as o:
            o = Path(o)
            (o / "a.json").write_text(json.dumps(AUFTRAG))
            (o / "b.json").write_text('{"artifacts": [{"name": "a183-apple-1", "expired": false}]}\n{"artifacts": []}\n')
            (o / "c.json").write_text('{"jobs": []}{"jobs": []}{"jobs": []}')
            aus = subprocess.run([sys.executable, Path(__file__).with_name("offene_teile.py"), o / "a.json", o / "b.json", o / "c.json"], capture_output=True, text=True, check=True).stdout
        self.assertEqual(aus, 'teile=["0", "2", "3", "mac26"]\nvon=4\nende=2026-12-24T08:00\n')


if __name__ == "__main__":
    unittest.main()

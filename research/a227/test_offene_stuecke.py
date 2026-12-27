"""python3 -m unittest test_offene_stuecke"""
import unittest
from offene_stuecke import offen

AUFTRAG = {"stuecke": [0, 1, 2, 10]}


def job(nr, ende):
    return {"name": f"runde1 / stueck ({nr}) / apple", "conclusion": ende}


class Offen(unittest.TestCase):
    def test_fertig_und_gescheitert_fallen_weg(self):
        artefakte = [{"name": "a227-0", "expired": False}, {"name": "a227-schluessel", "expired": False}]
        self.assertEqual(offen(AUFTRAG, artefakte, [job(0, "success"), job(1, "failure"), job(2, "cancelled")]), ["2", "10"])

    def test_wartender_linux_job_ist_kein_fehler(self):
        self.assertEqual(offen(AUFTRAG, [], [{"name": "runde1 / stueck (1) / frei", "conclusion": "failure"}]), ["0", "1", "2", "10"])


if __name__ == "__main__":
    unittest.main()

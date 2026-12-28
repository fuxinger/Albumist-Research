"""python3 -m unittest test_laden (ohne Netz)"""
import io, unittest, zipfile
import laden


def archiv(art):
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", art) as z:
        z.writestr("ordner/", b"")
        for i in range(5):
            z.writestr(f"ordner/geheim{i}.jpg", bytes([i]) * (100 + i))
    with zipfile.ZipFile(puffer) as z:
        return puffer.getvalue(), z.infolist()


class Laden(unittest.TestCase):
    def test_alle_mit_ordner_und_gepackt(self):
        for art in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            daten, _ = archiv(art)
            self.assertEqual(list(laden.dateien(daten, 5)), [bytes([i]) * (100 + i) for i in range(5)])

    def test_mittendrin(self):
        daten, liste = archiv(zipfile.ZIP_DEFLATED)
        self.assertEqual(list(laden.dateien(daten[liste[3].header_offset:], 2)), [bytes([2]) * 102, bytes([3]) * 103])

    def test_kaputtes_bild_faellt_auf(self):
        daten, liste = archiv(zipfile.ZIP_STORED)
        kaputt = bytearray(daten)
        kaputt[liste[2].header_offset - 1] ^= 1
        with self.assertRaises(SystemExit):
            list(laden.dateien(bytes(kaputt), 5))

    def test_falscher_anfang(self):
        with self.assertRaises(SystemExit):
            list(laden.dateien(b"x" * 100, 1))

    def test_vorbehalt_nur_im_kopf(self):
        kopf, daten = b"\xff\xd8\xff\xe1", b"\xff\xda" + b"x" * 50
        for wort in (b'tdm:reservation="1"', b"<tdm:reservation>1<", b"plus:DataMining>DMI-PROHIBITED", b"keywords: noai,"):
            self.assertTrue(laden.vorbehalten(kopf + wort + daten), wort)
            self.assertFalse(laden.vorbehalten(kopf + daten + wort), wort)
        for wort in (b'tdm:reservation="0"', b"DMI-ALLOWED", b"Hanoain", b""):
            self.assertFalse(laden.vorbehalten(kopf + wort + daten), wort)


if __name__ == "__main__":
    unittest.main()

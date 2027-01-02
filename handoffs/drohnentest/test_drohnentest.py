"""Lokale Gegenproben mit künstlichen Bildern. Start mit python3 -m unittest -v."""
import contextlib
from decimal import Decimal
import io
import os
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, PngImagePlugin

import drohnentest as d


ZIEL = (128, 96)


def muster(breite, hoehe, seed):
    """Farbige Textur mit reproduzierbarem, individuellem Feindetail."""
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 256, (hoehe, breite, 3), dtype=np.uint8))


def antworten(key, person="Anna"):
    return [dict(pruefer=person, id=b['id'], ort=b['ort'], sicherheit=84,
                 grund='Schatten am Hang', echt=b['echt']) for b in key['bilder']]


class Mischen(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.wurzel = Path(tmp.name)
        self.z = self.wurzel / "zeichnungen"
        self.f = self.wurzel / "fotos"
        self.z.mkdir()
        self.f.mkdir()
        self.out = self.wurzel / "serie"
        self.plan = []

    def paar(self, foto=None, zeichnung=None, ok=True):
        i = len(self.plan)
        zeile = dict(ort="Felsenstadt", blick=f"Westhang-{i}",
                     foto=f"foto-{i}.png", zeichnung=f"zeichnung-{i}.png", geprueft=ok)
        self.plan.append(zeile)
        if foto is None:
            foto = muster(*ZIEL, i)
        if zeichnung is None:
            zeichnung = muster(*ZIEL, 100+i)
        meta = PngImagePlugin.PngInfo()
        meta.add_text('Quelle', 'Echtes Foto aus Felsenstadt')
        exif = Image.Exif()
        exif[271] = "SEHR_ECHT"
        foto.save(self.f / zeile['foto'], pnginfo=meta, exif=exif)
        zeichnung.save(self.z / zeile['zeichnung'])

    def mischen(self, ordner=None, seed=1907):
        protokoll = io.StringIO()
        with contextlib.redirect_stderr(protokoll), contextlib.redirect_stdout(protokoll):
            key = d.mix(self.z, self.f, self.plan, ordner or self.out, seed, ZIEL)
        self.meldung = protokoll.getvalue()
        json.dumps(key, allow_nan=False)
        return key

    def pruefen(self):
        return d.verify(self.z, self.f, self.plan, self.out, 1907, ZIEL)

    def test_zeitstempel_als_seitenkanal(self):
        self.paar()
        k = self.mischen()
        os.utime(self.out/'blind'/k['bilder'][0]['id'], (42, 42))
        with self.assertRaises(ValueError):
            self.pruefen()

    def test_kontrollen_im_blindsatz_ohne_einfluss_auf_klassierer(self):
        self.paar()
        self.paar()
        self.paar()
        self.plan[-1].update(kontrolle=True, ort="Hafenstadt")
        key = self.mischen()
        self.assertEqual(len([b for b in key['bilder'] if b['kontrolle']]), 2)
        self.assertEqual(key['selbsttest']['Gruppierung'], 'Blick')
        self.assertEqual(d.score(key, antworten(key))['gesamt']['bilder'], 4)
        self.pruefen()

    def test_verdecktes_paarweises_leck(self):
        # Stadt und Wald haben andere Grundpegel. Innerhalb jedes Orts ist
        # das Foto nur eine Stufe lauter. Der globale Trenner bleibt schwach.
        daten = [dict(ort=str(i), z=(64, 64, (64, 64), 100),
                      f=(64, 64, (64, 64), 100),
                      mz={"Rauschen": 100*i}, mf={"Rauschen": 100*i+1}) for i in range(20)]
        warn, werte = d._selbsttest(daten)
        self.assertLess(werte["Rauschen"], .8)
        self.assertAlmostEqual(werte["Paarvergleich"]["Rauschen"]["p_zweiseitig"], 2/2**20)
        self.assertTrue(any("Rauschen" in w for w in warn))
        for zeile in daten[::2]:
            zeile["mz"], zeile["mf"] = zeile["mf"], zeile["mz"]
        self.assertFalse(d._selbsttest(daten)[0])

    def test_blind_gemischte_formate_und_groessen(self):
        self.paar(muster(78, 162, 2), muster(1440, 512, 3))
        self.paar(muster(1524, 1612, 4), muster(129, 99, 5))
        key = self.mischen()
        pfad = self.out / 'blind'
        self.assertEqual(len(key['bilder']), 4)
        self.assertEqual({b['id'] for b in key['bilder']}, {p.name for p in pfad.iterdir()})
        self.assertEqual(key['bilder'], json.loads((self.out/'key.json').read_text())['bilder'])
        for p in pfad.iterdir():
            self.assertRegex(p.name, r'^[0-9]{6}\.png$')
            with Image.open(p) as im:
                self.assertEqual((im.size, im.mode, im.format), (ZIEL, 'RGB', 'PNG'))
                self.assertFalse(im.info)
                self.assertFalse(im.getexif())
        self.pruefen()

    def test_grau_und_ohne_farbton(self):
        self.paar(Image.new('L', ZIEL, 111))
        key = self.mischen()
        self.assertTrue(key['hinweise'])
        foto = next(b for b in key['bilder'] if b['echt'])
        with Image.open(self.out/'blind'/foto['id']) as im:
            self.assertTrue(np.all(np.asarray(im) == 111))

    def test_mitte_statt_strecken_oder_weichzeichnen(self):
        quer = muster(256, 96, 7)
        hoch = muster(128, 192, 8)
        self.paar(quer, hoch)
        for b in self.mischen()['bilder']:
            # Ganzzahlige mittige Ausschnitte. Kein Resampling nötig.
            soll = quer.crop((64, 0, 192, 96)) if b['echt'] else hoch.crop((0, 48, 128, 144))
            with Image.open(self.out/'blind'/b['id']) as im:
                np.testing.assert_array_equal(np.asarray(im), np.asarray(soll))

    def test_exif_ausrichtung_vor_dem_entfernen(self):
        self.paar()
        musterbild = muster(96, 128, 172)
        exif = Image.Exif()
        exif[274] = 6  # 90 Grad im Uhrzeigersinn
        musterbild.save(self.f/self.plan[0]['foto'], exif=exif)
        foto = next(b for b in self.mischen()['bilder'] if b['echt'])
        with Image.open(self.out/'blind'/foto['id']) as im:
            self.assertFalse(im.getexif())
            np.testing.assert_array_equal(np.asarray(im), np.rot90(np.asarray(musterbild), -1))

    def test_transparenz_ausgeschlossen(self):
        im = muster(*ZIEL, 1).convert('RGBA')
        im.putalpha(127)
        self.paar(im)
        with self.assertRaises(ValueError):
            self.mischen()

    def test_verzeichniswechsel_abgewiesen(self):
        self.paar()
        muster(*ZIEL, 600).save(self.wurzel/'fremd.png')
        self.plan[0]['foto'] = '../fremd.png'
        with self.assertRaises(ValueError):
            self.mischen()

    def test_hinweise_fuer_kachelmuster_leerflaechen_und_farben(self):
        # Exakt alle 16 Pixel wiederholte Textur gegen konstantes Grau.
        kachel = np.asarray(muster(16, 16, 137))
        bild = Image.fromarray(np.tile(kachel, (6, 8, 1)))
        _, m = d._werte(bild, 2048)
        _, g = d._werte(Image.new('RGB', ZIEL, (95, 95, 95)), 1024)
        self.assertAlmostEqual(m['Wiederholung'], 1.0, places=5)
        self.assertEqual(m['strukturarmer_Anteil'], 0)
        self.assertEqual(g['strukturarmer_Anteil'], 1)
        self.assertIsNone(g['Schatten_Farbton_grad'])
        self.assertGreater(m['Licht_Helligkeit'], m['Schatten_Helligkeit'])
        for band in ('oben', 'mitte', 'unten'):
            self.assertGreater(m[band+'_Feinheit'], g[band+'_Feinheit'])
        delta = d._delta({'Licht_Farbton_grad': 1}, {'Licht_Farbton_grad': 359})
        self.assertEqual(delta['Licht_Farbton_grad'], 2)

    def test_rahmen_auch_bei_falscher_freigabe(self):
        self.paar(ImageOps.expand(muster(*ZIEL, 1), border=12, fill='black'))
        with self.assertRaises(ValueError):
            self.mischen()

    def test_eingebranntes_datum_braucht_sichtpruefung(self):
        im = muster(*ZIEL, 7)
        ImageDraw.Draw(im).text((2, 70), "2026-03-19", fill='yellow')
        self.paar(im, ok=False)
        for freigabe in (False, None, "ja"):
            with self.subTest(freigabe=freigabe), self.assertRaises(ValueError):
                if freigabe is None:
                    self.plan[0].pop('geprueft')
                else:
                    self.plan[0]['geprueft'] = freigabe
                self.mischen()

    def test_identische_kopie_anderer_name(self):
        self.paar()
        self.paar(muster(*ZIEL, 0))
        with self.assertRaises(ValueError):
            self.mischen()

    def test_losfolge(self):
        for _ in range(5):
            self.paar()
        a = self.mischen()
        b = self.mischen(self.wurzel/'zweite')
        c = self.mischen(self.wurzel/'dritte', seed=9742)
        self.assertEqual(a['bilder'], b['bilder'])
        self.assertNotEqual(a['bilder'], c['bilder'])
        for x in a['bilder']:
            pfad = Path('blind')/x['id']
            self.assertEqual((self.out/pfad).read_bytes(), (self.wurzel/'zweite'/pfad).read_bytes())

    def test_groesse_verraet_gruppe_vor_dem_pruefer(self):
        for i in range(10):
            self.paar(muster(168+i*8, 126+i*6, i), muster(144, 108, 40+i))
        key = self.mischen()
        self.assertRegex(' '.join(key['warnungen']).lower(), 'größe|breite|höhe|maß|format|pixel')
        self.assertTrue(self.meldung.strip())
        # Ein Wissender kann jedes Bild allein aus der Ursprungsgröße zuordnen.
        a = antworten(key)
        for zeile, b in zip(a, key['bilder']):
            i = int(b['blick'].split('-')[-1])
            quelle = self.f/self.plan[i]['foto'] if b['echt'] else self.z/self.plan[i]['zeichnung']
            with Image.open(quelle) as im:
                zeile['echt'] = im.size != (144, 108)
        ergebnis = d.score(key, a)['gesamt']
        self.assertEqual(ergebnis['trefferquote'], 1.0)
        self.assertFalse(ergebnis['bestanden'])

    def test_trennbare_farben_und_schaerfe(self):
        for i in range(12):
            self.paar(muster(*ZIEL, i), Image.new('RGB', ZIEL, (20+i, 90, 12)))
        self.assertRegex(' '.join(self.mischen()['warnungen']).lower(),
                         'farb|schärfe|schaerfe|rausch|datei|byte|block')

    def test_jpeg_verlauf_als_stoermerkmal(self):
        # Dieselbe Verteilung, aber nur Fotos bereits komprimiert.
        for j in range(24):
            self.paar()
            row = self.plan[-1]
            row["foto"] = f"{j}.jpg"
            muster(*ZIEL, j).save(self.f/row["foto"], quality=84, subsampling=2)
        vor = self.mischen(self.wurzel/"roh")
        self.assertGreaterEqual(vor["selbsttest"]["Farbzahl"], .8)
        self.assertTrue(vor["warnungen"])
        for row in self.plan:
            row["jpeg_abgleich"] = True
        nach = self.mischen()
        self.assertLess(nach["selbsttest"]["Farbzahl"], .8)
        self.assertFalse(nach["warnungen"])
        self.assertEqual(self.pruefen(), nach)


    def test_jpeg_vor_zuschnitt(self):
        z = muster(153, 113, 100)
        self.paar(zeichnung=z)
        row = self.plan[0]
        row["jpeg_abgleich"] = True
        with self.assertRaisesRegex(ValueError, "JPEG"):
            self.mischen()
        row["foto"] = "aufnahme.jpg"
        muster(153, 113, 2).save(self.f/row["foto"], quality=87, subsampling=1)
        key = self.mischen()
        bild = next(b for b in key["bilder"] if not b["echt"])
        self.assertEqual(bild["jpeg_abgleich"]["subsampling"], 1)
        with Image.open(self.f/row["foto"]) as foto:
            self.assertEqual(bild["jpeg_abgleich"]["qtables"], list(foto.quantization.values()))
        buf = io.BytesIO()
        z.save(buf, "JPEG", quality=87, subsampling=1)
        buf.seek(0)
        with Image.open(buf) as ref, Image.open(self.out/"blind"/bild["id"]) as out:
            np.testing.assert_array_equal(np.asarray(out), np.asarray(ref.crop((12,8,140,104))))
            self.assertFalse(out.info)
        self.pruefen()
        row["jpeg_abgleich"] = False
        with self.assertRaises(ValueError):
            self.pruefen()

    def test_kleine_orte_nur_hinweis(self):
        # In jedem Ort lokal perfekte Trennung, Richtung zwischen Orten vertauscht.
        daten = []
        for i in range(20):
            for j in range(2):
                daten.append(dict(ort=str(i), z=(64,64,(64,64),100), f=(64,64,(64,64),100),
                                  mz={"Farbzahl": i%2}, mf={"Farbzahl": 1-i%2}))
        warn, info = d._diagnose(daten)
        self.assertFalse(warn)
        self.assertTrue(all(v["nur_hinweise"] for v in info["je_ort"].values()))
        self.assertTrue(d._diagnose(daten[:2]*10)[0])

    def test_vertauschter_schluessel(self):
        self.paar()
        key = self.mischen()
        for b in key['bilder']:
            b['echt'] = not b['echt']
        (self.out/'key.json').write_text(json.dumps(key))
        with self.assertRaises(ValueError):
            self.pruefen()

    def test_manipulationen_am_blindsatz(self):
        self.paar()
        key = self.mischen()
        p = self.out/'blind'/next(b['id'] for b in key['bilder'] if not b['echt'])
        original = p.read_bytes()
        with Image.open(p) as bild:
            im = bild.copy()
        self.pruefen()
        for fehler in ('Schlüssel', 'Metadaten', 'Weichzeichner', 'Zusatzdatei', 'Zeitstempel'):
            with self.subTest(fehler=fehler):
                extra = p.with_name('zeichnung-' + p.name)
                if fehler == 'Schlüssel':
                    p.rename(extra)
                elif fehler == 'Metadaten':
                    meta = PngImagePlugin.PngInfo()
                    meta.add_text('Quelle', 'Zeichnung')
                    im.save(p, pnginfo=meta)
                elif fehler == 'Weichzeichner':
                    im.filter(ImageFilter.GaussianBlur(radius=1.5)).save(p)
                elif fehler == 'Zeitstempel':
                    os.utime(p, (946684810, 946684810))
                else:
                    extra.write_bytes(original)
                # Die Pixel- und Metadatenprüfung muss auch bei neutraler Dateizeit greifen.
                if fehler in ('Metadaten', 'Weichzeichner'):
                    os.utime(p, (946684800, 946684800))
                with self.assertRaises(ValueError):
                    self.pruefen()
                extra.unlink(missing_ok=True)
                p.write_bytes(original)
                os.utime(p, (946684800, 946684800))
        self.pruefen()


class Auswertung(unittest.TestCase):
    def setUp(self):
        self.key = {'bilder': [
            dict(id=f'{i:06d}.png', ort=ort, alias=[ort+' am Meer'], echt=echt, blick=str(i//2))
            for i, (ort, echt) in enumerate([('A', True), ('A', False), ('B', True), ('B', False)])
        ], 'warnungen': []}
        self.a = antworten(self.key)

    def test_quote_unabhaengig_nachgezaehlt(self):
        # 3 von 4 richtig. Eine vertauschte Definition ergäbe 1 von 4.
        self.a[0]['echt'] = False
        self.a[2]['ort'] = "unbekannt"
        self.a[3]['ort'] = "B am Meer"
        r = d.score(self.key, self.a[::-1])
        self.assertEqual(r['gesamt']['trefferquote'], .75)
        self.assertEqual(r['gesamt']['ort_erkannt'], .75)
        self.assertEqual(r['orte']['A']['trefferquote'], .5)
        self.assertEqual(r['orte']['B']['trefferquote'], 1)
        self.assertEqual(r['orte']['B']['ort_erkannt'], .5)
        self.assertFalse(r['gesamt']['bestanden'])
        json.dumps(r, allow_nan=False)

    def test_ein_bild_je_ort(self):
        self.key['bilder'] = self.key['bilder'][1:3]
        r = d.score(self.key, self.a[1:3])
        for ort in ('A', 'B'):
            self.assertFalse(r['orte'][ort]['bestanden'])
            self.assertEqual(r['orte'][ort]['trefferquote'], 1)

    def test_immer_echt(self):
        a = [dict(x, echt=True) for x in self.a]
        r = d.score(self.key, a)['gesamt']
        self.assertEqual(r['trefferquote'], .5)
        self.assertFalse(r['bestanden'])
        self.assertTrue(r['sperren'])

    def test_antworten_fehlend_doppelt_fremd(self):
        b = antworten(self.key, "Bert")
        for a in ([], self.a[:-1], self.a+[self.a[0]], self.a+b[1:],
                  self.a[1:]+[dict(self.a[0], id='unbekannt')]):
            with self.subTest(anzahl=len(a)), self.assertRaises(ValueError):
                d.score(self.key, a)

    def test_ungueltige_antwortwerte(self):
        for feld, werte in dict(grund=['', '  ', None], ort=['', None], pruefer=[' ', None],
                               echt=['', 'True', 1, None],
                               sicherheit=[-1, 101, False, None, float('nan')]).items():
            for wert in werte:
                with self.subTest(feld=feld, wert=wert), self.assertRaises(ValueError):
                    d.score(self.key, [dict(self.a[0], **{feld: wert})]+self.a[1:])

    def test_mehrere_pruefer_und_randwerte(self):
        b = [dict(x, echt=not x['echt'], sicherheit=0) for x in antworten(self.key, "Bert")]
        a = [dict(x, sicherheit=100) for x in self.a]
        r = d.score(self.key, a+b)
        self.assertEqual(r['gesamt']['trefferquote'], .5)
        self.assertFalse(r['gesamt']['bestanden'])
        self.assertEqual(len(r['gesamt']['je_pruefer']), 2)

    def test_strenge_freigabe_und_gegenbeispiele_gleicher_groesse(self):
        # 60 Perspektiven, 12 voneinander unabhängige Münzwürfe je Bild.
        rng = np.random.default_rng(47)
        key = {'bilder': [
            dict(id=f'{i:06d}.png', ort='Bergstadt', echt=i%2 == 0, blick=str(i//2))
            for i in range(120)], 'warnungen': []}
        a = [dict(x, echt=bool(rng.integers(2)), sicherheit=50)
             for i in range(12) for x in antworten(key, f"Person{i}")]
        self.assertFalse(d.score(key, a)['gesamt']['bestanden'])
        kontrollen = [dict(id=f'{i+120:06d}.png', ort='Kontrollort', echt=i%2==0,
                           blick=str(i//2), kontrolle=True) for i in range(48)]
        key['bilder'].extend(kontrollen)
        def mit_kontrolle(urteile):
            kontrollantworten = [x for name in sorted({z['pruefer'] for z in urteile})
                                 for x in antworten({'bilder': kontrollen}, name)]
            return urteile + kontrollantworten
        voll = mit_kontrolle(a)
        r = d.score(key, voll)['gesamt']
        self.assertTrue(r['bestanden'], r['sperren'])
        # 20 von 24 je Klasse ist die Untergrenze. Ein einzelner Rater reicht zur Sperre.
        for j in (0, 2, 4, 6):
            voll[len(a)+j]['echt'] = False
        self.assertTrue(d.score(key, voll)['gesamt']['bestanden'])
        voll[len(a)+8]['echt'] = False
        self.assertFalse(d.score(key, voll)['gesamt']['bestanden'])
        self.assertEqual(r['antworten'], 1440)
        self.assertEqual(r['gruende'], {'schatten am hang': 1440})
        self.assertLess(r['trefferbereich'][0], .5)
        self.assertGreater(r['trefferbereich'][1], .5)

        trennbar = [dict(x, echt=(i % 2 == 0)) for i, x in enumerate(a)]
        faelle = {
            'Ort fehlt': [dict(x, ort="unbekannt") for x in a],
            'Immer echt': [dict(x, echt=True) for x in a],
            'Perfekt erkannt': trennbar,
            'Umgekehrt erkannt': [dict(x, echt=not x['echt']) for x in trennbar],
            'Von vielen enttarnte Zeichnungen': [
                dict(x, echt=False) if int(x['id'][:6]) in range(1, 25, 2) else x for x in a],
            'Ein sicherer Prüfer': trennbar[:120]+a[120:],
            'Zu wenige Prüfer': a[:-120],
        }
        for fall, antwort in faelle.items():
            with self.subTest(fall=fall):
                self.assertFalse(d.score(key, mit_kontrolle(antwort))['gesamt']['bestanden'])
        key['warnungen'] = ['Dateigröße verrät Quelle']
        self.assertFalse(d.score(key, mit_kontrolle(a))['gesamt']['bestanden'])

    def test_abweichungen_pro_klasse_verschwinden_im_paarmittel(self):
        # 12 verschiedene Personen sagen bei jeweils der Hälfte der Blicke
        # zweimal echt, bei der anderen Hälfte zweimal gezeichnet. Die meisten
        # Personen sind sich je Blick einig. Ein gemeinsames Intervall täuscht.
        bilder = [dict(id=str(i), ort="Tal" if i < 120 else "Kontrollort",
                       blick=str(i // 2), echt=i % 2 == 0, kontrolle=i >= 120)
                  for i in range(168)]
        key = dict(bilder=bilder, warnungen=[])
        a = []
        for r in range(12):
            for b, x in zip(bilder, antworten(key, str(r))):
                if not b["kontrolle"]:
                    blick = int(b["blick"])
                    x["echt"] = (blick < 30) != ((blick % 30) % 12 == r)
                    x["sicherheit"] = 50
                a.append(x)
        t = d.score(key, a)["gesamt"]
        self.assertEqual(t["trefferquote"], .5)
        self.assertGreater(t["trefferbereich"][0], .4)
        self.assertLess(t["trefferbereich"][1], .6)
        self.assertFalse(t["bestanden"])
        self.assertEqual(sum("eigene Klasse" in v for v in t["sperren"]), 2)
        self.assertIn("eigene Klasse", t["sperren"][0])

    def test_geringe_aber_belastbare_trennung(self):
        # 54 % je Klasse. Die Stichprobe ist groß genug, um 50 % auszuschließen.
        n = 400
        bilder = {str(i): dict(ort="Tal", blick=str(i // 2), echt=i % 2 == 0)
                  for i in range(n)}
        rng = np.random.default_rng(4700)
        antworten = {}
        for r in range(60):
            korrekt = {2 * int(j) + k for k in (0, 1)
                       for j in rng.choice(n // 2, 108, replace=False)}
            antworten[str(r)] = {
                i: (b["echt"] == (int(i) in korrekt), True, 50, "Farbe")
                for i, b in bilder.items()}
        t = d._auswertung(list(bilder), bilder, antworten, [])
        self.assertAlmostEqual(t["trefferquote"], .54)
        self.assertGreater(t["trefferbereich"][0], .50)
        self.assertFalse(t["bestanden"])
        self.assertIn("schließt 50 % aus", " ".join(t["sperren"]))

    def test_risiko_keine_freigabe_durch_viele_stimmen_allein(self):
        t = d.risk_table()
        self.assertGreater(len({z['bilder'] for z in t}), 1)
        self.assertGreater(len({z['pruefer'] for z in t}), 1)
        for z in t:
            self.assertTrue(0 <= Decimal(z['p90']) <= Decimal(z['p75']) <= 1)
        # Genau 1 von 2 Treffern je Klasse mit einem Prüfer.
        klein = next(z for z in t if z['bilder'] == 4 and z['pruefer'] == 1)
        self.assertAlmostEqual(float(klein['p75']), (2*.75*.25)**2)
        self.assertAlmostEqual(float(klein['p90']), (2*.90*.10)**2)
        self.assertAlmostEqual(float(klein['nur_zeichnung75']), .375)
        self.assertAlmostEqual(float(klein['nur_zeichnung90']), .18)
        kleinbild = [z for z in t if z['bilder'] < 120]
        self.assertTrue(kleinbild)
        self.assertFalse(any(z['mindestens'] for z in kleinbild))
        json.dumps(t, allow_nan=False)


class Gegenprobe(unittest.TestCase):
    def runde(self, n=60, r=24, orte=1, kontrollen=24, modus="gleich"):
        rng = np.random.default_rng(4708)
        bilder = [dict(id=str(j), ort=str(j//2 % orte) if j<2*n else "Kontrolle",
                       blick=str(j//2), echt=j%2==0, kontrolle=j>=2*n)
                  for j in range(2*(n+kontrollen))]
        key = {"bilder": bilder, "warnungen": []}
        a = []
        for k in range(r):
            for j, x in enumerate(antworten(key, str(k))):
                if j < 2*n:
                    x.update(echt=bool(rng.integers(2)), sicherheit=50)
                    if modus=="foto" and j==0:
                        x["echt"] = True
                    if modus=="schwach" and j%2:
                        # Abwechselnd 75 % und 25 % korrekt, keine Einstimmigkeit.
                        x["echt"] = (k+j//2)%r < (r//4 if j%4==1 else 3*r//4)
                    if modus=="teil" and j%2:
                        x["echt"] = (k+j//2)%r < (3 if j<24 else 14)
                a.append(x)
        return d.score(key, a)

    def test_unterschiedliche_mischungen(self):
        for modus in ("schwach", "teil"):
            t = self.runde(modus=modus)["gesamt"]
            self.assertLessEqual(t["konsens"]["p"], .05)
            self.assertFalse(t["bestanden"])
        t = self.runde(modus="foto")["gesamt"]
        self.assertIn("0", t["je_pruefer"])
        self.assertNotIn("0", t["einzelbilder"])
        self.assertTrue(t["bestanden"], t["sperren"])

    def test_getrennte_urteile(self):
        t = self.runde(n=100, orte=50)
        self.assertTrue(t["gesamt"]["bestanden"], t["gesamt"]["sperren"])
        self.assertEqual(t["gesamt"]["gruppierung"], "Ort")
        self.assertTrue(all(not v["bestanden"] for v in t["orte"].values()))
        self.assertEqual(t["orte"]["0"]["status"], "zu wenig Bilder")
        self.assertFalse(self.runde(n=59, orte=59)["gesamt"]["bestanden"])

    def test_kontrollminimum(self):
        self.assertIn("24 verdeckte", " ".join(self.runde(kontrollen=23)["warnungen"]))
        self.assertFalse(self.runde(kontrollen=24)["warnungen"])


class Fotokatalog(unittest.TestCase):
    def test_marrakesch_flug(self):
        katalog = d._lese_json(Path(__file__).with_name("fotos.json"))
        ort = next(o for o in katalog["ziele"] if o["ort"] == "Marrakesch")
        paar = [f for f in ort["fotos"] if f["aufnahme"].startswith("1 August 2007")]
        self.assertEqual(len(paar), 2)
        for f in paar:
            self.assertIs(f["kamera"]["zum_einmessen"], False)
            self.assertIn("18 s", f["kamera"]["hinweis"])


    def test_lose_quellen_lizenzen_grenzen(self):
        katalog = d._lese_json(Path(__file__).with_name("fotos.json"))
        auswahl = [l for l in katalog["lose"] if l["auswahl"]]
        self.assertEqual([l["rang"] for l in auswahl], list(range(1, 51)))
        self.assertEqual(auswahl, [l for l in katalog["lose"] if l["fotos"]][:50])
        dateien = set()
        for liste, anzahl in [("ziele", 50), ("lose", 90)]:
            eintraege = katalog[liste]
            self.assertEqual([o["nr"] for o in eintraege], list(range(1, anzahl+1)))
            for o in eintraege:
                self.assertLessEqual(len(o["fotos"]), 4)
                if len(o["fotos"]) < 2:
                    self.assertTrue(o["grund"].strip())
                for f in o["fotos"]:
                    with self.subTest(liste=liste, nr=o["nr"], seite=f["seite"]):
                        self.assertNotIn(f["datei"], dateien)
                        dateien.add(f["datei"])
                        self.assertRegex(f["lizenz"], r"^(CC BY [1-4]\.\d|CC0 1\.0|Public Domain)$")
                        self.assertNotRegex(f["lizenzsatz"].lower(),
                                           r"share.?alike|non.?commercial|no.?derivatives")
                        for k in ("urheber", "lizenzsatz", "wetter", "veraenderlich"):
                            self.assertTrue(f[k].strip())
                        for k in ("datei", "seite"):
                            self.assertTrue(f[k].startswith("https://"))
                        for k in ("breite", "hoehe"):
                            self.assertGreater(f[k], 0)
                        for k in ("aufnahme", "exif_zeit"):
                            self.assertIn(k, f)
                        p = f["kamera"]
                        self.assertTrue(p["grund"] and p["sicherheit"])
                        self.assertTrue(50 <= p["hoehe_m"] <= 1500)
                        self.assertTrue(0 <= p["blick_grad"] < 360)
                        self.assertTrue(0 <= p["neigung_ab_grad"] <= 90)
                        self.assertTrue(0 < p["bildwinkel_h_grad"] <= 360)
                        if liste == "lose":
                            rand = o["rahmen"]
                            self.assertEqual(rand["nr"], o["nr"])
                            self.assertTrue(rand["sued"] <= p["breite"] <= rand["nord"])
                            self.assertTrue(rand["west"] <= p["laenge"] <= rand["ost"])


if __name__ == '__main__':
    unittest.main()

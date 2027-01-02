"""Teil 57. Ohne Argumente nur lokale, synthetische Tests.

--auswerten stand/lauf.json führt zuerst den vollständigen Messvergleich
aus, baut dann ausschließlich aus den Pilotorten und prüft fremde Orte.
Keine Kameras, Bilder oder Handwerte im Merkmalsvektor eines Prüfhauses.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

import baukasten as bk57
import messen as ms
from ausrichten import ausrichten
from entzerren import ausblenden, foto, panorama, zweitblick
from messen import _delta_e_lab, delta_e, messen



def _quader(x1, y1, x2, y2, h, basis=0.):
    return dict(ring=[[x1, y1], [x2, y1], [x2, y2], [x1, y2]], dach=h, boden=basis)


def _strassenzug(haeuser, yaw=20., neigung=0.):
    """Unabhängiger Bildaufbau über Strahl-Box-Intervalle, Standort (0,0,2)."""
    h, w = 540, 1080
    phi = (np.arange(w)+.5-w/2)*(2*np.pi/w)
    alpha = (h/2-np.arange(h)[:, None]-.5)*(np.pi/h)
    rechts = np.sin(phi)*np.cos(alpha)
    vorn = np.cos(phi)*np.cos(alpha)
    oben = np.sin(alpha)
    s, c = np.sin(np.radians(neigung)), np.cos(np.radians(neigung))
    vorn, oben = c*vorn-s*oben, s*vorn+c*oben
    s, c = np.sin(np.radians(yaw)), np.cos(np.radians(yaw))
    dx, dy = c*rechts+s*vorn, c*vorn-s*rechts
    rgb = np.full((h, w, 3), [121, 179, 230], np.uint8)
    for haus in haeuser:
        (x1, y1), _, (x2, y2), _ = haus["ring"]
        with np.errstate(divide="ignore"):
            a, b = x1/dx, x2/dx
            u, v = y1/dy, y2/dy
        ein = np.maximum(0, np.maximum(np.minimum(a, b), np.minimum(u, v)))
        aus = np.minimum(np.maximum(a, b), np.maximum(u, v))
        rgb[(aus > ein) & (ein*oben+2 <= haus["dach"])] = [168, 117, 84]
    return rgb


def _schraegfoto():
    """Bekannte Projektivabbildung einer 8 × 6 m großen, rechteckigen Wand."""
    def punkt(x, y):
        return ((400*x+50*y+70)/(1+.18*x-.08*y),
                (30*x+260*y+60)/(1+.18*x-.08*y))

    fotoquelle = Image.new("RGB", (580, 400), (87, 111, 130))
    draw = ImageDraw.Draw(fotoquelle)
    ecken = [punkt(0, 0), punkt(1, 0), punkt(1, 1), punkt(0, 1)]
    draw.polygon(ecken, fill=(210, 165, 121))
    draw.polygon([punkt(.25, .25), punkt(.50, .25), punkt(.50, .75), punkt(.25, .75)],
                 fill=(32, 38, 42))
    ecken = np.array(ecken)+[[3, -2], [2, 1], [-2, 3], [1, -3]]
    return np.array(fotoquelle), ecken, [punkt(.2, .5), punkt(.7, .5), 4.]


class TestGeometrie(unittest.TestCase):
    def test_kompass_zehn_grad_standort_baum_und_neigung(self):
        block = [_quader(-13, 9, -3, 17, 8), _quader(-3, 12, 4, 17, 17),
                 _quader(4, 8, 15, 17, 11), _quader(10, -5, 15, 8, 10),
                 _quader(8, -15, 15, -5, 14), _quader(-6, -17, 8, -6, 15),
                 _quader(-15, -15, -6, -6, 9), _quader(-18, -6, -9, 9, 11)]
        bild = _strassenzug(block, neigung=1.5)
        bild[40:300, 225:345] = [32, 109, 43]
        # Hinter den sichtbaren Häusern liegen weitere 67 kleinere Häuser.
        # Die Suche sieht so 300 Kanten, davon 268 vollständig verdeckte.
        for i in range(67):
            phi = 2*np.pi*i/67
            x, y = 70*np.cos(phi), 70*np.sin(phi)
            block.append(_quader(x-2, y-2, x+2, y+2, 9))
        pose = ausrichten(bild, block, dict(x=1.2, y=-.8, z=2., yaw=30.))
        self.assertAlmostEqual(pose["yaw"], 20., delta=.65)
        self.assertAlmostEqual(pose["pitch"], 1.5, delta=.35)
        self.assertLess(np.hypot(pose["x"], pose["y"]), .3)

    def test_mehrdeutige_schlucht(self):
        block = [_quader(-9, -100, -5, 100, 14), _quader(5, -100, 9, 100, 14)]
        with self.assertRaises(ValueError):
            ausrichten(_strassenzug(block), block, dict(x=0, y=0, z=2, yaw=20))

    def test_hang_vorderhaus_und_naht(self):
        source = np.full((360, 720, 3), 123, np.uint8)
        block = [_quader(-5, 10, 5, 15, 8, [0, 2, 2, 0]), _quader(-1, 5, 1, 6, 3)]
        pose = dict(x=0, y=0, z=2, yaw=180)
        sicht = ausblenden(source, [])
        bild, ok, ppm = panorama(source, block, pose, 0, 0, ppm=24, gueltig=sicht)
        self.assertEqual((bild.shape, ppm), ((192, 240, 3), 24))
        self.assertTrue(ok[24, 120])   # Über das Vorderhaus hinweg
        self.assertFalse(ok[144, 120])
        self.assertTrue(ok[-12, 10])
        self.assertFalse(ok[-12, -10])
        self.assertTrue((bild[~ok] == 0).all())
        self.assertTrue((bild[ok] == 123).all())
        with self.assertRaises(ValueError):
            panorama(source, block, pose, 0, 2, gueltig=sicht)

    def test_ecke_und_nachbar_gleicher_farbe(self):
        block = [_quader(4, 7, 10, 11, 8), _quader(10, 7, 15, 14, 8)]
        rgb = np.full((360, 720, 3), [180, 145, 137], np.uint8)
        for haus, kante, meter in [(0, 0, 6), (0, 3, 4), (1, 0, 5)]:
            front, ok, p = panorama(rgb, block, dict(x=0, y=0, z=2, yaw=0),
                                    haus, kante, gueltig=ausblenden(rgb, []), ppm=20)
            self.assertEqual(front.shape[1], meter*p)
            self.assertTrue(ok.all())

    def test_fluchtpunkte_und_falscher_massstab(self):
        rgb, ecken, kontrolle = _schraegfoto()
        ok = ausblenden(rgb, [])
        front, frei, p = foto(rgb, ecken, 8., 6., gueltig=ok, ppm=40, kontrollmass=kontrolle)
        self.assertTrue(frei.all())
        y, x = np.where(front[:, :, 0] < 60)
        self.assertAlmostEqual(np.ptp(x)/p, 2., delta=.08)
        self.assertAlmostEqual(np.ptp(y)/p, 3., delta=.08)
        self.assertAlmostEqual(np.mean(x)/p, 3., delta=.08)
        with self.assertRaisesRegex(ValueError, "Maßstab"):
            foto(rgb, ecken, 8.*1.15, 6.*1.15, gueltig=ok, kontrollmass=kontrolle)

    def test_bekannte_kamera_ein_referenzmass(self):
        rgb = np.full((420, 540, 3), 110, np.uint8)
        rgb[60:360, 70:470] = 220
        ecken = [(70, 60), (470, 60), (470, 360), (70, 360)]
        k = (600, 600, 270, 210)
        ok = ausblenden(rgb, [])
        bild, _, ppm = foto(rgb, ecken, 8, gueltig=ok, ppm=32, kamera=k)
        self.assertAlmostEqual(bild.shape[0]/ppm, 6., delta=.08)
        with self.assertRaises(ValueError):
            foto(rgb, ecken, 8, gueltig=ok)
        with self.assertRaises(ValueError):
            foto(rgb, ecken, 8, 7, gueltig=ok, kamera=k)

    def test_ausblenden_ohne_uebermalen(self):
        rgb, ecken, _ = _schraegfoto()
        with self.assertRaises(ValueError):
            foto(rgb, ecken, 8., 6.)
        polygon = [[(170, 140), (250, 140), (250, 250), (170, 250)]]
        ok = ausblenden(rgb, polygon)
        erste, maske, _ = foto(rgb, ecken, 8., 6., gueltig=ok)
        rgb[~ok] = 255
        zweite, maske2, _ = foto(rgb, ecken, 8., 6., gueltig=ok)
        self.assertTrue(np.array_equal(erste, zweite))
        self.assertTrue(np.array_equal(maske, maske2))
        self.assertGreater((~maske).mean(), .06)
        self.assertTrue((erste[~maske] == 0).all())

    def test_bewegter_vordergrund_und_sichtmasken(self):
        ruhig = np.full((120, 160, 3), [176, 120, 90], np.uint8)
        vorher = ruhig.copy()
        vorher[60:100, 10:60] = [224, 52, 45]
        nachher = (ruhig*.9).astype(np.uint8)
        nachher[60:100, 100:150] = [224, 52, 45]
        ok = ausblenden(vorher, [[(4, 8), (30, 8), (30, 30), (4, 30)]])
        a = vorher, ok, 32
        b = nachher, ausblenden(nachher, []), 32
        front, frei, _ = zweitblick(a, b)
        self.assertFalse(frei[80, 35] or frei[80, 125] or frei[20, 20])
        self.assertTrue(frei[40, 100])
        self.assertTrue(np.array_equal(front[frei], vorher[frei]))
        self.assertTrue((front[~frei] == 0).all())

    def test_fischaugenrand(self):
        rgb, ecken, _ = _schraegfoto()
        y, x = np.indices(rgb.shape[:2])
        faktor = 1+.6*(((x-290)/290)**2+((y-200)/200)**2)
        u = np.clip(np.rint(290+(x-290)*faktor), 0, 579).astype(int)
        v = np.clip(np.rint(200+(y-200)*faktor), 0, 399).astype(int)
        fisch = rgb[v, u]
        with self.assertRaises(ValueError):
            foto(fisch, ecken, 8., 6., gueltig=ausblenden(fisch, []))


def _messwand():
    """12 × 10 m, drei OG à 3 m über 3 m EG, vier Achsen je Reihe."""
    rgb = np.full((480, 400, 3), [216, 184, 137], np.uint8)
    tiefe = np.zeros(rgb.shape[:2], dtype=float)
    for y in range(28, 480, 120):
        for x in range(30, 400, 100):
            rgb[y:y+64, x:x+40] = [58, 60, 67]
            tiefe[y:y+64, x:x+40] = .15
    return rgb, np.ones_like(tiefe, bool), tiefe


class TestMessung(unittest.TestCase):
    def test_farbnorm(self):
        # CIEDE2000-Testpaare 1, 7 und 10 aus Sharma/Wu/Dalal (2005).
        for a, b, d in (
            ((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425),
            ((50, 0, 0), (50, -1, 2), 2.3669),
            ((50, 2.49, -.001), (50, -2.49, .001), 7.1792),
        ):
            self.assertAlmostEqual(_delta_e_lab(a, b), d, places=4)
            self.assertAlmostEqual(_delta_e_lab(b, a), d, places=4)
        self.assertAlmostEqual(delta_e('#000000', '#FFFFFF'), 100., places=4)
        self.assertEqual(delta_e('#fefe00', '#FEFE00'), 0)
        with self.assertRaises(ValueError):
            delta_e('rot', '#112233')

    def test_masse_und_kontrolle(self):
        rgb, ok, d = _messwand()
        m = messen(rgb, ok, 40, referenz_px_pro_m=40, tiefe_m=d, graukarte=(118,)*3)
        json.dumps(m, allow_nan=False)
        self.assertTrue(m['sicher'], m)
        w = m['werte']
        for k, v in dict(geschosse=4, eg_m=3, og_m=3, achse_m=2.5,
                         fenster_b_m=1., fenster_h_m=1.6,
                         fensteranteil=16 * 1.6 / 120).items():
            self.assertAlmostEqual(w[k], v, places=4)
        self.assertLess(delta_e(w['wandfarbe'], '#D8B889'), 1)
        self.assertEqual(set(w), set(m['sicherheit']))
        for k, q in m['sicherheit'].items():
            self.assertEqual(q == 0, w[k] is None)
            self.assertTrue(0 <= q <= 1)

    def test_maske_entfernt_information(self):
        rgb, ok, _ = _messwand()
        ok[20:250, 45:107] = False
        a = messen(rgb, ok, 40)
        rgb[~ok] = np.random.default_rng(42).integers(256, size=(int((~ok).sum()), 3))
        self.assertEqual(a, messen(rgb, ok, 40))
        self.assertFalse(a['sicher'])
        self.assertEqual(a['werte']['geschosse'], 4)

    def test_weder_fantasieskala_noch_falsche_sicherheit(self):
        rgb, ok, d = _messwand()
        for p in (None, 46, 34):
            m = messen(rgb, ok, p, referenz_px_pro_m=40)
            self.assertFalse(m['sicher'])
            for k, v in m['werte'].items():
                if k.endswith('_m'):
                    self.assertIsNone(v, k)
        ohne = messen(rgb, ok, 40)
        flach = messen(rgb, ok, 40, tiefe_m=d*0, graukarte=(118,)*3, referenz_px_pro_m=40)
        self.assertFalse(ohne['sicher'])
        self.assertFalse(flach['sicher'])
        self.assertIsNone(flach['werte']['geschosse'])
        self.assertIsNone(flach['werte']['fenster_b_m'])

    def test_kleiner_heller_fleck_keine_verlaessliche_belichtung(self):
        rgb, ok, _ = _messwand()
        nacht = rgb // 10
        nacht[:50, :50] = 220
        for bild in (nacht, np.full_like(rgb, 255), np.zeros_like(rgb)):
            m = messen(bild, ok, 40)
            self.assertFalse(m['sicher'])
            self.assertFalse(any(m['sicherheit'].values()))

    def test_fehlende_und_unbrauchbare_eingaben(self):
        rgb, ok, _ = _messwand()
        for p in (0, -1, float('inf'), float('nan')):
            with self.assertRaises(ValueError):
                messen(rgb, ok, p)
        with self.assertRaises(ValueError):
            messen(rgb, ok[1:], 40)
        with self.assertRaises(ValueError):
            messen(rgb, ok, 40, graukarte=(0, 90, 90))
        with self.assertRaises(ValueError):
            messen(rgb, ok, 40, tiefe_m=np.ones(1))
        self.assertFalse(messen(rgb, ok & False, 40)['sicher'])

    def test_schatten_fensterlaeden_und_baender(self):
        rgb, ok, _ = _messwand()
        rgb[:9] = rgb[-12:] = 150
        for y in range(28, 480, 120):
            for x in range(30, 400, 100):
                for links in (x - 15, x + 40):
                    rgb[y:y+64, links:links+15] = 60
                    rgb[y:y+64:4, links:links+15] = 105
        rgb[:, :200] //= 2
        w = messen(rgb, ok, 40)['werte']
        self.assertTrue(w['laeden'])
        self.assertTrue(w['gesims'])
        self.assertTrue(w['sockel'])
        self.assertAlmostEqual(w['fenster_b_m'], 1, places=2)
        self.assertLess(delta_e(w['wandfarbe'], '#D8B889'), 1)

    def test_erdgeschoss_mit_unterschiedlichen_oeffnungen(self):
        for art in ('Tür', 'Tor', 'Laden', 'Bogengang'):
            rgb, ok, _ = _messwand()
            rgb[360:] = rgb[0]
            if art == 'Tür':
                rgb[400:, 180:220] = 60
            elif art == 'Tor':
                rgb[400:, 144:256] = 60
            elif art == 'Laden':
                rgb[400:, 144:256] = 40
                rgb[400:, 144:256:3] = 105
            else:
                y, x = np.indices(ok.shape)
                for mitte in (100, 200, 300):
                    rgb[((x-mitte)**2 + (y-425)**2 <= 35**2) |
                        ((abs(x-mitte) <= 35) & (y >= 425))] = 70
            w = messen(rgb, ok, 40)['werte']
            self.assertEqual(w['erdgeschoss'], art)
            self.assertEqual(w['geschosse'], 4)
            self.assertAlmostEqual(w['og_m'], 3)
            self.assertAlmostEqual(w['eg_m'], 3)

    def test_balkongelaender_und_ziegelfugen(self):
        rgb, ok, _ = _messwand()
        for y in range(28, 360, 120):
            for x in range(30, 400, 100):
                rgb[y+41:y+67, x-14:x+55:6] = 146
                rgb[y+67:y+70, x-15:x+55] = 146
        self.assertTrue(messen(rgb, ok, 40)['werte']['balkone'])
        rgb[:] = [171, 109, 91]
        for y in range(0, 480, 4):
            rgb[y] = [195, 165, 144]
            rgb[y:y+4, (y//4 % 2)*6::12] = [195, 165, 144]
        m = messen(rgb, ok, 40)
        self.assertEqual(m['werte']['wandstoff'], 'brick')
        self.assertIsNone(m['werte']['geschosse'])
        self.assertIsNone(m['werte']['sockel'])
        self.assertIsNone(m['werte']['gesims'])

    def test_farbstich_aus_graukarte(self):
        # Kanalspezifisches Licht im linearen Raum, keine Addition auf sRGB.
        rgb, ok, _ = _messwand()
        karte = np.array([91., 103., 127.])
        licht = ((karte / 255 + .055) / 1.055)**2.4 / .18
        linear = ((rgb.astype(float) / 255 + .055) / 1.055)**2.4 * licht
        bild = np.rint(255 * (1.055 * linear**(1 / 2.4) - .055)).astype('u1')
        roh = messen(bild, ok, 40)['werte']['wandfarbe']
        farbe = messen(bild, ok, 40, graukarte=karte)['werte']['wandfarbe']
        self.assertGreater(delta_e(roh, '#D8B889'), 8)
        self.assertLess(delta_e(farbe, '#D8B889'), 1)

    def test_unterschiedliche_aufloesungen_und_geschosszahlen(self):
        for p in (12, 20, 32, 55):
            for n in (1, 2, 3, 7):
                with self.subTest(px_pro_m=p, geschosse=n):
                    rgb = np.full((3*n*p, 10*p, 3), 184, np.uint8)
                    ok = np.ones(rgb.shape[:2], bool)
                    for etage in range(n):
                        for x in (p, 3*p, 5*p, 7*p, 9*p):
                            y = (3*etage + 1.5) * p
                            rgb[round(y-.8*p):round(y+.8*p), round(x-.5*p):round(x+.5*p)] = 65
                    w = messen(rgb, ok, p)['werte']
                    self.assertEqual(w['geschosse'], n)
                    self.assertAlmostEqual(w['achse_m'], 2, places=2)
                    self.assertAlmostEqual(w['fenster_h_m'], 1.6, delta=1/p)


def _aufnahme(rgb, licht=1., zusatz=0., seed=57):
    """Synthetische Aufnahme mit Licht im linearen Raum, Optik und Sensorrauschen."""
    rng = np.random.default_rng(seed)
    x = rgb.astype(float) / 255.
    signal = np.where(x < .04045, x/12.92, ((x + .055)/1.055)**2.4)
    signal = gaussian_filter(signal * licht + zusatz, (.55, .55, 0))
    sensor = rng.poisson(12000 * signal) + rng.normal(0, 3., signal.shape)
    x = np.clip(sensor / 12000, 0, 1)
    srgb = np.where(x <= .0031308, 12.92*x, 1.055*x**(1/2.4) - .055)
    return np.rint(255*srgb).astype(np.uint8)


class TestStressHausfront(unittest.TestCase):
    def test_nacht_mit_bewohnten_hellen_fenstern(self):
        rgb, ok, d = _messwand()
        lampen = np.zeros_like(rgb, dtype=float)
        for y, x in [(28, 130), (148, 230), (268, 30), (388, 330)]:
            lampen[y:y+64, x:x+40] = (.72, .40, .12)
        bild = _aufnahme(rgb, np.array([.008, .012, .023]), lampen)
        self.assertGreater(np.mean(bild[..., 0] > 170), .04)
        m = messen(bild, ok, 40, referenz_px_pro_m=40, tiefe_m=d)
        self.assertFalse(m['sicher'])
        self.assertIsNone(m['werte']['wandfarbe'])
        self.assertIsNone(m['werte']['geschosse'])
        self.assertTrue(any('Nacht' in g for g in m['gruende']))

    def test_gegenlicht_mit_ueberstrahlter_diagonale(self):
        rgb, ok, d = _messwand()
        y, x = np.indices(ok.shape)
        schleier = np.clip((330 - y - .6*x) / 65., 0, 1)
        bild = _aufnahme(rgb, .28, 1.1 * schleier[..., None]**2)
        # Teil der Front noch gut erkennbar, andere Seite in allen Kanälen weiß.
        self.assertGreater(bild[350:].std(), 20)
        self.assertGreater(np.mean((bild == 255).all(axis=2)), .28)
        m = messen(bild, ok, 40, referenz_px_pro_m=40, tiefe_m=d)
        self.assertFalse(m['sicher'])
        self.assertIsNone(m['werte']['wandfarbe'])
        self.assertIsNone(m['werte']['fenster_b_m'])
        self.assertTrue(any('Gegenlicht' in g for g in m['gruende']))

    def test_baum_verdeckt_genau_die_haelfte(self):
        rgb, ok, d = _messwand()
        rng = np.random.default_rng(128)
        y, x = np.indices(ok.shape)
        # Silhouette aus mehreren Kronen, Laubrand und Stamm. Die obere
        # Hälfte der Abstände belegt auch bei Gleichstand genau 50 Prozent.
        stamm = 16 - abs(x - 100 - .06*y)
        kronen = np.maximum.reduce([
            r - np.hypot(x-a, y-b) for a, b, r in
            ((80, 140, 148), (192, 150, 100), (95, 235, 138), (135, 64, 87))])
        relief = np.maximum(stamm, kronen + gaussian_filter(rng.normal(size=ok.shape), 3)*130)
        maske = np.zeros_like(ok)
        halb = relief.size // 2
        maske.flat[np.argpartition(relief.ravel(), halb)[halb:]] = True
        ok[maske] = False
        self.assertEqual(int(ok.sum())*2, ok.size)
        a = _aufnahme(rgb)
        a[maske] = np.where((stamm[maske] > kronen[maske])[:, None],
                            [93, 65, 36], [50, 118, 45])
        m = messen(a, ok, 40, tiefe_m=d, referenz_px_pro_m=40, graukarte=(118,)*3)
        self.assertFalse(m['sicher'])
        self.assertTrue(all(v is None for v in m['werte'].values()))
        self.assertTrue(any('verdeckt' in g for g in m['gruende']))
        # Der ganze verdeckte Bereich wird ignoriert, auch wenn dort ein
        # zweites, vollkommen regelmäßiges Fensterraster läge.
        a[maske] = rgb[maske]
        self.assertEqual(m, messen(a, ok, 40, tiefe_m=d, referenz_px_pro_m=40, graukarte=(118,)*3))

    def test_trompe_loeil_identisches_rgb_verschiedene_tiefe(self):
        rgb, ok, d = _messwand()
        bild = _aufnahme(rgb)
        rauschen = np.random.default_rng(72).normal(0, .004, ok.shape)
        args = dict(referenz_px_pro_m=40, graukarte=(118,)*3)
        real = messen(bild, ok, 40, tiefe_m=d + rauschen, **args)
        kunst = messen(bild, ok, 40, tiefe_m=rauschen, **args)
        monokular = messen(bild, ok, 40, **args)
        self.assertTrue(real['sicher'], real)
        self.assertEqual(real['werte']['geschosse'], 4)
        self.assertFalse(kunst['sicher'])
        self.assertIsNone(kunst['werte']['geschosse'])
        self.assertIsNone(kunst['werte']['fensteranteil'])
        self.assertTrue(any('aufgemalt' in g for g in kunst['gruende']))
        self.assertFalse(monokular['sicher'])
        self.assertLess(monokular['sicherheit']['geschosse'], real['sicherheit']['geschosse'])

    def test_schaufenster_mit_gespiegeltem_gegenueber(self):
        rgb, ok, _ = _messwand()
        rgb[360:] = rgb[0]
        # Eine 2,8 × 2 m große Scheibe im EG. In der Spiegelung des Hauses
        # gegenüber sind zwei zusätzliche Reihen mit je vier Fenstern sichtbar.
        y, x = np.indices((80, 112))
        u = 111 - x + .08*y
        v = y + .045*x
        glas = np.zeros((80, 112, 3), np.uint8)
        glas[:] = (88, 108, 126)
        glas[((u % 28) < 14) & ((v % 40) < 24)] = (24, 35, 44)
        glas[:, 54:57] = (176, 182, 191)
        glas[(u > 79) & (u < 82)] = (210, 216, 223)
        rgb[400:, 144:256] = glas
        m = messen(_aufnahme(rgb), ok, 40)
        w = m['werte']
        self.assertEqual(w['erdgeschoss'], 'Laden')
        self.assertEqual(w['geschosse'], 4)
        self.assertAlmostEqual(w['achse_m'], 2.5, delta=.05)
        self.assertAlmostEqual(w['fenster_b_m'], 1, delta=.05)
        self.assertAlmostEqual(w['fenster_h_m'], 1.6, delta=.05)
        self.assertAlmostEqual(w['fensteranteil'], 12*1.6/120, delta=.01)
        self.assertFalse(m['sicher'])


class TestBaukasten(unittest.TestCase):
    """Erfundene IDs, URLs, Prüfsummen und Maße, kein Netz und kein echtes Foto."""

    @classmethod
    def setUpClass(cls):
        cls.basis = bk57.lesen()
        cls.haus = dict(id="ziel", ort="ort-2", gegend="ZoneA", alter="alt",
                        bauweise="Haussmann-Haus", hoehe_m=17, breite_m=14, block="zeile")

    def zeile(self, i, **ueberschreiben):
        w = dict(geschosse=5, eg_m=4.2, og_m=3.1, achse_m=2 + i / 10,
                 fenster_b_m=1 + i / 20, fenster_h_m=2, fensteranteil=.29,
                 laeden=i % 2 == 1, wandfarbe=f"#{170+i:02x}9876", wandstoff="brick")
        r = dict(self.haus, id=f"test{i}", ort="ort-1", sha256=f"{i:064x}",
                 quelle=f"https://panoramax.ign.fr/testfixture/{i}", lizenz="etalab-2.0",
                 sicher=False, werte=w, sicherheit=dict.fromkeys(w, .8))
        return {**r, **ueberschreiben}

    def test_alle_bauweisen_als_unveraenderter_rueckfall(self):
        m = bk57.bauen([], self.basis)
        self.assertEqual(len(m["bauweisen"]), 27)
        self.assertEqual(m["bauweisen"], self.basis["bauweisen"])
        for b in self.basis["bauweisen"]:
            h = dict(self.haus, bauweise=b["name"])
            self.assertEqual(bk57.profil(m, h), b)
            v = bk57.vorhersage(m, h)
            self.assertEqual(v["status"], "keine_messungen")
            for k, f in bk57.MASSE.items():
                self.assertEqual(v["werte"][k], b[f]["wert"][1] if b[f] else None)
        self.assertIsNone(bk57.profil(m, dict(self.haus, bauweise="unbekannt")))

    def test_region_und_ausserhalb(self):
        m = bk57.bauen([self.zeile(i) for i in range(1, 4)], self.basis, prueforte=["ort-2"])
        v = bk57.vorhersage(m, self.haus)
        self.assertEqual(v["werte"]["achse_m"], 2.2)
        self.assertEqual(v["werte"]["wandfarbe"], "#AC9876")
        self.assertTrue(v["werte"]["laeden"])
        self.assertAlmostEqual(v["streuung"]["achse_m"]["mad"], .1)
        p = bk57.profil(m, self.haus)
        self.assertEqual(p["achse_m"]["wert"], [2.1, 2.2, 2.3])
        self.assertEqual(p["geschoss_eg_m"]["herkunft"], "Frontmessung")
        for a in [dict(gegend="ZoneB"), dict(alter="neu"), dict(hoehe_m=22),
                  dict(breite_m=10.99), dict(breite_m=None), dict(bauweise="Plattenbau")]:
            h = dict(self.haus, **a)
            self.assertEqual(bk57.vorhersage(m, h)["status"], "keine_messungen")

    def test_foto_nicht_fuenffach_zaehlen(self):
        r = [self.zeile(1), self.zeile(2)] + [self.zeile(8, id=f"foto8-{i}") for i in range(5)]
        v = bk57.vorhersage(bk57.bauen(r, self.basis), self.haus)
        self.assertEqual(v["werte"]["achse_m"], 2.2)
        self.assertEqual(v["streuung"]["achse_m"]["fotos"], 3)
        self.assertEqual(v["streuung"]["achse_m"]["fronten"], 7)
        v = bk57.vorhersage(bk57.bauen(r[1:], self.basis), self.haus)
        self.assertEqual(v["status"], "zu_wenig_fotos")
        self.assertEqual(v["werte"]["achse_m"], 2.6)

    def test_einzelsperre_und_sicherheit(self):
        r = [self.zeile(i, gesperrt=["wandstoff"]) for i in range(1, 4)]
        r[0]["sicherheit"]["achse_m"] = .64
        r[0]["sicherheit"]["geschosse"] = .65
        r.append(self.zeile(4, nicht_lernen=True))
        v = bk57.vorhersage(bk57.bauen(r, self.basis), self.haus)
        self.assertIsNone(v["werte"]["wandstoff"])
        self.assertEqual(v["herkunft"]["achse_m"], "Basis")
        self.assertEqual(v["herkunft"]["geschosse"], "Frontmessung")
        self.assertEqual(v["streuung"]["achse_m"]["fotos"], 2)

    def test_schwache_indizien_bleiben_diagnostisch(self):
        r = [self.zeile(i, sicherheit={"laeden": .55}) for i in range(1, 7)]
        m = bk57.bauen(r, self.basis)
        gruppe, = m["hausfronten"]["gruppen"].values()
        self.assertFalse(gruppe["schwach"]["laeden"]["aktiv"])
        self.assertEqual(gruppe["schwach"]["laeden"]["fotos"], 6)
        self.assertEqual(bk57.vorhersage(m, self.haus)["status"], "nur_schwache_indizien")
        self.assertIsNone(bk57.vorhersage(m, self.haus)["werte"]["laeden"])

    def test_leck_und_falsche_herkunft_stoppen(self):
        r = self.zeile(1, ort="Ört 1")
        for optionen in [dict(prueforte=["ort-1"]), dict(pruef_hashes=[r["sha256"]])]:
            with self.assertRaises(ValueError):
                bk57.bauen([r], self.basis, **optionen)
        with self.assertRaisesRegex(ValueError, "Prüfort"):
            bk57.bauen([r], self.basis, prueforte="ort1")
        with self.assertRaises(ValueError):
            bk57.bauen([r, r], self.basis)
        for anders in [dict(sha256="xx"), dict(quelle="https://panoramax.ign.fr.unerlaubt/test"),
                       dict(lizenz="CC BY 4.0"), dict(lizenz="etalab-2.0-SA"),
                       dict(sicherheit={"achse_m": float("nan")})]:
            with self.assertRaises(ValueError):
                bk57.bauen([dict(r, **anders)], self.basis)
        for liz in ("CC BY-NC 4.0", "CC BY-SA 3.0", "CC BY-ND 2.0"):
            self.assertFalse(bk57.zulaessig("https://commons.wikimedia.org/test", liz))
        self.assertTrue(bk57.zulaessig("https://api.data.amsterdam.nl/panorama/test", "CC-BY-4.0"))
        self.assertTrue(bk57.zulaessig("https://commons.wikimedia.org/test", "CC0"))

    def test_variation_und_vorrang(self):
        m = bk57.bauen([self.zeile(i) for i in range(1, 7)], self.basis)
        def achsen():
            return [bk57.vorhersage(m, dict(self.haus, id=f"haus{i}"), variante=True)
                    ["werte"]["achse_m"] for i in range(8)]
        a = achsen()
        self.assertEqual(a, achsen())
        self.assertGreater(len(set(a)), 1)
        self.assertTrue(all(2.1 <= x <= 2.6 for x in a))
        e = {"class": "house"}
        neu = bk57.eintragen(m, self.haus, e)
        self.assertEqual(neu["num_floors"], 5)
        self.assertEqual(neu["facade_material"], "brick")
        self.assertNotIn("num_floors", e)
        for alt in [dict(e, num_floors=6, facade_color="#010203"),
                    dict(e, num_floors=5, amt_holz=True), {"class": "church"}]:
            self.assertEqual(bk57.eintragen(m, self.haus, alt), alt)
        h = dict(self.haus, karten_geschosse=6)
        self.assertEqual(bk57.eintragen(m, h, e)["num_floors"], 6)

    def test_wiederaufnahme_und_geaenderte_daten(self):
        r = [self.zeile(i) for i in range(1, 4)]
        with tempfile.TemporaryDirectory() as pfad:
            m = bk57.bauen(r, self.basis, fortschritt=pfad)
            with patch.object(bk57, "_zusammenfassen", side_effect=AssertionError):
                self.assertEqual(m, bk57.bauen(r[::-1], self.basis, fortschritt=pfad))
            r[1]["werte"]["achse_m"] = 2.25
            self.assertNotEqual(m, bk57.bauen(r, self.basis, fortschritt=pfad))



KERN = ("geschosse", "achse_m", "fenster_b_m", "fenster_h_m", "wandfarbe")


def _quote(ok, n):
    return dict(richtig=ok, n=n, anteil=ok/n if n else None)


def _fehler(fehler, n):
    return dict(mittel=mean(fehler) if fehler else None, n=len(fehler), fehlend=n-len(fehler))


def _korrekt(k, wert, soll):
    if wert is None or soll is None:
        return False
    if k == "wandfarbe":
        return delta_e(wert, soll) <= 8
    grenze = {"geschosse": 0, "achse_m": .1*soll, "fenster_b_m": .15, "fenster_h_m": .15}
    return abs(wert-soll) <= grenze[k] + 1e-10


def pruefen(rows, mess):
    """Alle aufgelisteten Fronten mitzählen. Keine Ausfälle aus Quoten streichen."""
    vergleich = [(r["hand"], mess[r["id"]]) for r in rows]
    n = len(rows)
    out = {"fronten": n, "verworfen": sum(m.get("verworfen", False) for _, m in vergleich)}
    for k in KERN:
        paare = [(ref.get(k), m["werte"].get(k)) for ref, m in vergleich if ref.get(k) is not None]
        gueltig = [(s, w) for s, w in paare if w is not None]
        if k in KERN[:2]:
            ok = sum(_korrekt(k, w, s) for s, w in gueltig)
            out[k] = dict(_quote(ok, len(paare)), ausgegeben=len(gueltig))
        else:
            fehler = [delta_e(s, w) if k == "wandfarbe" else abs(s-w) for s, w in gueltig]
            out[k] = _fehler(fehler, len(paare))
        out[k]["ohne_referenz"] = n-len(paare)
    sicher = [(ref, m) for ref, m in vergleich if m["sicher"]]
    gut = sum(all(_korrekt(k, m["werte"].get(k), ref.get(k)) for k in KERN)
              for ref, m in sicher)
    out["sicher"] = _quote(gut, len(sicher))
    # Nur eine Diagnose im Farbraum des Fotos. Kein Ersatz für hand.wandfarbe.
    roh = [(ref["fototon"], m["werte"].get("wandfarbe"))
           for ref, m in vergleich if ref.get("fototon")]
    out["fototon_de2000"] = _fehler([delta_e(s, w) for s, w in roh if w], len(roh))
    return out


def _haus(r):
    return {k: r[k] for k in ("id", "ort", "gegend", "alter", "bauweise", "hoehe_m", "breite_m")}


def vergleich(rows, basis, modell):
    """Mittlerer absoluter relativer Fehler. Erst Felder, dann Fronten, dann Orte."""
    neu, alt = defaultdict(list), defaultdict(list)
    wirksam = 0
    for r in rows:
        h = _haus(r)
        a = bk57.vorhersage(basis, h)["werte"]
        v = bk57.vorhersage(modell, h)
        keys = [k for k in KERN[:4] if a[k] is not None and r["hand"].get(k)]
        if not keys:
            raise ValueError("Keine gemeinsame Vergleichsgröße")
        def verlust(w):
            return mean(abs(w[k]/r["hand"][k] - 1) if w[k] is not None else 1. for k in keys)
        alt[h["ort"]].append(verlust(a))
        neu[h["ort"]].append(verlust(v["werte"]))
        wirksam += any(v["herkunft"][k] == "Frontmessung" for k in keys)
    werte = {o: dict(basis=mean(alt[o]), neu=mean(neu[o]), n=len(alt[o])) for o in sorted(alt)}
    a = mean(e["basis"] for e in werte.values())
    b = mean(e["neu"] for e in werte.values())
    return dict(basis=a, neu=b, verbesserung=1-b/a if a else None,
                mit_aktiver_gruppe=wirksam, orte=werte)


def _belege(rows, fotos, mess, hand=False):
    for r in rows:
        p = fotos[r["foto"]]
        z = _haus(r)
        z.update({k: p[k] for k in ("lizenz", "quelle", "sha256")})
        if hand:
            # Separater Versuch mit den vorher abgelesenen Reihen im Pilot.
            # Die unsichere Metrierung und Bildfarben ändern keine Tabellenwerte.
            z["werte"] = {k: r["hand"].get(k) for k in KERN[:4]}
            z["sicherheit"] = {k: (.7 if k == "geschosse" else .4) for k in z["werte"]}
            z["sicher"] = False
        else:
            m = mess[r["id"]]
            z.update(m)
            z["nicht_lernen"] = bool(m.get("verworfen") or m.get("nicht_lernen"))
        yield z


def bilanz(liste, lauf, ziel, basis=None):
    d, l = bk57.lesen(liste), bk57.lesen(lauf)
    gruppen = ms.trennen(d)
    if l["liste_sha256"] != hashlib.sha256(Path(liste).read_bytes()).hexdigest():
        raise ValueError("Andere Referenzliste")
    bilder = l["fotos"]
    if set(gruppen) != set(bilder):
        raise ValueError("Unvollständiger Lauf")
    mess, diagnose = {}, {}
    for key, block in gruppen.items():
        b = bilder[key]
        if set(b["messungen"]) != {r["id"] for r in block}:
            raise ValueError("Andere Fronten im Lauf")
        mess.update(b["messungen"])
        diagnose.update(b.get("diagnose", {}))
    pilot = [r for r in d["fronten"] if r["rolle"] == "pilot"]
    test = [r for r in d["fronten"] if r["rolle"] == "test"]
    orte = sorted({r["ort"] for r in test})
    hashes = {d["fotos"][r["foto"]]["sha256"] for r in test}
    if len(test) < 150 or len(orte) < 8:
        raise ValueError("Prüfmenge zu klein")
    aus = dict(stand=d["stand"], liste_sha256=l["liste_sha256"], rechenstand=l["rechenstand"],
               ziele=d["protokoll"]["ziele"])
    for name, block in (("pilot", pilot), ("test", test)):
        fotos = sorted({r["foto"] for r in block})
        aus[name] = dict(
            fotos=len(fotos), lagen=sum("pose" in bilder[k] for k in fotos),
            ablehnungen=dict(Counter(bilder[k]["ablehnung"] for k in fotos if "ablehnung" in bilder[k])),
            hauptlauf=pruefen(block, mess),
            diagnose=pruefen([r for r in block if r["id"] in diagnose], diagnose),
            orte={o: pruefen([r for r in block if r["ort"] == o], mess)
                  for o in sorted({r["ort"] for r in block})})
    # Die Testmessungen werden oben nur bewertet. Die Pilotfronten sind
    # die einzigen möglichen Eingaben für die Statistiken in beiden Versuchen.
    basis = bk57.lesen(basis)
    alt = bk57.bauen([], basis)
    ziel = Path(ziel)
    ziel.mkdir(exist_ok=True, parents=True)
    for name, hand in (("baukasten", False), ("handpilot", True)):
        belege = list(_belege(pilot, d["fotos"], mess, hand))
        modell = bk57.bauen(belege, basis, prueforte=orte, pruef_hashes=hashes,
                            fortschritt=ziel/"gruppen")
        modell["hausfronten"].update(
            liste_sha256=l["liste_sha256"], modus=name, prueforte=orte,
            pilotorte=sorted({r["ort"] for r in pilot}), freigabe=False)
        aus[name] = vergleich(test, alt, modell)
        bk57._schreiben(ziel/(name+".json"), modell)
    bk57._schreiben(ziel/"ergebnisse.json", aus)
    return aus


class TestProtokoll(unittest.TestCase):
    def test_ausfaelle_und_grenzen(self):
        ref = dict(geschosse=4, achse_m=3, fenster_b_m=1., fenster_h_m=2., wandfarbe="#818181")
        daten = [dict(id=i, hand=ref) for i in range(3)]
        aus = pruefen(daten, {
            0: dict(werte=dict(ref, achse_m=3.3, fenster_b_m=1.15), sicher=True),
            1: ms._leer("keine Lage"),
            2: dict(werte=dict(ref, fenster_h_m=1.84, geschosse=5), sicher=True)})
        self.assertEqual(aus["geschosse"]["anteil"], 1/3)
        self.assertEqual(aus["achse_m"]["anteil"], 2/3)
        self.assertEqual(aus["sicher"]["anteil"], .5)
        self.assertAlmostEqual(aus["fenster_h_m"]["mittel"], .08)
        self.assertEqual(aus["fenster_h_m"]["fehlend"], 1)
        self.assertIsNone(pruefen([], {})["sicher"]["anteil"])

    def test_raster_keine_freigabe(self):
        rgb, ok, _ = _messwand()
        ok = ms.sichtband(ok, "b24")
        # Die unterste Reihe ist verdeckt. Nur ein Hinweis aus der Periodizität.
        q = messen(rgb, ok, 40)
        self.assertFalse(q["sicher"])
        self.assertAlmostEqual(q["werte"]["achse_m"], 2.5, delta=.06)
        self.assertEqual(q["werte"]["geschosse"], 4)
        self.assertLess(q["sicherheit"]["geschosse"], .65)
        with self.assertRaises(ValueError):
            ms.sichtband(ok, None)

    def test_foto_wiederaufnahme_und_ortsleck(self):
        foto = Image.new("RGB", (580, 400), (110, 110, 110))
        b = io.BytesIO()
        foto.save(b, format="JPEG")
        roh = b.getvalue()
        f = dict(ort="Alpha", lizenz="CC0", sha256=hashlib.sha256(roh).hexdigest(),
                 quelle="https://upload.wikimedia.org/wikipedia/commons/test.jpg")
        r = dict(ort="Alpha", rolle="pilot", id="A", foto="X", polygone=[],
                 ecken=[[5, 5], [500, 5], [500, 300], [5, 300]], hand={"geschosse": 4})
        d = dict(fotos=dict(X=f), fronten=[r], geometrie={})
        self.assertNotIn("hand", ms.trennen(d)["X"][0])
        with tempfile.TemporaryDirectory() as pfad:
            p = Path(pfad)/"liste.json"
            bk57._schreiben(p, d)
            with self.assertRaises(ValueError):
                ms.stapel(p, pfad, abruf=lambda _: b"falsche Bytes")
            a = ms.stapel(p, pfad, abruf=lambda _: roh)
            self.assertEqual(a, ms.stapel(p, pfad, abruf=lambda _: self.fail("zweiter Abruf")))
            self.assertFalse(list(Path(pfad).glob("*.jpg")))
        for ort, sha in (("Alpha", "b"*64), ("Beta", f["sha256"])):
            d2 = deepcopy(d)
            d2["fotos"]["Y"] = dict(f, ort=ort, sha256=sha, quelle=f["quelle"]+"2")
            d2["fronten"].append(dict(r, ort=ort, id="B", rolle="test", foto="Y"))
            with self.assertRaisesRegex(ValueError, "Leck"):
                ms.trennen(d2)

    def test_nur_identisches_ign_objekt(self):
        import urllib.request
        req = urllib.request.Request("https://panoramax.ign.fr/api/pictures/"
                                     "12345678-9abc-4def-b012-3456789abcde/hd.jpg")
        url = ("https://panoramax-storage-public-fast.s3.gra.perf.cloud.ovh.net/"
               "main-pictures/12/34/56/78/9abc-4def-b012-3456789abcde.jpg")
        redirect = ms._Direkt().redirect_request
        self.assertEqual(redirect(req, None, 302, "", {}, url).full_url, url)
        for anders in (url.replace("12/34", "12/55"), url.replace("https:", "http:"),
                       url.replace(".net/", ".net.example.org/"), url+"?url=x"):
            with self.assertRaises(ValueError):
                redirect(req, None, 302, "", {}, anders)
        with self.assertRaises(ValueError):
            redirect(urllib.request.Request(url), None, 302, "", {}, url)

    def test_orte_gleich_gewichtet(self):
        basis = bk57.bauen([])
        haus = dict(id="1", ort="A", bauweise="Haussmann-Haus", gegend="FR",
                    alter="alt", hoehe_m=15, breite_m=12)
        n = bk57.vorhersage(basis, haus)["werte"]["geschosse"]
        a = dict(haus, hand={"geschosse": n})
        b = dict(haus, ort="B", hand={"geschosse": 2*n})
        self.assertEqual(vergleich([a, a, b], basis, basis)["basis"], .25)



def kontrollieren(liste, lauf, ziel, bil):
    """Optionale unabhängige Geometrie-, Farb- und Stichprobenkontrollen.

    Keine Rückwirkung auf Messungen oder Auswahl. Parquet enthält ausschließlich
    Zahlen, anonyme Schlüssel und Ortsgruppen aus der festgelegten Stichprobe.
    """
    import cv2
    import pyarrow as pa
    import pyarrow.parquet as pq
    from shapely.geometry import Polygon
    import torch

    d, fotos = bk57.lesen(liste), bk57.lesen(lauf)["fotos"]
    ringe = [Polygon(h[3]) for k in d["geometrie"].values() for h in k["haeuser"].values()]
    ungueltig = sum(not r.is_valid for r in ringe)
    daten, abweichung = [], []
    for r in d["fronten"]:
        if r["rolle"] != "test":
            continue
        p = d["fotos"][r["foto"]]
        g = d["geometrie"][p["gebiet"]]["haeuser"][str(r["haus"])]
        j = r["kante"]
        a, b = np.array([g[3][j], g[3][(j+1) % len(g[3])]])
        if abs(np.linalg.norm(b-a) - r["breite_m"]) > .001:
            raise ValueError("Kante passt nicht zur Eingabe")
        # Orthogonaler Abstand zur unendlichen Ebene. Bei einer um 1 m
        # parallel versetzten Front skaliert ein in den gleichen Strahlen
        # liegendes 1,20-m-Fenster exakt um 1,20/d Meter.
        s = np.array([p["start"]["x"], p["start"]["y"]])
        dist = abs(np.linalg.det(np.stack([s-a, b-a]))) / np.linalg.norm(b-a)
        if dist <= 0:
            raise ValueError("Kamera in Fassadenebene")
        m = fotos[r["foto"]]["messungen"][r["id"]]
        row = dict(id=r["id"], ort=r["ort"], foto=r["foto"], abstand_m=dist,
                   fehler_bei_1m=1.2/dist, verworfen=m.get("verworfen", False))
        for k in KERN[:-1]:
            row["wert_"+k] = m["werte"].get(k)
            row["evidenz_"+k] = m["sicherheit"].get(k, 0.)
            row["hand_"+k] = r["hand"].get(k)
        daten.append(row)
        farben = [r["hand"].get("fototon"), m["werte"].get("wandfarbe")]
        if all(farben):
            pix = np.array([list(bytes.fromhex(c[1:])) for c in farben], np.float32)
            lab = cv2.cvtColor((pix/255.)[None, :, :], cv2.COLOR_RGB2LAB)[0].astype(float)
            abweichung.append(abs(_delta_e_lab(*lab)-delta_e(*farben)))
    tabelle = pa.Table.from_pylist(daten)
    pfad = Path(ziel)/"pruefung.parquet"
    pq.write_table(tabelle, pfad)
    if not tabelle.equals(pq.read_table(pfad)):
        raise ValueError("Abweichender Parquet-Rücklauf")
    # Paarweise Orte ziehen, nicht einzelne Fenster. Unrepräsentative Orte
    # und systematische Fehler der Handreferenz erfasst der Bootstrap nicht.
    v = bil["handpilot"]["orte"]
    werte = torch.tensor([[v[o]["basis"], v[o]["neu"]] for o in sorted(v)], dtype=torch.float64)
    gen = torch.Generator().manual_seed(57)
    wahl = torch.randint(len(v), (20000, len(v)), generator=gen)
    paar = werte[wahl].mean(dim=1)
    reduktion = 1-paar[:, 1]/paar[:, 0]
    grenzen = torch.quantile(reduktion, torch.tensor([.025, .975], dtype=torch.float64))
    out = dict(ringe=len(ringe), ungueltige_ringe=ungueltig, prueffronten=len(daten),
               ueber_15cm_bei_1m=sum(int(x["fehler_bei_1m"] > .15) for x in daten),
               fototon_de2000_max_differenz_opencv=max(abweichung, default=None),
               handpilot_orte_bootstrap_025_975=grenzen.tolist())
    bk57._schreiben(Path(ziel)/"kontrolle.json", out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--auswerten", type=Path)
    parser.add_argument("--liste", type=Path, default=Path("fronten.json"))
    parser.add_argument("--basis", type=Path)
    parser.add_argument("--ziel", type=Path, default=Path("stand"))
    parser.add_argument("--kontrolle", action="store_true", help="Zusätzliche Offline-Prüfungen mit --auswerten")
    args, rest = parser.parse_known_args()
    if args.kontrolle and not args.auswerten:
        parser.error("--kontrolle braucht --auswerten")
    if args.auswerten:
        if rest:
            parser.error("Unbekannte Optionen")
        bil = bilanz(args.liste, args.auswerten, args.ziel, args.basis)
        print(json.dumps(bil["test"]["hauptlauf"], indent=2, ensure_ascii=False))
        print("Relative Fehlerreduktion", bil["baukasten"]["verbesserung"])
        if args.kontrolle:
            print(kontrollieren(args.liste, args.auswerten, args.ziel, bil))
    else:
        unittest.main(argv=["test_hausfronten.py", *rest])

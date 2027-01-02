"""Messungen auf einer einzelnen entzerrten Wand vom Traufrand bis zum Boden.

Ohne Modellgewichte, Netz, Dateizugriff oder Rückgabe von Bildausschnitten.
Sicherheit = heuristischer Evidenzwert zwischen 0 und 1, keine kalibrierte
Wahrscheinlichkeit. Unbekannt = None mit Evidenz 0. Die Schwellen sind
Arbeitsannahmen. Die Prüfziele werden hier weder gelernt noch verändert.
"""
from dataclasses import dataclass
import math
import re

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import find_peaks


_FELDER = ("geschosse eg_m og_m achse_m fenster_b_m fenster_h_m fensteranteil "
           "laeden balkone gesims sockel erdgeschoss wandstoff wandfarbe").split()


def _linear(rgb):
    x = np.asarray(rgb, float) / 255.
    return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def _lab(farbe):
    """sRGB mit D65-Weißpunkt und 2°-Normalbeobachter nach CIELAB."""
    if not isinstance(farbe, str) or not re.fullmatch(r"#[a-fA-F0-9]{6}", farbe):
        raise ValueError("sRGB als #RRGGBB erwartet")
    lin = _linear(list(bytes.fromhex(farbe[1:])))
    xyz = np.array([[.4124564, .3575761, .1804375],
                    [.2126729, .7151522, .0721750],
                    [.0193339, .1191920, .9503041]]) @ lin / [.95047, 1., 1.08883]
    d = 6 / 29
    x, y, z = np.where(xyz > d ** 3, np.cbrt(xyz), xyz / (3 * d * d) + 4 / 29)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def _delta_e_lab(lab1, lab2):
    """CIEDE2000 mit kL = kC = kH = 1, Hue in Grad."""
    l1, a1, b1 = lab1
    l2, a2, b2 = lab2

    def faktor(c):
        return math.sqrt(c ** 7 / (c ** 7 + 25 ** 7))

    def cos(w):
        return math.cos(math.radians(w))

    def sin(w):
        return math.sin(math.radians(w))

    g = .5 * (1 - faktor((math.hypot(a1, b1) + math.hypot(a2, b2)) / 2))
    a1, a2 = a1 * (1 + g), a2 * (1 + g)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1 = math.degrees(math.atan2(b1, a1)) % 360 if c1 else 0
    h2 = math.degrees(math.atan2(b2, a2)) % 360 if c2 else 0
    dh, h = h2 - h1, (h1 + h2) / 2
    if c1 * c2 == 0:
        dh, h = 0, h1 + h2
    elif abs(dh) > 180 + 1e-12:
        dh -= math.copysign(360, dh)
        h += 180 if h < 180 else -180
    l, c = (l1 + l2) / 2, (c1 + c2) / 2
    t = (1 - .17 * cos(h - 30) + .24 * cos(2 * h)
         + .32 * cos(3 * h + 6) - .20 * cos(4 * h - 63))
    sl = 1 + .015 * (l - 50) ** 2 / math.sqrt(20 + (l - 50) ** 2)
    dl = (l2 - l1) / sl
    dc = (c2 - c1) / (1 + .045 * c)
    dH = 2 * math.sqrt(c1 * c2) * sin(dh / 2) / (1 + .015 * c * t)
    rt = -2 * faktor(c) * sin(60 * math.exp(-((h - 275) / 25) ** 2))
    return math.sqrt(dl ** 2 + dc ** 2 + dH ** 2 + rt * dc * dH)


def delta_e(farbe1, farbe2):
    """CIEDE2000-Farbabstand zweier sRGB-Hexwerte (#RRGGBB)."""
    return _delta_e_lab(_lab(farbe1), _lab(farbe2))


@dataclass(frozen=True)
class _Oeffnung:
    x: int
    y: int
    b: int
    h: int
    bogen: bool

    @property
    def mitte(self):
        return self.y + self.h / 2

    def feld(self, rand=0):
        return (slice(max(0, self.y - rand), self.y + self.h + rand),
                slice(max(0, self.x - rand), self.x + self.b + rand))


def _oeffnungen(hell, ok, p):
    """Lokaler Helligkeitsvergleich. Kleine Sprossen schließen, breite
    Pfeiler erhalten. Maskenlöcher dürfen niemals die Fensterkante bilden.
    p ist nur bei bekannter Skala ein Maßstab, sonst eine Filtergröße.
    """
    s = max(2, round(.18 * p))
    masse = ndi.uniform_filter(ok.astype('f'), s)
    mittel = ndi.uniform_filter(hell, s) / np.maximum(masse, .5)
    # Der morphologische Schluss überbrückt dunkle Fenster, nicht aber
    # ganze verschattete Wandhälften. Breite Verschattungen bleiben lokal.
    umfeld = ndi.grey_closing(mittel, size=(round(3.2 * p), round(3.7 * p)))
    dunkel = ok & ((umfeld - hell) > np.maximum(18., .24 * umfeld))
    kern = max(3, 2 * int(.04 * p) + 1)
    spalt = 2 * int(.085 * p) + 1
    form = ndi.grey_opening(dunkel, size=(kern, kern))
    form = ndi.grey_closing(form, size=(spalt, spalt)) & ok
    # Am Boden darf der Rahmen die Bildgrenze berühren.
    marken, anzahl = ndi.label(form)
    if anzahl > 5000:
        # Körnige Bilder: kleine Komponenten vor Erzeugung der Python-
        # Rechtecke entfernen, um die Speichernutzung zu begrenzen.
        behalten = np.bincount(marken.ravel()) >= max(14, .05 * p**2)
        behalten[0] = False
        marken = np.cumsum(behalten, dtype=np.int32)[marken] * behalten[marken]
    fenster, unten = [], []
    wand = ok.copy()
    for sy, sx in ndi.find_objects(marken):
        x, y = sx.start, sy.start
        b, h = sx.stop - x, sy.stop - y
        if b < max(5, .28 * p) or h < max(7, .48 * p):
            continue
        ausschnitt = dunkel[sy, sx]
        if ausschnitt.mean() < .44:
            continue
        wand[sy, sx] = False
        if (x == 0 or y == 0 or sx.stop == hell.shape[1] or
                not ok[y-1:sy.stop+1, x-1:sx.stop+1].all()):
            continue
        # Rundbogen = oben erst schmal, darunter dicht und breiter.
        profil = ausschnitt.mean(axis=1)
        bogen = (profil[:max(1, h//10)].mean() < .76 and
                 profil[h//3:2*h//3].mean() > .83)
        teil = _Oeffnung(x, y, b, h, bool(bogen))
        abstand = hell.shape[0] - sy.stop
        if abstand < .32 * p and h > 1.25 * p and .22 < b/h < 4:
            unten.append(teil)
        elif (.25 < b/h < 2.35 and b < 3.8 * p and h < 4.1 * p
              and abstand >= .18 * p):
            fenster.append(teil)
    return fenster, unten, wand


def _lamellen(hell, fenster):
    """Mit der Öffnung verbundene dunkle Läden vom Fenster abtrennen.

    Identische wiederholte waagrechte Kanten müssen links und rechts
    über eine zusammenhängende Breite auftreten und in der Mitte fehlen.
    """
    trennungen = {}
    for f in fenster:
        if f.b < 18 or f.h < 18:
            continue
        d = np.diff(hell[f.feld()], axis=0)
        spiegel = d[:, ::-1]
        paar = (abs(d) > 12) & (abs(spiegel) > 12) & (d * spiegel > 0)
        stark = paar.sum(0) >= max(5, .12 * f.h)
        n = f.b // 2
        if stark[:n//3].mean() < .72 or stark[2*n//3:n].mean() > .15:
            continue
        rand = np.flatnonzero(stark[:2*n//3])[-1] + 1
        if rand >= .16 * f.b and stark[:rand].mean() > .8:
            trennungen[f] = _Oeffnung(f.x+rand, f.y, f.b-2*rand, f.h, f.bogen)
    if len(trennungen) < 2:
        return fenster
    return [trennungen.get(f, f) for f in fenster]


def _reihen(fenster):
    """Robuste Dimensionsgruppe und horizontale Reihen, ohne fehlende zu erfinden."""
    if not fenster:
        return []
    b = np.median([f.b for f in fenster])
    h = np.median([f.h for f in fenster])
    reihen = []
    for f in sorted(fenster, key=lambda a: a.mitte):
        if not (.58 <= f.b/b <= 1.65 and .65 <= f.h/h <= 1.55):
            continue
        if not reihen or f.mitte - reihen[-1][0].mitte > .28 * h:
            reihen.append([])
        reihen[-1].append(f)
    # Einzelne verirrte Komponenten zwischen vollen Reihen entfernen.
    if sum(len(r) >= 2 for r in reihen) >= 2:
        reihen = [r for r in reihen if len(r) >= 2]
    return [sorted(r, key=lambda f: f.x) for r in reihen]


def _wandfarbe(rgb, wand, grau):
    """Robuster heller Modus der vorherrschenden Wandchromatizität.
    Eine 18%-Graukarte im selben Licht erlaubt eine lineare Kanalkorrektur.
    Absolute Albedo und Licht sind aus einem unkalibrierten Bild nicht trennbar.
    """
    f = rgb[wand]
    f = f[::max(1, len(f) // 50000)]
    f = f[(f.min(axis=1) > 7) & (f.max(axis=1) < 251)]
    if len(f) < 80:
        return None, 0
    lin = _linear(f)
    chroma = lin / lin.sum(axis=1, keepdims=True)
    distanz = np.linalg.norm(chroma - np.median(chroma, axis=0), axis=1)
    gleich = distanz < .065
    if gleich.mean() < .4:
        return None, 0
    lin = lin[gleich]
    licht = lin.mean(axis=1)
    q = np.percentile(licht, 75)
    # Nur eine hinreichend große Gruppe verwenden, keine Glanzlichter.
    gruppe = (licht >= .82 * q) & (licht <= 1.20 * q)
    if gruppe.mean() < .2:
        return None, 0
    farbe = np.median(lin[gruppe], axis=0)
    if grau is not None:
        farbe *= .18 / _linear(grau)
        if farbe.max() > 1.03:
            return None, 0
    srgb = np.where(farbe < .0031308, 12.92 * farbe,
                    1.055 * farbe ** (1 / 2.4) - .055)
    wert = '#' + bytes(np.rint(np.clip(srgb, 0, 1) * 255).astype('u1')).hex().upper()
    return wert, (.93 if grau is not None else .52) * math.sqrt(gleich.mean() * gruppe.mean())


def _textur(hell, wand, farbe, p):
    """Nur sichtbare Oberflächenhinweise. Keine Aussage über die Tragwand."""
    if p is None or p < 35 or wand.mean() < .35:
        return None, 0
    paar = wand[1:] & wand[:-1]
    d = np.diff(hell, axis=0)
    kanten = (abs(d) > 12) & paar
    # Eine Fuge hat zwei Gegenkanten. Immer die ansteigende zählen,
    # sonst springt die erkannte Position bei wechselndem Verband.
    anteil = ((d > 12) & paar).sum(1) / np.maximum(1, paar.sum(1))
    linien = find_peaks(anteil * (paar.mean(1) > .3), height=.38,
                        distance=max(2, .055 * p))[0]
    if len(linien) >= 7:
        d = np.diff(linien) / p
        schicht = float(np.median(d))
        quer = (abs(np.diff(hell, axis=1)) > 12) & wand[:, 1:] & wand[:, :-1]
        if np.mean(abs(d/schicht - 1) < .20) > .7 and quer.mean() > .012:
            if .055 <= schicht <= .135:
                return 'brick', .54
            if .16 <= schicht <= .55:
                return 'stone', .38
    if farbe and paar.any() and np.mean(kanten[paar]) < .02 and np.std(hell[wand]) < 10:
        return 'plaster', .25  # Auch gestrichener Beton kann so aussehen.
    return None, 0


def _merkmale(hell, ok, fenster, unten, p):
    """Positive Hinweise. Fehlende Evidenz ist kein negatives Etikett."""
    if sum(f.bogen for f in unten) >= 2:
        yield 'erdgeschoss', 'Bogengang', .65
    elif unten:
        t = max(unten, key=lambda f: f.b)
        feld = hell[t.feld()]
        if t.b/t.h > 1.22 and np.std(feld) > 17:
            yield 'erdgeschoss', 'Laden', .42
        elif t.b/t.h > .85 and np.std(feld) < 14:
            yield 'erdgeschoss', 'Tor', .41
        elif .27 < t.b/t.h < .65:
            yield 'erdgeschoss', 'Tür', .58

    # Lange gleichgerichtete Kanten am Kopf und am Fuß der ganzen Wand.
    paar = ok[:-1] & ok[1:]
    d = np.diff(hell, axis=0)
    profil = np.maximum(((d > 18) & paar).mean(1), ((d < -18) & paar).mean(1))
    rand = max(2, min(len(profil) // 5, round(1.2 * p)))
    # Sich über die ganze Front wiederholende Fugen sind kein Randband.
    selten = (profil[rand:-rand] > .63).sum() < len(profil[rand:-rand]) / (.5 * p)
    if selten and profil[:rand].max() > .63:
        yield 'gesims', True, .48
    if selten and profil[-rand:].max() > .63:
        yield 'sockel', True, .46

    laeden = balkone = 0
    for f in fenster:
        x, y, b, h = f.x, f.y, f.b, f.h
        r = max(2, round(.38 * b))
        if x < r or x+b+r > hell.shape[1] or not ok[f.feld(r)].all():
            continue
        links = hell[y:y+h, x-r:x].mean(1)
        rechts = hell[y:y+h, x+b:x+b+r].mean(1)
        # Beidseitige gleichlaufende Kanten der Lamellen.
        a, c = np.diff(links), np.diff(rechts)
        if ((abs(a) > 12) & (abs(c) > 12) & (a*c > 0)).sum() >= 5:
            laeden += 1
        # Geländer mit wiederholten senkrechten Streben über breiter Platte.
        band = hell[y+2*h//3:y+h+r, x-r:x+b+r]
        if len(band) > 5:
            kanten = abs(np.diff(band, axis=1)) > 24
            streben = (kanten.mean(0) > .44).sum()
            platte = (abs(np.diff(band, axis=0)) > 20).mean(1).max()
            if streben >= 8 and platte > .72:
                balkone += 1
    if laeden >= 2:
        yield 'laeden', True, .55
    if balkone >= 2:
        yield 'balkone', True, .55


def _tiefenstatus(tiefe, fenster, wand):
    """Fenster gegenüber einem lokalen Ring der umgebenden Wand zurückgesetzt?"""
    if tiefe is None:
        return 'unbekannt'
    d = []
    for f in fenster:
        feld = f.feld(max(2, round(.18 * f.b)))
        rahmen = tiefe[feld][wand[feld]]
        innen = tiefe[f.feld()]
        if (len(rahmen) > f.h and np.isfinite(rahmen).mean() > .6 and
                np.isfinite(innen).mean() > .65):
            d.append(np.nanmedian(innen) - np.nanmedian(rahmen))
    if len(d) >= max(2, .8 * len(fenster)):
        if np.mean(np.abs(d) < .02) >= .85:
            return 'flach'
        if np.mean(np.asarray(d) > .06) >= .8:
            return 'tief'
    return 'unbekannt'


def _mitte(werte):
    """Median und Stabilität. Auch einzelne grobe Fehler senken die Evidenz."""
    x = np.asarray(werte, float)
    m = float(np.median(x))
    if m <= 0:
        return m, 0.
    abweichung = np.mean(np.minimum(abs(x/m - 1), .5))
    return m, math.exp(-4 * abweichung) * min(1., .50 + .13 * len(x))


def _rhythmus(hell, ok, p, quer):
    """Wiederkehrende Kanten gleicher Richtung, unabhängig von Glashelligkeit.

    Die Wellenlänge ist der Abstand korrespondierender Pfosten bzw. Stürze.
    In der Gegenrichtung gehört die erste starke Gegenkante mutmaßlich
    zum selben Fenster. Balkone, Fugen und Pfeiler können dasselbe Signal
    liefern. Deshalb nur als schwaches Indiz aus mindestens zwei Streifen.
    """
    if not quer:
        hell, ok = hell.T, ok.T
    h, w = hell.shape
    lo = round((1.3 if quer else 2.45) * p)
    hi = min(round((5.6 if quer else 5.2) * p), int(w*.52))
    if hi <= lo:
        return None
    rand = max(2, round(.14*p))
    gut = ndi.minimum_filter(ok, 2*rand+1, mode="constant")
    if gut.mean() < .32:
        return None
    geglaettet = ndi.gaussian_filter(hell, (.13*p, .045*p), truncate=2)
    dx = np.gradient(geglaettet, axis=1)
    dx = np.where(gut, dx, 0)
    staerke = np.sqrt(np.mean(dx**2))
    if staerke < 1:
        return None
    dx = np.clip(dx, -4*staerke, 4*staerke)
    # Summierte lineare Autokorrelation per FFT. Paarweise gültige
    # Energien vermeiden künstliche Peaks an Maskengrenzen.
    def korrelation(a, b):
        return np.fft.irfft(np.conj(a)*b, n=2*w, axis=1)[:, :hi+1]

    def spektrum(a):
        return np.fft.rfft(a, n=2*w, axis=1)

    m, e, f = map(spektrum, (gut.astype(float), dx*dx, dx))
    zaehler = korrelation(f, f)
    links, rechts = korrelation(e, m), korrelation(m, e)
    def norm(a, b, c):
        return a.sum(0)/np.maximum(1., np.sqrt(np.maximum(0., b.sum(0)*c.sum(0))))
    signal = norm(zaehler, links, rechts)
    gipfel = find_peaks(signal, prominence=.05)[0]
    kandidaten = [j for j in gipfel if j >= lo and signal[j] >= .15]
    if not kandidaten:
        return None
    lag = max(kandidaten, key=lambda j: signal[j])
    # Die Grundperiode wählen, falls ihr Vielfaches ähnlich stark ist.
    lag = next(j for j in kandidaten if signal[j] >= .8*signal[lag])
    streifen = 0
    for ids in np.array_split(np.arange(h), 5):
        if (links[ids, lag].sum() < .04 * links[:, lag].sum()
                or rechts[ids, lag].sum() < .04 * rechts[:, lag].sum()):
            continue
        r = norm(zaehler[ids], links[ids], rechts[ids])
        if max(r[max(lo, lag-3):lag+4], default=0) >= .16:
            streifen += 1
    if streifen < 2:
        return None
    a = round((.55 if quer else .92)*p)
    b = min(round((2.35 if quer else 3.1)*p), int(.8*lag))
    # d und Periode−d sind im Korrelationssignal vertauschbar. Die
    # gerichteten Dunkel-Hell-Paare lösen diese Symmetrie nur manchmal.
    mass = None
    if a+2 < b:
        negativ = np.maximum(0, -dx)
        positiv = np.maximum(0, dx)
        n, v = spektrum(negativ), spektrum(positiv)
        paar = korrelation(n, v).sum(0)
        umkehr = korrelation(v, n).sum(0)
        klar = (paar-umkehr)/np.maximum(paar+umkehr, 1)
        j = a + int(np.argmax(paar[a:b]))
        if (a < j < b-1 and klar[j] > .16 and signal[j] < -.06
                and paar[j] > np.median(paar[a:b])*1.45):
            mass = float(j/p)
    return float(lag/p), mass, float(min(.58, .25+.48*signal[lag]))


def _periodenprobe(hell, ok, p, werte, sicherheit, gruende, sicht):
    """Ergänzt nur fehlende Felder. Keine Hochstufung zur sicheren Front."""
    def ergaenze(k, wert, q):
        if wert is not None and werte[k] is None:
            werte[k] = round(wert, 4)
            sicherheit[k] = round(q*sicht, 3)
            if "Schätzung aus Kantenperioden" not in gruende:
                gruende.append("Schätzung aus Kantenperioden")

    x = _rhythmus(hell, ok, p, True)
    y = _rhythmus(hell, ok, p, False)
    if x:
        ergaenze("achse_m", x[0], x[2])
        ergaenze("fenster_b_m", x[1], .75*x[2])
    if y:
        ergaenze("og_m", y[0], y[2])
        ergaenze("fenster_h_m", y[1], .75*y[2])
        # Hypothese: genau ein EG mit abweichender Höhe. Verwerfen, wenn
        # schon mehr als ein Regelgeschoss in den verdeckten Sockel passt.
        hoehe = len(ok)/p
        zeilen = np.flatnonzero(ok.mean(axis=1) > .45)
        n = round(hoehe/y[0] - .15)
        eg = hoehe-(n-1)*y[0]
        if (x and len(zeilen) and n >= 3 and zeilen[0] < .25*y[0]*p
                and len(ok)-zeilen[-1] < y[0]*p and .9*y[0] <= eg <= 1.42*y[0]):
            ergaenze("geschosse", n, .7*y[2])
            if werte["geschosse"] == n:
                ergaenze("eg_m", eg, .55*y[2])


def messen(rgb, gueltig, px_pro_m=None, *, referenz_px_pro_m=None,
           graukarte=None, tiefe_m=None):
    """RGB uint8 H×B×3, bool H×B (True = verwendbar), quadratische Pixel.

    Ohne Pixel/m keine metrischen Ausgaben. referenz_px_pro_m muss aus
    einer zweiten unabhängigen Messung kommen. graukarte ist ein sRGB-
    Tripel (0–255) einer 18%-Graukarte im gleichen Licht. tiefe_m ist
    optional eine H×B-Karte von Abständen relativ zur Wandebene (weiter
    weg = positiver, fehlend = NaN). Alle diese Angaben betreffen nur
    die Beobachtung und dürfen nicht aus den Prüflabels stammen.

    'sicher' bezieht sich auf die Kernmessungen der Prüfung. Ohne
    unabhängigen Maßstab, Tiefennachweis und Graureferenz bleibt sie
    False. Schätzungen zu Ornamenten bleiben eigenständig gekennzeichnet.
    """
    rgb, ok = np.asarray(rgb), np.asarray(gueltig)
    if (rgb.ndim != 3 or rgb.shape[2] != 3 or rgb.dtype != np.uint8
            or ok.shape != rgb.shape[:2] or ok.dtype != np.bool_):
        raise ValueError("RGB uint8 und gleich große boolesche Maske erwartet")
    h, b = ok.shape
    for skala in (px_pro_m, referenz_px_pro_m):
        if skala is not None and (not math.isfinite(skala) or skala <= 0):
            raise ValueError("Pixel/m müssen positiv und endlich sein")
    if graukarte is not None:
        grau = np.asarray(graukarte, float)
        if grau.shape != (3,) or not np.all((grau > 8) & (grau < 248)):
            raise ValueError("Drei unbeschnittene sRGB-Kanäle der Graukarte erwartet")
    if tiefe_m is not None:
        tiefe_m = np.asarray(tiefe_m, float)
        if tiefe_m.shape != ok.shape or np.isinf(tiefe_m[ok]).any():
            raise ValueError("Tiefenkarte muss zur Maske passen, fehlende Werte als NaN")

    werte = dict.fromkeys(_FELDER)
    sicherheit = dict.fromkeys(_FELDER, 0.)
    gruende = []
    ausgabe = dict(werte=werte, sicherheit=sicherheit, sicher=False, gruende=gruende)

    def setze(feld, wert, evidenz):
        if wert is not None and evidenz > 0:
            werte[feld] = round(float(wert), 4) if isinstance(wert, (float, np.floating)) else wert
            sicherheit[feld] = round(float(evidenz * sicht), 3)

    if min(h, b) < 30 or (px_pro_m is not None and not 8 <= px_pro_m <= h):
        gruende.append('Auflösung zu gering')
        return ausgabe
    sicht = float(ok.mean())
    if sicht < .60:
        gruende.append('zu viel verdeckt')
        return ausgabe
    hell = rgb @ np.array([.2126, .7152, .0722], dtype='f')
    hell[~ok] = 0
    l = hell[ok]
    if np.percentile(l, 90) < 55 or np.median(l) < 26:
        gruende.append('Nacht oder Schatten ohne Zeichnung')
        return ausgabe
    if np.mean(l > 249) > .28 or np.mean((l > 245) | (l < 10)) > .45:
        gruende.append('Gegenlicht oder abgeschnittene Tonwerte')
        return ausgabe

    skala = px_pro_m
    if px_pro_m is None:
        gruende.append('Maßstab fehlt')
    elif referenz_px_pro_m is None:
        gruende.append('Maßstab nicht unabhängig bestätigt')
    elif abs(px_pro_m / referenz_px_pro_m - 1) > .05:
        skala = None
        gruende.append('Maßstab widersprüchlich')
    if graukarte is None:
        gruende.append('Wandfarbe ohne Graureferenz')
    p = min(px_pro_m or max(8., min(h, b) / 10.), max(h, b))
    kandidaten, unten, wand = _oeffnungen(hell, ok, p)
    reihen = _reihen(_lamellen(hell, kandidaten))
    fenster = [f for r in reihen for f in r]
    farbe, q = _wandfarbe(rgb, wand, graukarte)
    setze('wandfarbe', farbe, q)
    setze('wandstoff', *_textur(hell, wand, farbe, skala))
    for feld, wert, q in _merkmale(hell, ok, fenster, unten, p):
        setze(feld, wert, q)
    if len(fenster) < 2:
        gruende.append('keine wiederholte Fensterform')
        if skala and tiefe_m is None:
            _periodenprobe(hell, ok, skala, werte, sicherheit, gruende, sicht)
        return ausgabe
    status = _tiefenstatus(tiefe_m, fenster, wand)
    if status == 'flach':
        gruende.append('Öffnungen liegen in der Wandebene, möglicherweise aufgemalt')
        return ausgabe
    if status != 'tief':
        gruende.append('keine unabhängige Bestätigung der Fenstertiefe')
    basis = .96 if status == 'tief' else .74
    metrik = basis if referenz_px_pro_m is not None else .85 * basis
    fb, qb = _mitte([f.b for f in fenster])
    fh, qh = _mitte([f.h for f in fenster])
    if skala is not None:
        setze('fenster_b_m', fb / skala, qb * metrik)
        setze('fenster_h_m', fh / skala, qh * metrik)
        dx = [d for r in reihen for d in np.diff([f.x + f.b/2 for f in r])]
        if dx:
            achse, qa = _mitte(dx)
            if achse > 1.06 * fb:
                setze('achse_m', achse / skala, qa * metrik)

    # Nur die Rechtecke der beobachteten Fenster. Keine Türen, Torbögen
    # oder Schaufenster. Bei größeren Löchern ist die Bezugsfläche unklar.
    if sicht >= .9:
        anteil = sum(f.b * f.h for f in fenster) / (h * b)
        setze('fensteranteil', anteil, .85 * min(qb, qh) * basis)

    y = [float(np.median([f.mitte for f in r])) for r in reihen]
    eg_extra = bool(unten) and y[-1] + .25 * fh < min(f.y for f in unten)
    n = len(y) + int(eg_extra)
    og = y if eg_extra else y[:-1]
    # OG-Abstände messen. Der Abstand zur untersten Reihe darf abweichen.
    abstand, qa = _mitte(np.diff(og)) if len(og) > 1 else (h/n, .56)
    rest = h - y[-1]
    plausibel = (y[0] < .95 * abstand and rest < (2.35 if eg_extra else 1.1) * abstand
                 and (not skala or 1.9 <= h / (n * skala) <= 6.5)
                 and (len(og) < 3 or qa > .43)
                 and np.mean(ok.mean(axis=1) < .25) < .05)
    if plausibel:
        setze('geschosse', n, basis * min(qh, .9 if n >= 2 else .55))
        if skala is not None:
            # Gesamthöhe bis Traufe schließt Gesims/Decken ein. Ohne zwei
            # OG-Reihen nur Fenster-Mittellinie als grobe Geschossgrenze.
            if n == 1:
                setze('eg_m', h / skala, metrik * .7)
            elif len(og) >= 2 or not eg_extra:
                if len(og) < 2:
                    abstand = (y[-2] + y[-1]) / 2
                eg = h - (n - 1) * abstand
                if 1.8 <= eg / skala <= 7.5 and 1.8 <= abstand / skala <= 6.5:
                    setze('og_m', abstand / skala, qa * metrik)
                    setze('eg_m', eg / skala, qa * metrik * .75)
    else:
        gruende.append('Geschossfolge nicht eindeutig')
    if skala and tiefe_m is None and (werte['geschosse'] is None or werte['achse_m'] is None):
        _periodenprobe(hell, ok, skala, werte, sicherheit, gruende, sicht)
    kern = ('geschosse', 'fenster_b_m', 'fenster_h_m', 'achse_m', 'wandfarbe')
    if (min(sicherheit[k] for k in kern) < .76 or sicht < .92
            or len(reihen) < 2 or len(fenster) < .75 * len(kandidaten)):
        gruende.append('Kernmessungen zu schwach oder unvollständig')
    ausgabe['sicher'] = not gruende
    return ausgabe

# Stapelverarbeitung. Keine Fotodateien, keine EXIF- oder Freitextausgabe.
from collections import defaultdict
from pathlib import Path
import hashlib
import io
import json
import urllib.request

from PIL import Image

import ausrichten as lage
import baukasten as bk
import entzerren as ebene


def _quelle(f):
    if not bk.zulaessig(f["quelle"], f["lizenz"]):
        raise ValueError("Quelle oder Lizenz nicht freigegeben")
    if not re.fullmatch("[0-9a-f]{64}", f["sha256"]):
        raise ValueError("Prüfsumme fehlt")


class _Direkt(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # IGN verteilt über einen Objektspeicher. Ausschließlich genau
        # das HD-Objekt derselben UUID zulassen, keine weiteren Sprünge.
        m = re.fullmatch(r"https://panoramax\.ign\.fr/api/pictures/"
                         r"([0-9a-f]{8})(-[0-9a-f]{4}){3}-[0-9a-f]{12}/hd\.jpg", req.full_url)
        if m:
            ident = req.full_url.split("/")[-2]
            pfad = "/".join(ident[i:i+2] for i in range(0, 8, 2)) + "/" + ident[9:]
            speicher = "https://panoramax-storage-public-fast.s3.gra.perf.cloud.ovh.net"
            if newurl == f"{speicher}/main-pictures/{pfad}.jpg":
                return super().redirect_request(req, fp, code, msg, headers, newurl)
        raise ValueError("Kein Wechsel der Bildquelle")


def abrufen(url):
    """Genau ein laufender Abruf. Kein Ausweichen bei Sperre oder Fehler."""
    req = urllib.request.Request(url, headers={
        "User-Agent": "Albumist-Research/1.0 (https://github.com/fuxinger/Albumist-Research; research)"})
    with urllib.request.build_opener(_Direkt()).open(req, timeout=60) as antwort:
        # Auch generisches octet-stream. Zusätzlich prüft _dekodieren
        # vor dem Öffnen alle Bytes und lässt ausschließlich JPEG zu.
        if antwort.headers.get_content_type() not in {
                "image/jpeg", "application/octet-stream", "binary/octet-stream"}:
            raise ValueError("JPEG erwartet")
        daten = antwort.read(64 * 1024**2 + 1)
        if not daten.startswith(b"\xff\xd8\xff"):
            raise ValueError("JPEG-Kennung fehlt")
        return daten


def _dekodieren(f, abruf):
    _quelle(f)
    b = abruf(f["quelle"])
    if len(b) > 64 * 1024**2 or hashlib.sha256(b).hexdigest() != f["sha256"]:
        raise ValueError("Größenlimit oder andere Bildbytes")
    with Image.open(io.BytesIO(b), formats=["JPEG"]) as bild:
        w, h = bild.size
        if w*h > 120_000_000:
            raise ValueError("Eingabebild zu groß")
        if "start" in f:
            if w != 2*h:
                raise ValueError("Kein 2:1-Panorama")
            # Das Original bleibt die Prüfsummenbasis. Kleinere Arbeitskopie im RAM.
            if w > 4096:
                bild.draft("RGB", (4096, 2048))
                bild = bild.resize((4096, 2048), Image.Resampling.LANCZOS)
        return np.asarray(bild.convert("RGB"))


def sichtband(ok, maske):
    """Die im Handprotokoll geprüften Randbereiche in Wandkoordinaten sperren."""
    if not isinstance(maske, str) or not re.fullmatch(r"(?:[blro][0-9]{1,2})+", maske):
        raise ValueError("Sichtprüfung fehlt")
    h, w = ok.shape
    frei = ok.copy()
    for seite, prozent in re.findall(r"([blro])([0-9]{1,2})", maske):
        n = math.ceil((h if seite in "bo" else w)*int(prozent)/100)
        if seite == "b":
            frei[h-n:] = False
        elif seite == "o":
            frei[:n] = False
        elif seite == "l":
            frei[:, :n] = False
        else:
            frei[:, w-n:] = False
    return frei


def _leer(grund):
    return dict(werte={}, sicherheit={}, sicher=False, gruende=[grund], verworfen=True)


def _front(bild, ok, haeuser, pose, f, r, *, diagnose):
    try:
        index = f["umfeld"].index(r["haus"])
        p = dict(pose)
        if diagnose:
            # Separate Kontrolle der Extraktion bei nominaler Kataloglage.
            p["z"] = haeuser[index]["boden"] + 2.4
        rgb, gueltig, ppm = ebene.panorama(
            bild, haeuser, p, index, r["kante"], gueltig=ok, ppm=32)
        frei = sichtband(gueltig, r.get("maske_prozent"))
        m = messen(rgb, frei, ppm)
        m["sichtbar"] = round(float(frei.mean()), 4)
        if diagnose:
            m["sicher"] = False
            m["nicht_lernen"] = True
        return m
    except ValueError as fehler:
        return _leer(str(fehler))


def _normal(bild, r):
    try:
        ok = ebene.ausblenden(bild, r.get("polygone"))
        if r.get("breite_m") is None:
            ebene.fluchtlinien(bild, r["ecken"], ok)
            return _leer("Fluchtlinien belegt, metrische Referenz fehlt")
        rgb, frei, ppm = ebene.foto(
            bild, r["ecken"], r["breite_m"], r.get("hoehe_m"), gueltig=ok,
            kontrollmass=r.get("kontrollmass"), kamera=r.get("kamera"), ppm=32)
        return messen(rgb, frei, ppm, referenz_px_pro_m=ppm if r.get("kontrollmass") else None)
    except ValueError as fehler:
        return _leer(str(fehler))


def auswerten(f, fronten, karte, abruf=abrufen):
    """Ein Foto, mehrere Wände. Kein Zugriff auf Handwerte oder Ortsklasse."""
    bild = _dekodieren(f, abruf)
    if "start" not in f:
        return dict(normal=True, messungen={r["id"]: _normal(bild, r) for r in fronten})
    haeuser = []
    for i in f["umfeld"]:
        _, boden, dach, ring, _ = karte["haeuser"][str(i)]
        haeuser.append(dict(ring=ring, boden=boden, dach=dach))
    ok = ebene.ausblenden(bild, f.get("polygone", []))
    ergebnis = dict(messungen={}, diagnose={})
    try:
        pose = lage.ausrichten(bild, haeuser, f["start"], gueltig=ok)
        ergebnis["pose"] = pose
    except ValueError as fehler:
        pose = None
        ergebnis["ablehnung"] = str(fehler)
    for r in fronten:
        ident = r["id"]
        ergebnis["messungen"][ident] = (
            _front(bild, ok, haeuser, pose, f, r, diagnose=False)
            if pose else _leer(ergebnis["ablehnung"]))
        ergebnis["diagnose"][ident] = _front(
            bild, ok, haeuser, f["start"], f, r, diagnose=True)
    return ergebnis


def trennen(d):
    """Prüfung vor dem ersten Download, auch für spätere Erweiterungen."""
    gruppen, gesehen = defaultdict(list), set()
    rollen = {}
    for r in d["fronten"]:
        f = d["fotos"][r["foto"]]
        _quelle(f)
        ort = bk._schluessel(r["ort"])
        if not ort or r["ort"] != f["ort"] or r["rolle"] not in ("pilot", "test"):
            raise ValueError("Ort oder Rolle inkonsistent")
        for key in ("ort:"+ort, "foto:"+f["sha256"], "url:"+f["quelle"]):
            if rollen.setdefault(key, r["rolle"]) != r["rolle"]:
                raise ValueError("Leck zwischen Pilot- und Prüfmenge")
        if not r["id"] or r["id"] in gesehen:
            raise ValueError("Doppelte oder leere Frontkennung")
        gesehen.add(r["id"])
        gruppen[r["foto"]].append({k: v for k, v in r.items() if k not in
                                   ("hand", "ort", "bauweise", "gegend", "alter")})
    return gruppen


def stapel(liste, ziel, *, abruf=abrufen, nur_pilot=False):
    """Atomarer Prüfpunkt pro Bild, gebunden an Daten und Rechenstand."""
    d = bk.lesen(liste)
    gruppen = trennen(d)
    ziel = Path(ziel)
    ziel.mkdir(exist_ok=True, parents=True)
    version = hashlib.sha256()
    for datei in (liste, __file__, lage.__file__, ebene.__file__, bk.__file__):
        version.update(Path(datei).read_bytes())
    version.update((np.__version__ + Image.__version__ + __import__("scipy").__version__).encode())
    lauf = version.hexdigest()
    daten = {}
    for rolle in ("pilot", "test"):
        if rolle == "test" and nur_pilot:
            break
        for key, gruppe in gruppen.items():
            if gruppe[0]["rolle"] != rolle:
                continue
            f = d["fotos"][key]
            pfad = ziel / (bk._hash([lauf, key]) + ".json")
            if pfad.exists():
                result = bk.lesen(pfad)
            else:
                result = auswerten(f, gruppe, d["geometrie"].get(f.get("gebiet")), abruf)
                bk._schreiben(pfad, result)
            daten[key] = result
            print(rolle, key, result.get("ablehnung", "bearbeitet"), flush=True)
    out = dict(liste_sha256=hashlib.sha256(Path(liste).read_bytes()).hexdigest(),
               rechenstand=lauf, fotos=daten)
    bk._schreiben(ziel / ("pilot.json" if nur_pilot else "lauf.json"), out)
    return out


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Hausfronten aus freigegebenen Einzelbildern")
    parser.add_argument("liste", type=Path)
    parser.add_argument("--ziel", type=Path, default=Path("stand"))
    parser.add_argument("--nur-pilot", action="store_true")
    args = parser.parse_args()
    stapel(args.liste, args.ziel, nur_pilot=args.nur_pilot)

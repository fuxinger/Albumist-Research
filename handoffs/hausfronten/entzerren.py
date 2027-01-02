"""Entzerrung ausschließlich im Speicher. Keine Inpainting- oder Exportfunktion.

Eingabe RGB uint8 und geprüfte Sichtmaske (True = verwendbar). Rückgabe
(RGB uint8, Sichtmaske bool, Pixel pro Meter). Nur gültige Pixel auswerten.
Ausschlussmasken vor einer Projektion in den Quellkoordinaten anwenden.
"""

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from ausrichten import bilddaten, dachwinkel, drehung, grundriss, kanten


def ausblenden(rgb, polygone, *, laub=True, sicherheitsrand=2):
    """Erzeugt eine Sichtmaske. Polygone enthalten Pixelpaare [x, y].

    Alle Verdeckungen markieren, auch parkende Fahrzeuge, Personen, Schilder
    und Schirme. Leere Liste = geprüft und frei. Die zusätzliche Blattgrün-
    Regel ersetzt diese Sichtprüfung nicht und kann grünen Putz ausschließen.
    Polygone über die Panoramanaht vorab in zwei Teile aufteilen.
    """
    rgb, _ = bilddaten(rgb)
    h, w = rgb.shape[:2]
    maske = Image.new("1", (w, h))
    draw = ImageDraw.Draw(maske)
    if polygone is None:
        raise ValueError("Sichtprüfung fehlt")
    for ring in polygone:
        p = np.asarray(ring, float)
        if p.ndim != 2 or p.shape[1] != 2 or len(p) < 3 or not np.isfinite(p).all():
            raise ValueError("Ungültiges Ausschlusspolygon")
        draw.polygon([tuple(pt) for pt in np.rint(p).astype(int).tolist()], fill=1)
    gesperrt = np.array(maske, bool)
    if laub:
        for i in range(0, h, 256):
            r, g, b = rgb[i:i+256].astype(np.int16).transpose(2, 0, 1)
            gesperrt[i:i+256] |= (g > r+12) & (g > b+9)
    if not 0 <= sicherheitsrand <= 64:
        raise ValueError("Ungültiger Sicherheitsrand")
    return ~ndi.maximum_filter(gesperrt, 2*int(sicherheitsrand)+1)


def zweitblick(erste, zweite, *, toleranz_m=.04):
    """Zusätzlich abweichende Bildteile zweier Ansichten derselben Wand sperren.

    Beide Eingaben sind Ergebnisse von panorama() oder foto() mit gleichem
    Ausschnitt, Raster und Maßstab. Bewegte Personen, parkende Autos und
    vorspringende Schirme können durch Bewegung oder Parallaxe abweichen.
    Gleichfarbige oder in beiden Bildern ortsfeste Hindernisse bleiben möglich.
    Auch Schatten und tiefe Laibungen können ausfallen. Die Sichtprüfung der
    Einzelbilder bleibt nötig. Keine Ersetzung durch Pixel der anderen Ansicht.
    """
    a, ok = _sicht(*erste[:2])
    b, frei = _sicht(*zweite[:2])
    ppm = erste[2]
    if (a.shape != b.shape or not np.isclose(ppm, zweite[2])
            or not np.isfinite(ppm) or ppm <= 0 or not 0 <= toleranz_m <= .1):
        raise ValueError("Für den Vergleich dasselbe metrische Raster verwenden")
    gemeinsam = ok & frei
    if gemeinsam.mean() < .25:
        raise ValueError("Zu wenig gemeinsame Sicht")
    # Pro Farbkanal ein robuster Helligkeitsausgleich. Nur für den Vergleich.
    sprung = max(1, int(np.sqrt(ok.size/120_000)))
    probe = gemeinsam[::sprung, ::sprung]
    werte = [rgb[::sprung, ::sprung][probe] for rgb in (a, b)]
    if not probe.any():
        raise ValueError("Keine gemeinsamen Farbstichproben")
    gain = (np.median(werte[0], axis=0)+8)/(np.median(werte[1], axis=0)+8)
    if np.max(abs(np.log(gain))) > .5:
        raise ValueError("Ansichten photometrisch zu verschieden")
    # Toleranz für wenige Pixel Restfehler. Für jeden Pixel muss in der
    # zweiten Ansicht eine ähnliche Farbe an derselben Stelle vorkommen.
    r = min(5, round(toleranz_m*ppm))
    treffer = np.zeros_like(ok)
    h, w = ok.shape
    for dy in range(-r, r+1):
        for dx in range(-r, r+1):
            if dx*dx+dy*dy > r*r:
                continue
            x0, x1 = max(0, -dx), min(w, w-dx)
            for i in range(max(0, -dy), min(h, h-dy), 128):
                ende = min(i+128, h, h-dy)
                ziel = np.s_[i:ende, x0:x1]
                quell = np.s_[i+dy:ende+dy, x0+dx:x1+dx]
                diff = a[ziel] - b[quell]*gain
                treffer[ziel] |= frei[quell] & (np.max(abs(diff), axis=2) < 32)
    maske = ndi.minimum_filter(gemeinsam & treffer, 2*r+1)
    if maske.mean() < .18:
        raise ValueError("Ansichten decken sich nicht hinreichend")
    return np.where(maske[:, :, None], a, 0), maske, float(ppm)


def _sicht(rgb, gueltig):
    if gueltig is None:
        raise ValueError("Geprüfte Sichtmaske erforderlich, siehe ausblenden()")
    return bilddaten(rgb, gueltig)


def _raster(breite, hoehe, ppm):
    if not np.all(np.isfinite([breite, hoehe, ppm])) or min(breite, hoehe, ppm) <= 0:
        raise ValueError("Metrische Bezugsmaße und positive Auflösung erforderlich")
    w = round(breite*ppm)
    h = round(hoehe*ppm)
    if min(w, h) < 16 or w*h > 12_000_000:
        raise ValueError("Unzulässige Rastergröße")
    return h, w


def _abbilden(rgb, ok, ziel, rueckwaerts, rundum=False):
    """Rückwärtsabbildung in Blöcken. Alle vier Quellpixel müssen frei sein."""
    h, w = ziel
    H, W = ok.shape
    bild = np.zeros((h, w, 3), np.uint8)
    maske = np.zeros((h, w), bool)
    for i in range(0, h, 128):
        u, v, sichtbar = rueckwaerts(np.arange(i, min(i+128, h))[:, None]+.5)
        if not (np.isfinite(u).all() and np.isfinite(v).all()):
            raise ValueError("Ungültige Projektion")
        sichtbar = sichtbar & (v >= 0) & (v < H-1)
        if not rundum:
            sichtbar &= (u >= 0) & (u < W-1)
        x = np.floor(u).astype(int) % W
        y = np.clip(np.floor(v).astype(int), 0, H-2)
        rechts = (x+1) % W
        sichtbar &= ok[y, x] & ok[y, rechts] & ok[y+1, x] & ok[y+1, rechts]
        maske[i:i+len(v)] = sichtbar
        for c in range(3):
            werte = ndi.map_coordinates(rgb[..., c], [v, u], order=1, mode="grid-wrap")
            bild[i:i+len(v), :, c] = np.where(sichtbar, werte, 0)
    if maske.mean() < .18:
        raise ValueError("Front fast vollständig verdeckt")
    return bild, maske


def panorama(rgb, haeuser, pose, haus, kante, *, gueltig=None, ppm=64):
    """Eine Außenkante aus einer akzeptierten ausrichten()-Lage abwickeln.

    haus und kante sind nullbasierte Indizes. Die Kante j führt zu j+1.
    Am Hang bleiben die Geschosse horizontal, der Keil unter dem Gelände
    wird gesperrt. Davor liegende Häuser schneiden nur verdeckte Strahlen ab.
    """
    rgb, ok = _sicht(rgb, gueltig)
    H, W = ok.shape
    if W != 2*H:
        raise ValueError("Kein vollständiges 2:1-Panorama")
    if not 0 <= haus < len(haeuser):
        raise ValueError("Haus fehlt")
    p, fuss, dach, orientierung = grundriss(haeuser[haus])
    if not 0 <= kante < len(p):
        raise ValueError("Kante fehlt")
    a, b = kante, (kante+1) % len(p)
    x, y, z = (float(pose[k]) for k in ("x", "y", "z"))
    R = drehung(pose["yaw"], pose.get("pitch", 0.), pose.get("roll", 0.))
    vx, vy = p[b]-p[a]
    quer = vx*(y-p[a, 1]) - vy*(x-p[a, 0])
    if quer*orientierung >= 0:
        raise ValueError("Rückseite der Wand")
    if quer > 0:
        a, b = b, a
    breite = np.hypot(vx, vy)
    hoehe = dach-min(fuss[a], fuss[b])
    h, w = _raster(breite, hoehe, ppm)
    s = (np.arange(w)+.5)/w
    ost, nord = (p[a] - (x, y))[:, None] + (p[b]-p[a])[:, None]*s
    abstand = np.hypot(ost, nord)
    basis = fuss[a]+(fuss[b]-fuss[a])*s
    az = np.degrees(np.arctan2(ost, nord))
    winkel = dachwinkel(kanten(haeuser), (x, y, z), az, davor=abstand)
    genug_frontal = abs(quer)/(breite*abstand) >= .25

    def projizieren(zeilen):
        hoch = dach-zeilen*(hoehe/h)
        rechts, vor, oben = (ost*rx + nord*ry + (hoch-z)*rz for rx, ry, rz in R.T)
        u = (.5+np.arctan2(rechts, vor)/(2*np.pi))*W-.5
        v = (.5-np.arctan2(oben, np.hypot(rechts, vor))/np.pi)*H-.5
        frei = np.degrees(np.arctan2(hoch-z, abstand)) > winkel+.05
        return u, v, frei & genug_frontal & (hoch >= basis)

    return (*_abbilden(rgb, ok, (h, w), projizieren, True), float(ppm))


def _fluchtkante(rgb, ok, a, b):
    """Geradenkonsens im schmalen Suchband um eine grob vorgegebene Kante."""
    laenge = np.linalg.norm(b-a)
    if laenge < 35:
        raise ValueError("Front zu klein für Fluchtlinien")
    tangente = (b-a)/laenge
    normal = np.array([-tangente[1], tangente[0]])
    t = np.linspace(.05, .95, min(200, int(laenge)))
    r = min(40, max(5, round(.035*laenge)))
    d = np.arange(-r-1, r+2)
    u, v = (a[k] + t[:, None]*(b[k]-a[k]) + d*normal[k] for k in range(2))
    farbe = np.stack([ndi.map_coordinates(rgb[..., c], [v, u], order=1,
                                          output=np.float32) for c in range(3)], axis=-1)
    valid = ndi.map_coordinates(ok.view(np.uint8), [v, u], order=1, output=float) >= 1.
    valid = ndi.minimum_filter1d(valid, 5, axis=1)
    kontrast = np.max(np.abs(farbe[:, 2:]-farbe[:, :-2]), axis=-1)
    kontrast *= valid[:, 1:-1]
    # Pro Querprofil nur eine Stimme, unabhängig von der Kantenstärke.
    ix = np.argmax(kontrast, axis=1)
    stimmend = np.max(kontrast, axis=1) >= 16
    if stimmend.mean() < .42:
        raise ValueError("Fluchtkante ohne ausreichenden Beleg")
    abweichung = ix-r
    # Deterministische Suche über die Randversätze beider Enden.
    best, paar = 0, None
    offsets = np.arange(-r, r+1)
    for links in offsets:
        abstand = abs(abweichung - (links + (offsets[:, None]-links)*t))
        stimmen = np.sum(stimmend & (abstand < 1.65), axis=1)
        j = np.argmax(stimmen)
        if stimmen[j] > best:
            best, paar = stimmen[j], (links, offsets[j])
    if best < .45*len(t):
        raise ValueError("Keine gerade Fluchtkante, mögliche Verzeichnung")
    design = np.stack([1-t, t], axis=1)
    for _ in range(3):
        gut = stimmend & (abs(abweichung - design @ paar) < 1.8)
        if gut.mean() < .43 or not (gut[:len(t)//4].any() and gut[-len(t)//4:].any()):
            raise ValueError("Gekrümmte oder nur teilweise belegte Fluchtkante")
        paar = np.linalg.lstsq(design[gut], abweichung[gut], rcond=None)[0]
    return np.cross(np.r_[a+normal*paar[0], 1.], np.r_[b+normal*paar[1], 1.])


def _projektiv(H, punkte):
    q = np.column_stack((punkte, np.ones(len(punkte)))) @ H.T
    if (abs(q[:, 2]) < 1e-10).any() or np.ptp(np.sign(q[:, 2])) > 0:
        raise ValueError("Fluchtlinie in der Front")
    return q[:, :2]/q[:, 2:3]


def fluchtlinien(rgb, ecken, gueltig):
    """Einheitsquadrat → Quellpixel über horizontale und vertikale Fluchtpunkte.

    Jede Fluchtrichtung braucht zwei belegte Außenkanten. Homogene Koordinaten
    lassen auch parallele Kanten (Fluchtpunkt im Unendlichen) zu.
    """
    rgb, ok = _sicht(rgb, gueltig)
    e = np.asarray(ecken, float)
    if e.shape != (4, 2) or not np.isfinite(e).all():
        raise ValueError("Vier Eckpunkte erforderlich")
    d = np.roll(e, -1, 0)-e
    if (np.linalg.det(np.stack([d, np.roll(d, -1, 0)], axis=1)) <= 0).any():
        raise ValueError("Ungültige Eckenreihenfolge")
    o, r, u, l = [_fluchtkante(rgb, ok, a, b) for a, b in zip(e, np.roll(e, -1, 0))]
    vx, vy = np.cross(o, u), np.cross(l, r)
    ursprung, diagonal = np.cross(o, l), np.cross(u, r)
    # H*(1,1,1) ∼ diagonal. Der Ursprung setzt die homogene Skalierung.
    A = np.column_stack((vx, vy, -diagonal))
    if abs(ursprung[2]) < 1e-10 or np.linalg.cond(A) > 1e11:
        raise ValueError("Fluchtrichtungen numerisch entartet")
    ursprung /= ursprung[2]
    sx, sy, _ = np.linalg.solve(A, -ursprung)
    H = np.column_stack((sx*vx, sy*vy, ursprung))
    e_neu = _projektiv(H, np.array([[0, 0], [1, 0], [1, 1], [0, 1]]))
    if np.max(np.linalg.norm(e_neu-e, axis=1)) > .08*np.min(np.linalg.norm(d, axis=1)):
        raise ValueError("Fluchtpunkte widersprechen den Eckpunkten")
    return H


def foto(rgb, ecken, breite, hoehe=None, *, gueltig=None, ppm=64,
         kontrollmass=None, kamera=None):
    """Ein ebenes Rechteck aus einem normalen Foto ohne Richtungsmetadaten.

    Grobe Pixel-Ecken oben links, oben rechts, unten rechts, unten links.
    Breite und Höhe in Metern (z.B. Vermessung). Bei bekannter Kameramatrix
    kamera=(fx, fy, cx, cy) in Pixeln genügt die Breite. Ein Einzelbild allein
    liefert keinen absoluten Maßstab. Vorausgesetzt ist ein unverzerrtes Bild.
    Optional unabhängiges Kontrollmaß [Pixelpunkt1, Pixelpunkt2, Meter].
    """
    rgb, ok = _sicht(rgb, gueltig)
    if breite is None or (hoehe is None and kamera is None):
        raise ValueError("Metrische Bezugsmaße fehlen")
    H = fluchtlinien(rgb, ecken, ok)
    if kamera is not None:
        fx, fy, cx, cy = kamera
        if not np.isfinite(kamera).all() or min(fx, fy) <= 0:
            raise ValueError("Ungültige Kameramatrix")
        # K⁻¹ H hat als erste Spalten die beiden im Kameraraum gedrehten
        # und mit demselben Faktor skalierten Kanten des realen Rechtecks.
        a, b = np.linalg.solve([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], H[:, :2]).T
        x, y = np.linalg.norm(a), np.linalg.norm(b)
        if min(x, y) <= 1e-8 or abs(a @ b)/(x*y) > .06:
            raise ValueError("Fluchtrichtungen im Raum nicht rechtwinklig")
        if hoehe is None:
            hoehe = breite*y/x
        elif abs(hoehe*x - breite*y) > .06*breite*y:
            raise ValueError("Maßverhältnis widerspricht der Kameramatrix")
    h, w = _raster(breite, hoehe, ppm)
    if kontrollmass is not None:
        a, b, soll = kontrollmass
        punkte = np.asarray([a, b], float)
        if punkte.shape != (2, 2) or not np.isfinite(punkte).all() or not np.isfinite(soll) or soll <= 0:
            raise ValueError("Unbrauchbares Kontrollmaß")
        real = _projektiv(np.linalg.inv(H), punkte) * [breite, hoehe]
        ist = np.linalg.norm(real[0]-real[1])
        if abs(ist/soll-1) > .06:
            raise ValueError("Maßstab widerspricht dem Kontrollmaß")
    x = (np.arange(w)+.5)/w

    def projizieren(zeilen):
        u, v, t = (a*x + b*(zeilen/h) + c for a, b, c in H)
        return u/t, v/t, np.ones_like(t, bool)

    return (*_abbilden(rgb, ok, (h, w), projizieren), float(ppm))

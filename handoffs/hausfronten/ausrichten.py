"""Lage eines vollständigen equirektangulären 2:1-Panoramas.

Lokale Meter (Ost x, Nord y, Höhe z), Kamera- und Dachhöhen auf demselben
Datum. Ein Haus ist {'ring': [[x,y], ...], 'dach': z, 'boden': z oder
[z0,z1,...]}. Außenring ohne Löcher, letzter Punkt optional geschlossen.
Dach meint die sichtbare Oberkante des extrudierten Umrisses. Für ein
gestuftes Dach mehrere Körper liefern. Ein falsches Höhenmodell kann eine
falsche Lage vortäuschen. Die Kamerahöhe muss unabhängig bekannt sein.

Winkel in Grad. yaw = Azimut der Bildmitte ab Nord im Uhrzeigersinn,
pitch positiv bei Blick nach oben, roll positiv bei rechter Seite unten.
Geometrische Schranken sind Schutzregeln, keine kalibrierten Wahrscheinlichkeiten.
"""

import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import least_squares


def bilddaten(rgb, gueltig=None):
    a = np.asarray(rgb)
    if a.ndim != 3 or a.shape[2] != 3 or a.dtype != np.uint8 or min(a.shape[:2]) < 32:
        raise ValueError("RGB uint8, mindestens 32 × 32 Pixel erwartet")
    ok = np.ones(a.shape[:2], bool) if gueltig is None else np.asarray(gueltig)
    if ok.shape != a.shape[:2] or ok.dtype != np.bool_:
        raise ValueError("Gültigkeitsmaske muss bool und bildgroß sein")
    return a, ok


def grundriss(haus):
    p = np.asarray(haus["ring"], float)
    if p.ndim != 2 or p.shape[1] != 2 or len(p) < 3:
        raise ValueError("Hausumriss fehlt")
    geschlossen = np.array_equal(p[0], p[-1])
    if geschlossen:
        p = p[:-1]
    z = np.asarray(haus["boden"], float)
    if geschlossen and z.shape == (len(p)+1,) and z[0] == z[-1]:
        z = z[:-1]
    z = np.broadcast_to(z, (len(p),))
    dach = float(haus["dach"])
    if (len(p) < 3 or not np.isfinite(p).all() or not np.isfinite(z).all()
            or not np.isfinite(dach) or (z >= dach).any()
            or np.min(np.linalg.norm(p - np.roll(p, 1, 0), axis=1)) < .01):
        raise ValueError("Ungültige Kanten oder Höhen")
    # Zentrieren schützt auch bei großen UTM-Koordinaten vor Auslöschung.
    x, y = (p - p.mean(0)).T
    flaeche2 = x @ np.roll(y, -1) - y @ np.roll(x, -1)
    if abs(flaeche2) < .02:
        raise ValueError("Entarteter Umriss")
    return p, z, dach, np.sign(flaeche2)


def _innen(p, xy):
    x, y = (p - xy).T
    u, v = np.roll(x, 1), np.roll(y, 1)
    schneidet = (y > 0) != (v > 0)
    return bool(np.sum(schneidet & ((x*v - u*y) * (v-y) > 0)) % 2)


def kanten(haeuser):
    """Pro Kante ein Startpunkt, ein Richtungsvektor und eine Dachhöhe."""
    teile = []
    for haus in haeuser:
        p, _, dach, _ = grundriss(haus)
        teile.append(np.column_stack((p, np.roll(p, -1, 0)-p, np.full(len(p), dach))))
    if not teile:
        raise ValueError("Keine Umrisse")
    return np.concatenate(teile)


def drehung(yaw, pitch=0., roll=0.):
    """Kamerarahmen (rechts, vor, hoch) → Welt, Spaltenvektoren."""
    a, b, c = np.deg2rad([yaw, pitch, roll])
    sa, sb, sc = np.sin([a, b, c])
    ca, cb, cc = np.cos([a, b, c])
    return (np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]])
            @ [[1, 0, 0], [0, cb, -sb], [0, sb, cb]]
            @ [[cc, 0, sc], [0, 1, 0], [-sc, 0, cc]])


def _sichtstrahlen(k, xyz, azimut, davor):
    """Je Strahl Dachsteigung und aktive Kante. Nur tatsächlich im Winkelfächer
    der Kante liegende Strahlen untersuchen, auch über die 0°-Naht hinweg.
    """
    x, y, z = xyz
    ax, ay, ex, ey, h = k.T
    ax, ay = ax-x, ay-y
    a = np.arctan2(ax, ay)
    delta = (np.arctan2(ax+ex, ay+ey)-a + np.pi) % (2*np.pi)-np.pi
    anfang = (a + np.minimum(0., delta) - 1e-10) % (2*np.pi)
    ende = anfang + abs(delta)+2e-10
    phi = np.deg2rad(azimut) % (2*np.pi)
    reihe = np.argsort(phi)
    winkel = np.r_[phi[reihe], phi[reihe]+2*np.pi]
    links = np.searchsorted(winkel, anfang)
    anzahl = np.searchsorted(winkel, ende)-links
    i = np.repeat(np.arange(len(k)), anzahl)
    adressen = np.arange(len(i)) + (links + anzahl - np.cumsum(anzahl))[i]
    j = reihe[adressen % len(phi)]
    dx, dy = np.sin(phi), np.cos(phi)
    nenner = dx[j]*ey[i] - dy[j]*ex[i]
    zaehler = ax*ey - ay*ex
    t = np.divide(zaehler[i], nenner, out=np.zeros_like(nenner), where=abs(nenner) > 1e-10)
    trifft = t > .001
    if davor is not None:
        trifft &= t < davor[j] - .001
    slope = np.divide(h[i]-z, t, out=np.full_like(t, -np.inf), where=trifft)
    beste = np.full(phi.shape, -np.inf)
    np.maximum.at(beste, j, slope)
    gewinner = np.zeros(len(phi), int)
    vorn = (slope == beste[j]) & trifft
    gewinner[j[vorn]] = i[vorn]
    return beste, gewinner, zaehler


def dachwinkel(k, xyz, azimut, davor=None):
    """Strahl-Segment-Schnitte. Ohne Treffer -90°, nie 0° als Dach.

    Bei 'davor' nur Verdeckungen vor der angegebenen horizontalen Distanz.
    Das Maximum über ALLE Dächer umfasst auch hohe Häuser in zweiter Reihe.
    """
    slope, _, _ = _sichtstrahlen(k, xyz, azimut, davor)
    return np.rad2deg(np.arctan(slope))


def _himmelslinie(rgb, gueltig, himmel):
    """Erster belastbarer Übergang vom Zenit. Lücken bleiben Lücken."""
    h, w = gueltig.shape
    if w != 2*h or w < 360:
        raise ValueError("Vollständiges 2:1-Panorama mit mindestens 360 Spalten nötig")
    sp = np.linspace(0, w-1, min(720, w)).round().astype(int)
    # Nur die obere Halbkugel plus ein Neigungspolster abtasten.
    ze = np.linspace(0, round(.58*h), min(800, round(.58*h))).round().astype(int)
    ii = np.ix_(ze, sp)
    r, g, b = rgb[ii].astype(np.int16).transpose(2, 0, 1)
    ok = gueltig[ii]
    if himmel is None:
        wolke = (np.minimum(np.minimum(r, g), b) >= 150) & (np.ptp(rgb[ii], axis=2) < 34)
        blau = (b-r > 15) & (b-g >= 3) & (g >= r-8) & (b > 105)
        frei = wolke | blau
    else:
        himmel = np.asarray(himmel)
        if himmel.shape != (h, w) or himmel.dtype != np.bool_:
            raise ValueError("Himmelsmaske muss bool und bildgroß sein")
        frei = himmel[ii]
    # Einzelne Pixel aus Kompression tolerieren, maskierte Bereiche nie schließen.
    frei = ndi.median_filter(frei, size=(3, 1), mode="nearest") & ok
    pos = np.argmax(~frei, axis=0)
    j = np.arange(len(sp))
    unten = np.clip(pos+2, 0, len(ze)-1)
    rand = (pos >= 4) & (pos < len(ze)-3)
    rand &= ndi.minimum_filter1d(ok, 5, axis=0)[pos, j]
    gruen = (g-r > 10) & (g-b > 9)
    rand &= ~gruen[unten, j]
    if himmel is None:
        hoch = rgb[ii][np.maximum(0, pos-3), j].astype(int)
        tief = rgb[ii][unten, j].astype(int)
        rand &= np.abs(hoch-tief).max(axis=1) > 15
    if rand.mean() < .28:
        raise ValueError("Zu wenig freie Dachlinie")
    # Winkel an der Grenze zwischen zwei Pixelzentren.
    az = ((sp[rand]+.5)/w-.5) * 2*np.pi
    ix = pos[rand]
    el = (.5 - (ze[ix]+ze[ix-1]+1)/(2*h)) * np.pi
    return np.column_stack((np.sin(az)*np.cos(el), np.cos(az)*np.cos(el), np.sin(el)))


def _winkel(strahlen, winkel):
    ost, nord, oben = (strahlen @ drehung(*winkel).T).T
    return (np.degrees(np.arctan2(ost, nord)) % 360,
            np.degrees(np.arctan2(oben, np.hypot(ost, nord))))


def _drehfehler(a, b):
    return abs((a-b+180) % 360 - 180)


def ausrichten(rgb, haeuser, start, *, gueltig=None, himmel=None, radius=4.):
    """GPS-Nachbarschaft und volle 360° durchsuchen, dann robust verfeinern.

    start = dict(x=..., y=..., z=..., yaw=..., pitch=0, roll=0).
    Optionale Himmelsmaske (True = Himmel) ersetzt die Farbregel.
    Bei fehlender Eindeutigkeit ValueError. Keine Fotos oder Punkte im Ergebnis.
    """
    rgb, ok = bilddaten(rgb, gueltig)
    strahlen = _himmelslinie(rgb, ok, himmel)
    k = kanten(haeuser)
    ringe = [grundriss(haus)[0] for haus in haeuser]
    z = float(start["z"])
    mitte = np.array([start["x"], start["y"], start["yaw"],
                      start.get("pitch", 0.), start.get("roll", 0.)], float)
    if (not np.isfinite(np.r_[mitte, z]).all() or not 0 < radius <= 15
            or np.max(np.abs(mitte[3:])) > 30):
        raise ValueError("Ungültige Kameravorgabe")
    mitte[2] %= 360
    ringe = [p for p in ringe if (p.min(0) <= mitte[:2]+radius).all()
             and (p.max(0) >= mitte[:2]-radius).all()]
    # Grobsuche trennt Ort und Kompass. Die Neigung ist lokal korrigierbar.
    az0, el0 = _winkel(strahlen[::2], mitte[2:])
    raster = np.arange(360)
    idx = (np.rint(az0).astype(int)[None, :] + raster[:, None]) % 360
    versatz = np.linspace(-radius, radius, 2*int(np.ceil(radius))+1)
    kandidaten = []
    for x in mitte[0] + versatz:
        for y in mitte[1] + versatz:
            if any(_innen(p, (x, y)) for p in ringe):
                continue
            profil = dachwinkel(k, (x, y, z), raster)
            kosten = np.minimum(np.abs(profil[idx] - el0), 10.).mean(axis=1)
            for _ in range(4):
                j = np.argmin(kosten)
                kandidaten.append((kosten[j], x, y, mitte[2]+j, *mitte[3:]))
                kosten[_drehfehler(raster, j) < 8] = np.inf

    def residuen(v, ableitung=False):
        az, el = _winkel(strahlen, v[2:])
        s, index, c = _sichtstrahlen(k, (*v[:2], z), az, None)
        if not ableitung:
            return np.degrees(np.arctan(s)) - el
        # Ableitung innerhalb eines sichtbaren Segments. Die Neigung s ist
        # (Dachhöhe - z) * Kreuz(Strahl, Kante) / Kreuz(A - P, Kante).
        # Sprünge an Hausenden liefern daher keine künstliche Genauigkeit.
        gut = np.isfinite(s)
        j = np.zeros((len(s), 5))
        s, ii, phi = s[gut], index[gut], np.radians(az[gut])
        ex, ey, h = k[ii, 2:].T
        faktor = 1. / ((1+s*s) * c[ii])
        j[gut, 0] = np.degrees(s*ey*faktor)
        j[gut, 1] = -np.degrees(s*ex*faktor)
        j[gut, 2] = (h-z) * (np.cos(phi)*ey + np.sin(phi)*ex)*faktor
        for spalte in (3, 4):
            w = v[2:].copy()
            w[spalte-2] += 1e-5
            az1, el1 = _winkel(strahlen, w)
            diff = (az1[gut]-az[gut]+180) % 360-180
            j[gut, spalte] = (diff*j[gut, 2] - (el1[gut]-el[gut])) / 1e-5
        return j

    def jac(v):
        return residuen(v, ableitung=True)

    def getrennt(a, b, meter, grad):
        return np.linalg.norm(a[:2]-b[:2]) > meter or _drehfehler(a[2], b[2]) > grad

    starts, loesungen = [], []
    for _, *werte in sorted(kandidaten):
        v = np.array(werte)
        if any(not getrennt(v, s, 1.6, 6.) for s in starts):
            continue
        starts.append(v)
        grenze = np.array([radius, radius, 8., 6., 6.])
        m = mitte.copy()
        m[2] = v[2]
        sol = least_squares(residuen, v, jac=jac, bounds=(m-grenze, m+grenze),
                            loss="cauchy", f_scale=1.5, max_nfev=28, ftol=1e-5)
        if not any(_innen(p, sol.x[:2]) for p in ringe):
            loesungen.append((np.minimum(abs(sol.fun), 8.).mean(), sol.x, sol.fun))
        if len(starts) >= 9:
            break

    if not loesungen:
        raise ValueError("Kein Kamerastandort im Freien")
    loesungen.sort(key=lambda t: t[0])
    kosten, v, err = loesungen[0]
    gut = abs(err) <= 2.5
    az, _ = _winkel(strahlen, v[2:])
    sektoren = np.unique((az[gut] // 30).astype(int)).size
    if (gut.mean() < .65 or np.median(abs(err)) > 1.5 or sektoren < 5
            or np.max(np.abs(v[:2]-mitte[:2])) >= .98*radius
            or np.max(np.abs(v[3:]-mitte[3:])) >= 5.95):
        raise ValueError("Zu wenig tragfähige Dachlinie oder Suchgrenze erreicht")
    if any(getrennt(v, u, 1., 3.) and preis-kosten < max(.45, .2*kosten)
           for preis, u, _ in loesungen[1:]):
        raise ValueError("Mehrdeutige Kameralage")
    # Information pro 10°-Sektor begrenzen. Viele benachbarte Pixel sind
    # keine unabhängigen Belege für eine lange, gerade Hauswand.
    gruppen = (az[gut] // 10).astype(int)
    gewicht = np.bincount(gruppen)[gruppen]
    j = jac(v)[gut] / np.sqrt(gewicht[:, None])
    _, singulaer, vt = np.linalg.svd(j, full_matrices=False)
    if singulaer[-1] < 1e-8:
        raise ValueError("Lage geometrisch unbestimmt")
    streu = max(.5, 1.4826*np.median(np.abs(err[gut])))
    sigma = streu * np.linalg.norm(vt.T/singulaer, axis=1)
    if not np.isfinite(sigma).all() or np.max(sigma[:2]) > 1. or sigma[2] > 1.5:
        raise ValueError("Lage zu empfindlich gegen Messfehler")
    return dict(x=float(v[0]), y=float(v[1]), z=z, yaw=float(v[2] % 360),
                pitch=float(v[3]), roll=float(v[4]), inlier=float(gut.mean()),
                median_grad=float(np.median(abs(err))), sektoren=int(sektoren),
                lage_sigma_m=float(np.max(sigma[:2])), yaw_sigma_grad=float(sigma[2]))

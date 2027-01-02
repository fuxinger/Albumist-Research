"""Lokale, bidirektionale Bewegung. Alle Werte bleiben auf dem Rechner."""

import cv2 as cv
import numpy as np


def fenster(y):
    # Die Suche läuft in überlappenden Teilflächen längs beider Achsen.
    h, w = y.shape
    d = min(72, w // 2, h // 2)
    if d < 25:
        return 0.0
    best = 0.0
    for i, j in ((0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)):
        x = int(i * w) - d // 2
        k = int(j * h) - d // 2
        p = y[k : k + d, x : x + d]
        a = cv.subtract(p, cv.GaussianBlur(p, (5, 5), 1), dtype=cv.CV_32F)
        if cv.meanStdDev(a)[1][0, 0] < 1.6:
            continue
        for b in (a, a.T.copy()):
            q = cv.matchTemplate(b, b[:, : d // 2], cv.TM_CCORR_NORMED)[0]
            best = max(best, float(q[7:].max()))
    return best


def feine_kanten(y):
    return cv.convertScaleAbs(cv.Laplacian(y, cv.CV_16S))


def feld(a, sz):
    return cv.resize(a, sz, interpolation=cv.INTER_AREA).astype("f")


def umlegen(a, map_):
    return cv.remap(a, map_, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)


def koh(a, b):
    # Korrelation nach Abzug der mittleren Helligkeit.
    a = cv.subtract(a, cv.mean(a)[0], dtype=cv.CV_32F)
    b = cv.subtract(b, cv.mean(b)[0], dtype=cv.CV_32F)
    return float(cv.sumElems(cv.multiply(a, b))[0] / max(1.0, cv.norm(a) * cv.norm(b)))


class Fluss:
    def __init__(self, y):
        h, w = y.shape
        self.faktor = min(1.0, 240 / max(h, w))
        self.sz = (max(32, round(w * self.faktor)), max(32, round(h * self.faktor)))
        self.raster = (max(10, w // 28), max(9, h // 28))
        self.dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
        self.dis.setFinestScale(1)
        self.xy = np.indices(self.sz[::-1], dtype="f")[::-1].transpose(1, 2, 0).copy()
        self.zellen = (
            np.indices(self.raster[::-1], dtype="f")[::-1].transpose(1, 2, 0).copy()
        )
        self.fenster = cv.createHanningWindow(self.sz, cv.CV_32F)
        self.alt = None

    def schritt(self, y, farbe):
        a = cv.resize(y, self.sz, interpolation=cv.INTER_AREA)
        fein = feld(feine_kanten(y), self.raster)
        b = self.alt
        self.alt = akt = dict(a=a, y=y, fein=fein, farbe=farbe)
        if b is None:
            return {}, None, None
        vor = b["a"]
        delta = np.array(farbe) - b["farbe"]
        diff = cv.absdiff(a, vor)
        mae = cv.mean(diff)[0]
        if mae < 0.12 and "y" in b and cv.norm(y, b["y"], cv.NORM_L1) / y.size < 0.12:
            akt.update(v=np.zeros(2), pendel=None)
            return dict(doppel=1.0, farbe=float(abs(delta).max())), None, None
        dh = cv.mean(a)[0] - cv.mean(vor)[0]
        # Eine monotone Rampe über mehrere Bilder, nicht ein einzelner Blitz.
        lauf = b.get("rampe", 0)
        akt["rampe"] = (
            (lauf + np.sign(dh) if lauf * dh > 0 else np.sign(dh))
            if abs(dh) > 1.1
            else 0
        )
        if abs(akt["rampe"]) >= 3 and (abs(dh) > 2 or abs(akt["rampe"]) >= 5):
            return {}, "Blende", None
        if mae > 10:
            corr = koh(a, vor)
            if corr < 0.85:
                # Ein echter Schwenk kann ebenfalls den Bildinhalt wechseln.
                (dx, dy), antwort = cv.phaseCorrelate(
                    vor.astype("f"), a.astype("f"), self.fenster
                )
                versatz = np.array([dx, dy])
                if antwort > 0.09 and np.linalg.norm(versatz) > 1.6:
                    test = umlegen(vor, self.xy - versatz.astype("f"))
                    if koh(a, test) > 0.58:
                        akt["v"] = versatz
                        return (
                            dict(
                                ruck=float(
                                    np.linalg.norm(versatz - b.get("v", 0)) / a.shape[1]
                                )
                            ),
                            None,
                            None,
                        )
                if (
                    corr < 0.42
                    and cv.meanStdDev(a)[1][0, 0] > 6
                    and cv.meanStdDev(vor)[1][0, 0] > 6
                ):
                    return {}, "Schnitt", None
        hin = self.dis.calc(vor, a, None)
        rueck = self.dis.calc(a, vor, None)
        pos = self.xy + rueck
        fb = cv.add(rueck, umlegen(hin, pos))
        frei = (
            (cv.magnitude(fb[:, :, 0], fb[:, :, 1]) < 1.15)
            & (pos[:, :, 0] >= 1)
            & (pos[:, :, 1] >= 1)
            & (pos[:, :, 0] < self.sz[0] - 1)
            & (pos[:, :, 1] < self.sz[1] - 1)
        )
        gem = feld(rueck, self.raster)
        v = -np.median(gem.reshape(-1, 2), axis=0)
        akt["v"] = v
        rest = cv.subtract(a, umlegen(vor, pos), dtype=cv.CV_32F)
        rest -= cv.mean(rest)[0]
        anteil = feld(frei.astype("f"), self.raster)
        # Widersprüchliche Vektoren an vorherigen Konturen sind oft Verdeckungen.
        rand = cv.dilate(feine_kanten(vor), np.ones((5, 5), "B")) > 32
        ok = frei | ~umlegen(rand.astype("B"), pos).astype(bool)
        # Große gleichgerichtete Helligkeitsänderung auch mitten in texturierten Flächen.
        direkt = cv.subtract(a, vor, dtype=cv.CV_32F) - dh
        block = feld(direkt, self.raster)
        akt["block"] = block
        lokal = np.maximum(feld(abs(rest) * ok, self.raster), abs(block) * 0.82)
        innen = np.s_[1:-1, 1:-1]
        lokal = np.maximum(lokal - np.median(lokal), 0)
        zpos = self.zellen + gem * np.array(self.raster, "f") / np.array(self.sz, "f")
        if "rest" in b:
            lokal_neu = np.maximum(0, lokal - umlegen(b["rest"], zpos))
        else:
            lokal_neu = lokal
        akt["rest"] = lokal
        vorher = umlegen(b["fein"], zpos)
        # Nach Lage im Bild geschichteter Vergleich als Näherung für Entfernung.
        band = np.median(vorher, axis=1, keepdims=True)
        verlust = np.maximum(0.0, (vorher - fein) / np.maximum(vorher, 1))
        verlust *= np.clip(vorher / np.maximum(band * 0.6, 2.0), 0, 1)
        verlust *= np.clip(anteil * 2.0, 0, 1)
        akt["verlust"] = verlust
        # Schärfeabfall muss am nächsten Bewegungsziel fortbestehen.
        bestaetigt = umlegen(b.get("verlust", np.zeros_like(fein)), zpos) * (
            fein <= vorher * 1.6 + 1.0
        )
        weich = float(cv.blur(bestaetigt, (3, 3))[innen].max())
        gewinn = (
            np.maximum(fein - vorher, 0)
            * np.clip(lokal_neu / 10, 0, 1)
            * (anteil > 0.6)
        )
        kipp = 0.0
        if b.get("pendel") is not None:
            rueckrest = umlegen(b["pendel"], pos)
            wechsel = 0.5 * (abs(rest) + abs(rueckrest) - abs(rest + rueckrest))
            kipp = float(feld(wechsel * frei, self.raster)[innen].max())
        if "block" in b:
            altblock = umlegen(b["block"], zpos)
            kipp = max(
                kipp,
                float(
                    (0.5 * (abs(block) + abs(altblock) - abs(block + altblock)))[
                        innen
                    ].max()
                ),
            )
        akt["pendel"] = rest
        sprung = tempo = 0.0
        if "v" in b:
            last = np.linalg.norm(b["v"])
            speed = np.linalg.norm(v)
            sprung = float(np.linalg.norm(v - b["v"]) / self.sz[0])
            if min(speed, last) > 0.55 and sprung * self.sz[0] > 0.8:
                tempo = float(abs(speed - last) / min(speed, last))

        def ort(f):
            j, i = np.unravel_index(f[innen].argmax(), f[innen].shape)
            return [float((i + 1.5) / f.shape[1]), float((j + 1.5) / f.shape[0])]

        return (
            dict(
                ruck=sprung,
                lauf=tempo,
                farbe=float(abs(delta).max()),
                auftauchen=float(lokal_neu[innen].max()),
                detail=float(gewinn[innen].max()),
                matsch=weich,
                flimmern=kipp,
            ),
            None,
            dict(auftauchen=ort(lokal_neu), detail=ort(gewinn), matsch=ort(bestaetigt)),
        )

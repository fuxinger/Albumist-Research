"""Lokale Sichtprüfung. Zeitangaben relativ zum ersten Bild, Ende exklusiv."""

import argparse, base64, json, math, subprocess
from fractions import Fraction
from pathlib import Path
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
ROOT = Path(__file__).parent
# Klasse, Grenze, Mindestdauer, Einheit, Text. Keine ästhetische Wertung.
REGELN = {
    "takt": (
        1,
        0.38,
        0,
        "relative Abweichung",
        "Der Zeitabstand der Bilder ändert sich.",
    ),
    "doppel": (1, 1, 0, "Indikator", "Das Bild wiederholt sich oder steht still."),
    "lauf": (
        1,
        0.85,
        0,
        "relativer Temposprung",
        "Die Bewegung stockt oder überspringt einen Schritt.",
    ),
    "ruck": (
        2,
        0.019,
        0,
        "Bildbreiten",
        "Die Ansicht springt ohne gemeldeten Schnitt.",
    ),
    "auftauchen": (
        3,
        28,
        0,
        "Graustufen",
        "Ein Bildteil ändert sich plötzlich. Objekt oder Detailstufe prüfen.",
    ),
    "detail": (
        3,
        9,
        0,
        "Kantenänderung",
        "Eine Oberfläche gewinnt oder verliert schlagartig Details.",
    ),
    "flimmern": (
        4,
        11,
        0.12,
        "Graustufen",
        "Kanten oder feine Strukturen wechseln rasch hin und her.",
    ),
    "loch": (
        5,
        0.009,
        0.06,
        "Bildanteil",
        "Eine zusammenhängende Fläche zeigt fast nur Schwarz oder Fehlfarbe.",
    ),
    "wand": (
        5,
        0.88,
        0.15,
        "Bildanteil",
        "Fast das ganze Bild verliert seine Struktur. Boden oder Wand prüfen.",
    ),
    "matsch": (
        6,
        0.13,
        0.20,
        "Bildanteil",
        "Eine weiche Fläche grenzt an deutlich schärfere Strukturen.",
    ),
    "muster": (
        6,
        0.86,
        0.20,
        "Korrelation",
        "Eine Textur wiederholt sich in auffällig gleichem Abstand.",
    ),
    "farbe": (7, 15, 0, "Kanalstufen", "Helligkeit oder Farbton springen."),
    "weiss": (
        7,
        0.30,
        0.25,
        "Anteil oberes Drittel",
        "Oben gehen großflächig helle Details verloren.",
    ),
    "schwarz": (
        7,
        0.32,
        0.25,
        "Anteil untere Hälfte",
        "Die Schatten laufen großflächig zu.",
    ),
    "horizont": (
        8,
        3,
        0,
        "Sekunden",
        "Himmel oder Fernlinie fehlen längere Zeit oder liegen außerhalb des Zielbereichs.",
    ),
}


def info(path):
    p = str(Path(path).resolve(strict=True))
    args = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,avg_frame_rate,r_frame_rate:stream_side_data=rotation:packet=pts_time",
        "-of",
        "json",
        p,
    ]
    data = json.loads(subprocess.check_output(args))
    s = data["streams"][0]
    w, h = s["width"], s["height"]
    if any(x.get("rotation", 0) % 180 for x in s.get("side_data_list", [])):
        w, h = h, w
    if min(w, h) < 32 or max(w, h) > 8192:
        raise ValueError("Bildmaße außerhalb 32 bis 8192")
    ts = np.array(sorted(float(x["pts_time"]) for x in data["packets"]))
    if len(ts) < 2 or not np.isfinite(ts).all():
        raise ValueError("Bildzeiten fehlen")
    ts -= ts[0]
    fps = float(
        Fraction(
            s["avg_frame_rate"] if s["avg_frame_rate"] != "0/0" else s["r_frame_rate"]
        )
    )
    if not 15 <= fps <= 65:
        raise ValueError("Bildrate außerhalb des Messbereichs")
    # Das reale Raster bleibt erhalten. Bei 29,97 und 59,94 nicht aufrunden.
    k = min(1, 288 / max(w, h))
    return ts, fps, tuple(max(64, 2 * round(a * k / 2)) for a in (w, h))


def frames(path, size, start=0, limit=None):
    w, h = size
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-protocol_whitelist",
        "file",
        "-threads",
        "2",
        "-filter_threads",
        "1",
    ]
    if start:
        args += ["-ss", str(start)]
    args += [
        "-i",
        str(Path(path).resolve(strict=True)),
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-vf",
        f"scale={w}:{h}:flags=area",
        "-fps_mode",
        "passthrough",
    ]
    if limit is not None:
        args += ["-frames:v", str(limit)]
    args += ["-pix_fmt", "bgr24", "-threads", "1", "-f", "rawvideo", "-"]
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        try:
            while True:
                b = proc.stdout.read(w * h * 3)
                if not b:
                    break
                if len(b) != w * h * 3:
                    raise ValueError("Unvollständiges Bild")
                yield np.frombuffer(b, dtype=np.uint8).reshape(h, w, 3)
            if proc.wait():
                raise ValueError("Dekodierung abgebrochen")
        finally:
            if proc.poll() is None:
                proc.kill()


def raster(a, n=12):
    return cv.resize(
        a.astype("f", copy=False),
        (n if a.shape[1] % 12 == 0 else 9, n if a.shape[0] % 12 == 0 else 9),
        interpolation=cv.INTER_AREA,
    )


def textur(y):
    # Autokorrelation mit Überlappungskorrektur, ohne Nullverschiebung.
    h, w = y.shape
    a = cv.subtract(y, cv.GaussianBlur(y, (9, 9), 2), dtype=cv.CV_32F)
    if cv.meanStdDev(a)[1][0, 0] < 3:
        return 0.0
    ph, pw = cv.getOptimalDFTSize(h + h // 3), cv.getOptimalDFTSize(w + w // 3)
    f = cv.dft(
        cv.copyMakeBorder(a, 0, ph - h, 0, pw - w, cv.BORDER_CONSTANT),
        flags=cv.DFT_COMPLEX_OUTPUT,
    )
    ac = cv.idft(
        cv.mulSpectrums(f, f, 0, conjB=True), flags=cv.DFT_REAL_OUTPUT | cv.DFT_SCALE
    )
    return max(
        float((b[7 : n // 3 + 1] / (1 - np.arange(7, n // 3 + 1) / n)).max() / ac[0, 0])
        for b, n in ((ac[0], w), (ac[:, 0], h))
    )


def statisch(im, y):
    h, w = y.shape
    # Gleichmäßige Flächen im oberen Bildteil sind noch kein Beweis für Himmel.
    mini = cv.resize(im, (48, 48), interpolation=cv.INTER_AREA)
    b, g, r = cv.split(mini.astype("f"))
    klar = (b >= r - 9) & (b >= g - 8) & (g > 107)
    hell = (r > 176) & (b > 166) & (g > 174)
    himmel = (klar | hell) & (
        np.abs(cv.Laplacian(cv.cvtColor(mini, cv.COLOR_BGR2GRAY), cv.CV_32F)) < 32
    )
    # Von oben zusammenhängend, einzelne Störungen in der Skyline schließen.
    sky = cv.morphologyEx(himmel.astype("B"), cv.MORPH_CLOSE, np.ones((3, 3), "B"))
    rand = np.cumprod(sky, axis=0).sum(axis=0) / 48
    fern = float(np.median(rand))
    loch = cv.inRange(im, (0, 0, 0), (7, 7, 7)) | cv.inRange(
        im, (219, 0, 219), (255, 36, 255)
    )
    loch = cv.morphologyEx(loch, cv.MORPH_OPEN, np.ones((4, 4), "B"))
    anteil = 0.0
    if cv.countNonZero(loch) > 0:
        _, _, stats, _ = cv.connectedComponentsWithStats(loch)
        anteil = float(stats[1:, 4].max(initial=0) / (w * h))
    # Vergleich nur bei sichtbarer Textur und starker Nachbarschaft.
    m = raster(y)
    std = np.sqrt(np.maximum(0, raster(y.astype("f") ** 2) - m * m))
    lap = raster(cv.convertScaleAbs(cv.Laplacian(y, cv.CV_16S)))
    nah = cv.dilate(lap, np.ones((5, 5), "B"))
    weich = (lap < 2.8) & (std > 5) & (nah > 18) & (lap < 0.12 * nah)
    weich = cv.morphologyEx(weich.astype("B"), cv.MORPH_OPEN, np.ones((2, 2), "B"))
    return (
        dict(
            loch=anteil,
            wand=float((std < 3).mean()),
            matsch=float(weich.mean()),
            muster=textur(y),
            weiss=float((y[: h // 3] >= 249).mean()),
            schwarz=float((y[h // 2 :] <= 6).mean()),
        ),
        fern,
        float(rand.mean()),
    )


def bewegen(a, b):
    # Gleichmäßig verteilte Messpunkte, robuste Ähnlichkeitstransformation.
    h, w = a.shape
    grid = np.mgrid[0.08:0.95:8j, 0.08:0.95:11j][::-1].reshape(2, -1).T
    p = (grid * [w, h]).astype("f")
    q, ok, err = cv.calcOpticalFlowPyrLK(
        a, b, p, None, winSize=(15, 15), maxLevel=2, criteria=(3, 12, 0.02)
    )
    use = (ok.ravel() > 0) & (err.ravel() < 28)
    M = None
    if use.sum() >= 10:
        M, inlier = cv.estimateAffinePartial2D(
            p[use], q[use], ransacReprojThreshold=1.6, maxIters=100
        )
        if M is not None and (
            inlier.sum() < 10 or not 0.72 < np.linalg.norm(M[0, :2]) < 1.4
        ):
            M = None
    if M is None:
        return np.eye(2, 3), None
    return M, cv.transform(
        np.array([[[w / 2, h / 2], [w * 0.2, h * 0.2], [w * 0.8, h * 0.8]]], "f"), M
    )[0] - [[w / 2, h / 2], [w * 0.2, h * 0.2], [w * 0.8, h * 0.8]]


def vergleich(vor, y, farbe, alt):
    h, w = y.shape
    M, beweg = bewegen(vor, y)

    def warp(x):
        return cv.warpAffine(x, M, (w, h), borderMode=cv.BORDER_REFLECT)

    ref = warp(vor)
    diff = cv.subtract(y, ref, dtype=cv.CV_32F)
    delta = np.array(farbe) - alt["farbe"]
    rest = raster(abs(diff - cv.mean(diff)[0]))
    mitte = rest[1:-1, 1:-1]
    d = mitte.max() - np.median(mitte)
    # Bei anhaltender Parallaxe zählt der neue lokale Überschuss.
    neu = float(d) if alt["rest"] is None else float((mitte - alt["rest"]).max())
    lap = lambda a: raster(cv.convertScaleAbs(cv.Laplacian(a, cv.CV_16S)))[1:-1, 1:-1]
    a, b = lap(ref), lap(y)
    fein = np.where(np.maximum(a, b) > 2.1 * np.minimum(a, b) + 4, abs(a - b), 0)
    abw = cv.norm(vor, y, cv.NORM_L1) / y.size
    werte = dict(
        farbe=float(abs(delta).max()),
        doppel=float(abw < 0.12),
        auftauchen=min(float(d), neu),
        detail=float(fein.max()) if d > 9 and neu > 10 else 0.0,
        lauf=0.0,
        ruck=0.0,
        flimmern=0.0,
    )
    if beweg is None:
        if abw > 26 and d > 8:
            werte["ruck"] = 0.04
    elif alt["beweg"] is not None:
        v = alt["beweg"]
        speed = np.linalg.norm(beweg[0])
        last = np.linalg.norm(v[0])
        ruck = np.linalg.norm(beweg - v, axis=1).max()
        werte["ruck"] = float(ruck / w)
        if last > 0.65 and speed > 0.65 and last < 9 and ruck > 0.95:
            werte["lauf"] = float(abs(speed - last) / min(last, speed))
    if alt["diff"] is not None:
        back = warp(alt["diff"])
        pendel = np.maximum(0, abs(diff) + abs(back) - abs(diff + back)) * 0.5
        # Beim Kriechen muss der Wechsel auch die feinen Kanten betreffen.
        # Einzelne Verdeckungen ergeben keinen dauernden Gegentakt.
        werte["flimmern"] = float(raster(pendel)[1:-1, 1:-1].max())
    return werte, beweg, diff, mitte


def kamera(b):
    t = math.radians(
        next(b[k] for k in ("neigung_deg", "neigung", "tilt_deg") if k in b)
    )
    f = next(b[k] for k in ("brennweite_mm", "brennweite", "focal_length_mm") if k in b)
    if not (0 <= t <= math.pi / 2 and 0 < f < math.inf):
        raise ValueError("Kamerawerte ungültig")
    return (
        0.5 - f / (36 * math.tan(t)) if t else -1,
        b.get("himmel_anteil"),
        b.get("einstellung", b.get("shot", 1)),
    )


def analyse(folge, ts, fps, plan=None, weg=None):
    cv.setRNGSeed(54)
    plan = {} if plan is None else plan
    if set(plan) - {"ausblenden", "schnitte"}:
        raise ValueError("Unbekanntes Feld im Zeitplan")
    if weg is not None:
        if not isinstance(weg, list) or abs(len(weg) / 60 - (ts[-1] + 1 / fps)) > 0.08:
            raise ValueError("Kameraweg muss bei 60 Hz dieselbe Dauer haben")
        weg = [(kamera(b), b) for b in weg]
    ignoriert = np.zeros(len(ts), bool)
    for a, b in plan.get("ausblenden", []):
        if not 0 <= a < b < math.inf:
            raise ValueError("Ungültiges Zeitfenster")
        ignoriert |= (ts >= a) & (ts < b)
    schnitte = {
        int(np.searchsorted(ts, t - 1e-6))
        for t in plan.get("schnitte", [])
        if 0 < t <= ts[-1]
    }
    aktiv = {}
    ereignisse = []
    maxima = {k: None for k in REGELN}

    def schliessen(key):
        e = aktiv.pop(key)
        if e["bis_s"] - e["von_s"] + 1e-6 >= REGELN[key][2]:
            ereignisse.append(e)

    alt = None
    seit = None
    shot = None
    zahl = 0
    for i, im in enumerate(folge):
        zahl += 1
        if i >= len(ts):
            raise ValueError("Mehr Bilder als Zeitstempel")
        t = float(ts[i])
        ende = float(ts[i + 1]) if i + 1 < len(ts) else t + 1 / fps
        if ignoriert[i]:
            for k in list(aktiv):
                schliessen(k)
            alt = None
            seit = None
            continue
        y = cv.cvtColor(im, cv.COLOR_BGR2GRAY)
        mess, horiz, himmel = statisch(im, y)
        if weg is not None:
            (horiz, sky, name), b = weg[min(round(t * 60), len(weg) - 1)]
            if sky is not None:
                himmel = sky
            if shot is not None and shot != name:
                schnitte.add(i)
            shot = name
            if b.get("nah_anteil", 0) > 0.35 or b.get("wandabstand_m", 99) < 2:
                mess["wand"] = 1.0
            if b.get("verdeckt_anteil", 0) > 0.2:
                mess["loch"] = 1.0
        if i in schnitte:
            alt = None
            for k in list(aktiv):
                if k != "horizont":
                    schliessen(k)
        if 0.04 - 1e-12 <= horiz <= 0.48 + 1e-12 and himmel >= 0.04:
            seit = None
        elif seit is None:
            seit = i
        mess["horizont"] = 0.0 if seit is None else float(ende - ts[seit])
        farbe = cv.mean(im)[:3]
        beweg = diff = rest = None
        if alt is not None:
            v, beweg, diff, rest = vergleich(alt["y"], y, farbe, alt)
            mess.update(v)
            mess["takt"] = abs(float(t - ts[i - 1]) * fps - 1)
        alt = dict(y=y, farbe=farbe, beweg=beweg, diff=diff, rest=rest)
        for key, val in mess.items():
            maxima[key] = max(maxima[key] or 0, val)
            if val + 1e-8 < REGELN[key][1]:
                if key in aktiv:
                    schliessen(key)
                continue
            if key not in aktiv:
                j = seit if key == "horizont" else i
                aktiv[key] = dict(
                    klasse=REGELN[key][0],
                    messung=key,
                    von_s=float(ts[j]),
                    bild=j,
                    spitze=i,
                    wert=val,
                    grund=REGELN[key][4],
                )
            e = aktiv[key]
            e["bis_s"] = ende
            if val > e["wert"]:
                e.update(wert=val, spitze=i)
    if zahl != len(ts):
        raise ValueError("Anzahl der Zeitstempel passt nicht zu den Bildern")
    for key in list(aktiv):
        schliessen(key)
    # Gleiche dicht aufeinanderfolgende Hinweise zu einem Lesepunkt bündeln.
    result = []
    letzte = {}
    for e in sorted(ereignisse, key=lambda x: (x["bild"], x["messung"])):
        k = e["messung"]
        prev = letzte.get(k)
        if (
            prev
            and e["von_s"] - prev["bis_s"] <= 0.25
            and not any(prev["spitze"] < j <= e["bild"] for j in schnitte)
            and not ignoriert[prev["bild"] : e["bild"]].any()
        ):
            prev["bis_s"] = e["bis_s"]
            if e["wert"] > prev["wert"]:
                prev.update(wert=e["wert"], spitze=e["spitze"])
        else:
            result.append(e)
            letzte[k] = e
    for e in result:
        e["vorher"] = (
            max(0, e["bild"] - 1)
            if e["bild"] not in schnitte and not ignoriert[max(0, e["bild"] - 1)]
            else e["bild"]
        )
        e["nachher"] = e["spitze"]
        if (
            e["vorher"] == e["nachher"]
            and e["nachher"] + 1 < zahl
            and not ignoriert[e["nachher"] + 1]
            and e["nachher"] + 1 not in schnitte
        ):
            e["nachher"] += 1
        e["paar_s"] = [float(ts[e["vorher"]]), float(ts[e["nachher"]])]
    return dict(
        bilder=zahl,
        ausgeblendet=int(ignoriert.sum()),
        dauer_s=float(ts[-1] + 1 / fps),
        fps=fps,
        kamera=weg is not None,
        maxima=maxima,
        funde=result,
    )


def vergleichswerte(maxima):
    """Empirische Verteilung, keine Freigabeschwelle. Gleichstände separat."""
    rows = json.loads((ROOT / "referenz.json").read_text(encoding="utf-8"))
    aus = {}
    for k, v in maxima.items():
        g = aus[k] = dict(
            einheit=REGELN[k][3],
            maximum=v,
            grenze=REGELN[k][1],
            mindestdauer_s=REGELN[k][2],
        )
        for gruppe in ("Teil 50", "DW Referenz"):
            werte = [
                r["maxima"][k]
                for r in rows
                if r["gruppe"] == gruppe and r["maxima"][k] is not None
            ]
            g[gruppe] = dict(
                n=len(werte),
                median=float(np.median(werte)),
                p90=float(np.percentile(werte, 90)),
                kleiner=sum(x < v for x in werte) if v is not None else None,
                gleich=sum(x == v for x in werte) if v is not None else None,
            )
    return aus


def auswahl(funde):
    # Pro Fehlerklasse zuerst den stärksten Ausschlag zeigen.
    def gewicht(e):
        dauer = e["bis_s"] - e["von_s"]
        return e["wert"] / REGELN[e["messung"]][1] * (1 + min(dauer, 3) / 3)

    rang = sorted(funde, key=gewicht, reverse=True)
    klassen = {}
    for e in rang:
        klassen.setdefault(e["klasse"], e)
    return (list(klassen.values()) + [e for e in rang if e != klassen[e["klasse"]]])[
        :12
    ]


def seite(path, sz, result):
    funde = auswahl(result["funde"])
    gesucht = {e[k] for e in funde for k in ("vorher", "nachher")}
    fotos = {}
    if gesucht:
        for i, im in enumerate(frames(path, sz, limit=max(gesucht) + 1)):
            if i in gesucht:
                ok, b = cv.imencode(".jpg", im, [cv.IMWRITE_JPEG_QUALITY, 94])
                if not ok:
                    raise ValueError("Vorschaubild nicht lesbar")
                fotos[i] = base64.b64encode(b).decode("ascii")
    s = [
        """<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Filmprüfung</title><style>
body{max-width:920px;margin:3rem auto;padding:0 1rem;font:17px/1.45 system-ui;color:#192f34;background:#f3f4ee}
article{background:white;padding:1rem;margin:1.5rem 0;break-inside:avoid}
h1,h2{line-height:1.2;color:#035757} h2{font-size:1.15rem}figure{display:inline-block;width:49%;margin:0}img{width:98%;max-height:420px;object-fit:contain;background:#142421}figcaption{font-size:.9rem}
</style><main><h1>Filmprüfung</h1>"""
    ]
    s.append(
        f"<p>{result['bilder']} Bilder · {result['ausgeblendet']} ausgeblendet · {len(result['funde'])} Hinweise. Hier stehen {len(funde)} Bildpaare. Alle Zeiten ab Filmbeginn.</p>"
    )
    if result["ausgeblendet"] == result["bilder"]:
        s.append("<p>Kein auswertbares Bild.</p>")
    s.append(
        "<p>Die Blindprobe ergab viele Fehlalarme und übersehene Fehler. Bitte am bewegten Original prüfen. Ein gewollter Schnitt oder eine Einblendung ohne Zeitangabe kann ebenfalls auffallen.</p>"
    )
    for e in funde:
        s.append(
            f"<article><h2>{e['von_s']:.3f} bis {e['bis_s']:.3f} s · {e['grund']}</h2>"
        )
        for k, t in zip(("vorher", "nachher"), e["paar_s"]):
            s.append(
                f'<figure><img alt="Bild bei {t:.3f} Sekunden" src="data:image/jpeg;base64,{fotos[e[k]]}"><figcaption>{t:.3f} s · Bild {e[k]}</figcaption></figure>'
            )
        s.append("</article>")
    return "".join(s) + "</main></html>"


def eingaben(plan, weg):
    def zahl(x):
        return type(x) in (float, int) and math.isfinite(x)

    if plan is not None:
        if not isinstance(plan, dict) or not all(
            isinstance(v, list) for v in plan.values()
        ):
            raise ValueError("Zeitplan als Objekt mit Listen angeben")
        if any(not zahl(x) or x < 0 for x in plan.get("schnitte", [])):
            raise ValueError("Schnittzeit ungültig")
        for a, b in plan.get("ausblenden", []):
            if not zahl(a) or not zahl(b) or not 0 <= a < b:
                raise ValueError("Zeitfenster ungültig")
    if weg is None:
        return
    if not isinstance(weg, list) or not weg:
        raise ValueError("Kameraweg als nichtleere Liste angeben")
    shots = 0
    for i, b in enumerate(weg):
        if not isinstance(b, dict):
            raise ValueError(f"Kamerabild {i} ist kein Objekt")
        for keys in (
            ("neigung_deg", "neigung", "tilt_deg"),
            ("brennweite_mm", "brennweite", "focal_length_mm"),
        ):
            werte = [b[k] for k in keys if k in b]
            if len(werte) != 1 or not zahl(werte[0]):
                raise ValueError(f"Kamerabild {i} braucht einen Wert für {keys[0]}")
        for k in ("nah_anteil", "verdeckt_anteil", "himmel_anteil", "wandabstand_m"):
            if k in b and (
                not zahl(b[k]) or b[k] < 0 or (k.endswith("_anteil") and b[k] > 1)
            ):
                raise ValueError(f"Kamerabild {i} hat einen ungültigen Wert für {k}")
        ids = [b[k] for k in ("einstellung", "shot") if k in b]
        if ids:
            if len(ids) > 1 or type(ids[0]) not in (str, int):
                raise ValueError(f"Einstellung bei Kamerabild {i} prüfen")
            shots += 1
    if shots and shots != len(weg):
        raise ValueError("Einstellung bei allen Kamerabildern angeben")


def pruefen(path, ziel, plan=None, weg=None):
    eingaben(plan, weg)
    ts, fps, sz = info(path)
    if ts[-1] > 180.05:
        raise ValueError("Mehr als drei Minuten")
    result = analyse(frames(path, sz), ts, fps, plan, weg)
    result["messformat"] = list(sz)
    result["vergleich"] = vergleichswerte(result["maxima"])
    result["zeitplan"] = plan
    j = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2)
    html = seite(path, sz, result)
    ziel = Path(ziel)
    ziel.mkdir(parents=True, exist_ok=True)
    for name in ("pruefung.json", "pruefung.html"):
        if (ziel / name).exists() or (ziel / name).is_symlink():
            raise ValueError("Ausgabe existiert bereits")
    for name, inhalt in [("pruefung.json", j), ("pruefung.html", html)]:
        with (ziel / name).open("x", encoding="utf-8") as f:
            f.write(inhalt)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film", type=Path)
    parser.add_argument("ziel", type=Path)
    parser.add_argument(
        "--zeitplan", type=Path, help="JSON mit ausblenden und schnitte in Sekunden"
    )
    parser.add_argument(
        "--kamera", type=Path, help="Teil 50, Liste mit 60 Einträgen je Sekunde"
    )
    args = parser.parse_args()

    def laden(p):
        return json.loads(p.read_text(encoding="utf-8")) if p else None

    try:
        ergebnis = pruefen(
            args.film, args.ziel, laden(args.zeitplan), laden(args.kamera)
        )
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        StopIteration,
        ArithmeticError,
        OSError,
        cv.error,
        subprocess.CalledProcessError,
    ) as exc:
        parser.error(f"Film, Bildzeiten und Eingabedateien prüfen. {exc}")
    print(len(ergebnis["funde"]), "Hinweise in", args.ziel)

"""Teil 47. Nur das Unterverzeichnis blind an die Prüfer geben."""
import argparse
import math
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
import hashlib
import io
import json
import os
from pathlib import Path
import random
import sys
import tempfile

import numpy as np
from PIL import Image, ImageOps


def _quelle(root, name):
    if not isinstance(name, str) or not name.strip() or Path(name).is_absolute():
        raise ValueError("Relativen Dateinamen angeben")
    root = Path(root).resolve()
    p = (root / name).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError(f"Unzulässige oder fehlende Datei {name}")
    return p


def _rahmen(im):
    """Prüft auch dünne einfarbige Balken. Kein Ersatz für die Sichtkontrolle."""
    a = np.asarray(im)
    mitte = a[::max(1, im.height//100), ::max(1, im.width//100)]
    for b in (a, a.swapaxes(0, 1)):
        rand = b[[0, -1]].astype(float).reshape(-1, 3)
        farbe = np.median(rand, axis=0)
        if (np.percentile(abs(rand - farbe), 97) < 7 and
                np.mean(np.max(abs(mitte - farbe), axis=2) > 18) > .10):
            raise ValueError("Rahmen oder Balken vermutet. Quelle von Hand kontrollieren.")


def _sicht(p, size):
    with Image.open(p) as src:
        if getattr(src, "n_frames", 1) != 1 or src.mode not in ("RGB", "L", "P", "RGBA", "LA"):
            raise ValueError(f"Einzelbild in sRGB oder Grau erforderlich ({p.name})")
        im = ImageOps.exif_transpose(src)
        if "A" in im.getbands() or "transparency" in im.info:
            if im.convert("RGBA").getchannel("A").getextrema()[0] != 255:
                raise ValueError(f"Transparenz in {p.name}")
        im = im.convert("RGB")
    _rahmen(im)
    w, h = im.size
    x, y = size
    # Native Mittelpixel. Nichts verkleinern, weichzeichnen, entrauschen oder nachschärfen.
    k = max(1, (x+w-1)//w, (y+h-1)//h)
    # Erst schneiden, dann zu kleine Bilder blockweise vergrößern. Nur als Vorprobe.
    a, b = (w*k-x)//2, (h*k-y)//2
    r, s = a//k, b//k
    part = im.crop((r, s, (a+x+k-1)//k, (b+y+k-1)//k))
    if k > 1:
        part = part.resize((part.width*k, part.height*k), Image.Resampling.NEAREST)
        part = part.crop((a%k, b%k, a%k+x, b%k+y))
    clean = Image.frombytes("RGB", size, part.tobytes())
    _rahmen(clean)
    return clean, (w, h), k


def _png(im):
    out = io.BytesIO()
    im.save(out, format="PNG", optimize=False, compress_level=6)
    return out.getvalue()


def _kanten(y):
    return float((np.abs(np.diff(y, axis=0)).mean() + np.abs(np.diff(y, axis=1)).mean())/2)


def _werte(im, dateigroesse):
    rgb = np.asarray(im)
    y = (rgb @ np.array([.2126, .7152, .0722], np.float32))/255
    # Frequenz an 8er-Grenzen, über alle möglichen Phasen des Beschnitts.
    spitzen = []
    for axis in (0, 1):
        diff = abs(np.diff(y, axis=axis))
        verteilung = diff.mean(axis=1-axis)
        spitzen.append(max(verteilung[i::8].mean() for i in range(8)) - diff.mean())
    lap = (4*y[1:-1,1:-1] - y[:-2,1:-1] - y[2:,1:-1] - y[1:-1,2:] - y[1:-1,:-2])
    c = rgb.astype(np.uint32)
    merkmale = {
        "Dateigröße": dateigroesse,
        "Rauschen": float(np.median(abs(lap))),
        "Blockmuster": float(np.mean(spitzen)),
        "Schärfe": float(np.std(lap)),
        "Farbzahl": int(np.unique((c[:,:,0]<<16) + (c[:,:,1]<<8) + c[:,:,2]).size),
    }
    hsv = np.asarray(im.convert("HSV"), dtype=np.float32)/255
    werte = {}
    for typ, maske in (("Licht", y >= np.quantile(y, .75)),
                       ("Schatten", y <= np.quantile(y, .25))):
        sat = hsv[:,:,1][maske]
        zeiger = np.mean(sat * np.exp(2j*np.pi*hsv[:,:,0][maske]))
        werte[typ+"_Helligkeit"] = float(y[maske].mean())
        werte[typ+"_Sättigung"] = float(sat.mean())
        werte[typ+"_Farbton_grad"] = float(np.degrees(np.angle(zeiger)) % 360) if abs(zeiger) > .03 else None
    h, w = y.shape
    for name, feld in zip(("oben", "mitte", "unten"), np.array_split(y, 3)):
        werte[name+"_Feinheit"] = _kanten(feld)
        werte[name+"_Kontrast"] = float(np.std(feld))
    werte["Dunstindikator"] = float(np.percentile(rgb[:h//3].min(axis=2), 10)/255)
    bloecke = y[:h//16*16,:w//16*16].reshape(h//16, 16, w//16, 16)
    werte["strukturarmer_Anteil"] = float((bloecke.std(axis=(1,3)) < .02).mean())
    # Wiederkehrende Kanten in den Achsenrichtungen, Abstände 8 bis 64 Pixel.
    punkte = [0.]
    for m in (lap, lap.T):
        for d in range(8, min(65, m.shape[0]//2+1), 4):
            a, b = m[:-d:3, ::3], m[d::3, ::3]
            norm = float(np.sqrt(np.sum(a*a)*np.sum(b*b)))
            if norm > 1e-8:
                punkte.append(float(np.sum(a*b))/norm)
    werte["Wiederholung"] = max(punkte)
    return merkmale, werte


def _delta(zeichnung, foto):
    def abstand(name, a, b):
        if a is None or b is None:
            return None
        return float((a-b+180)%360-180 if name.endswith("_grad") else a-b)
    return {k: abstand(k, v, foto[k]) for k, v in zeichnung.items()}


def _selbsttest(daten):
    # Pro Zeile genau ein Paar, erst Zeichnung dann Foto.
    warnungen, ergebnisse = [], {}
    n = len(daten)
    if n < 2:
        warnungen.append("Nur ein Blick. Herkunftsklassifikation nicht belastbar.")
    for j, name in enumerate(("Breite", "Höhe", "Größe (Pixelpaar)", "Dateigröße der Quelle")):
        d, f = [{row[k][j] for row in daten} for k in ("z", "f")]
        if n >= 2 and ((len(d) == 1) != (len(f) == 1) or
                       (len(d) == len(f) == 1 and d != f)):
            warnungen.append(f"Quelle verrät möglicherweise Herkunft durch {name}.")
    felder = list(daten[0]["mz"])
    x = np.asarray([[row[k][f] for f in felder] for row in daten for k in ("mz", "mf")], float)
    klassen = np.tile([0, 1], n)
    orte = np.repeat([row["ort"] for row in daten], 2)
    gruppen = orte if len(set(orte)) > 1 else np.repeat(np.arange(n), 2)
    ergebnisse["Gruppierung"] = "Ort" if gruppen is orte else "Blick"
    if n < 2:
        return warnungen, ergebnisse
    # Jede Vorhersage auf einem ausgelassenen Ort (bei nur einem Ort auf einem
    # ausgelassenen Blick). Skalierung und Klassenmittel nur aus dem Trainingssatz.
    korrekt = np.zeros(len(felder)+1)
    for g in np.unique(gruppen):
        test = gruppen == g
        mittel = [x[(~test) & (klassen == i)].mean(0) for i in (0, 1)]
        skala = x[~test].std(0)
        diff = ((x[test] - (mittel[0]+mittel[1])/2) * (mittel[1]-mittel[0])
                / np.where(skala == 0, np.inf, skala**2))
        entscheid = np.column_stack((diff, diff.sum(1))) * (2*klassen[test,None]-1)
        korrekt += (entscheid > 0).sum(0) + .5*(entscheid == 0).sum(0)
    for name, quote in zip(felder + ["Kombination"], korrekt/(2*n)):
        ergebnisse[name] = float(quote)
        if quote >= .80:
            merkmal = name if name != "Kombination" else "Kombination aus " + ", ".join(felder)
            warnungen.append(f"Blindbilder trennbar über {merkmal} ({quote:.1%}).")
    # Separater Test für ein Leck, das vom Motiv überlagert wird. Die Vorzeichen
    # werden je Ansicht gezählt. Unter Austauschbarkeit ist die Zahl positiver
    # Unterschiede nach Ausschluss von Gleichständen binomialverteilt.
    signale = {}
    for j, name in enumerate(felder):
        delta = x[1::2, j] - x[::2, j]
        positiv, negativ = int((delta > 0).sum()), int((delta < 0).sum())
        m, k = positiv+negativ, min(positiv, negativ)
        if not m:
            continue
        if k * 2 == m:
            p = 1.
        else:
            term = total = 1
            for i in range(1, k+1):
                term = term * (m-i+1) // i
                total += term
            p = (2 * total) / (1 << m)
        signale[name] = {"foto_groesser": positiv, "zeichnung_groesser": negativ,
                         "gleich": n-m, "p_zweiseitig": p}
        if (p <= .01/len(felder) and
                (ergebnisse[name] >= .60 or max(positiv, negativ) >= .75*n)):
            warnungen.append(f"Paarweiser Herkunftshinweis {name} – Foto größer in "
                             f"{positiv}, Zeichnung größer in {negativ} von {n} Blicken.")
    ergebnisse["Paarvergleich"] = signale
    return warnungen, ergebnisse


def _serie(draw_dir, photo_dir, plan, seed, size, schreiben):
    if (not isinstance(plan, list) or not 1 <= len(plan) <= 499999 or
            type(seed) is not int or not isinstance(size, (list, tuple)) or len(size) != 2 or
            any(type(v) is not int or not 32 <= v <= 8192 for v in size)):
        raise ValueError("Zuordnung, Startwert oder Bildmaße ungültig")
    size = tuple(size)
    ids = list(range(1, 2*len(plan)+1))
    random.Random(seed).shuffle(ids)
    bilder, daten, hinweise, warnungen = [], [], [], []
    blicke, bekannt = set(), set()
    for i, eintrag in enumerate(plan):
        if not isinstance(eintrag, dict) or eintrag.get("geprueft") is not True:
            raise ValueError("Sichtprüfung fehlt. Blick, Maßstab, Personen, Rahmen, Datum und Schrift prüfen.")
        ort, blick = eintrag.get("ort"), eintrag.get("blick", str(i+1))
        alias = eintrag.get("alias", [])
        if (not isinstance(alias, list) or any(not isinstance(s, str) or not s.strip()
                                              for s in [ort, blick, *alias])):
            raise ValueError("Ort, Blick und Aliasnamen müssen gültige Texte sein")
        if (ort, blick) in blicke:
            raise ValueError("Doppelter Blick am selben Ort")
        blicke.add((ort, blick))
        kontrolle = eintrag.get("kontrolle", False)
        if type(kontrolle) is not bool:
            raise ValueError("kontrolle muss ein Wahrheitswert sein")
        datenpaar = {"ort": ort}
        werte = {"ort": ort, "blick": blick}
        for feld, root, art in (("zeichnung", draw_dir, "z"), ("foto", photo_dir, "f")):
            p = _quelle(root, eintrag.get(feld))
            im, (w,h), faktor = _sicht(p, size)
            if faktor > 1:
                warnungen.append(f"{ort}, {blick}, {feld} zu klein. Vergrößerung ×{faktor}, nur Vorprobe.")
            datei = _png(im)
            signatur = hashlib.sha256(datei).hexdigest()
            if signatur in bekannt:
                raise ValueError(f"Identische Bildpixel mehrfach verwendet ({ort}, {blick})")
            bekannt.add(signatur)
            name = f"{ids.pop():06d}.png"
            schreiben(name, datei)
            datenpaar[art] = (w, h, (w, h), p.stat().st_size)
            datenpaar["m"+art], werte[feld] = _werte(im, len(datei))
            bilder.append({"id": name, "ort": ort, "blick": blick, "alias": alias, "echt": art == "f",
                           "kontrolle": kontrolle, "sha256": signatur, "ursprung": hashlib.sha256(p.read_bytes()).hexdigest(),
                           "merkmale": datenpaar["m"+art]})
        werte["Zeichnung_minus_Foto"] = _delta(werte["zeichnung"], werte["foto"])
        hinweise.append(werte)
        # Absichtlich schwache Kontrollen dürfen die Diagnose nicht verfälschen.
        if not kontrolle:
            daten.append(datenpaar)
    if not daten:
        raise ValueError("Keine eigentlichen Testpaare")
    meldungen, pruefung = _selbsttest(daten)
    orte = sorted({row["ort"] for row in daten})
    if len(orte) > 1:
        pruefung["je_ort"] = {}
        for ort in orte:
            teil = [row for row in daten if row["ort"] == ort]
            if len(teil) >= 2:
                lokal, pruefung["je_ort"][ort] = _selbsttest(teil)
                meldungen.extend(f"{ort} – {w}" for w in lokal)
    return {"bilder": sorted(bilder, key=lambda b: b["id"]), "warnungen": warnungen + meldungen,
            "hinweise": hinweise, "selbsttest": pruefung, "seed": seed, "format": list(size)}


def _key_bytes(key):
    return json.dumps(key, sort_keys=True, indent=2, allow_nan=False, ensure_ascii=False).encode("utf-8")


def mix(draw_dir, photo_dir, plan, out, seed, size=(1024, 768)):
    """Erzeugt einen Blindsatz. Warnungen sperren die Abnahme."""
    out = Path(out)
    if out.is_symlink() or (out.exists() and (not out.is_dir() or any(out.iterdir()))):
        raise ValueError("Ziel muss neu oder leer sein")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        tmp = Path(temp)
        def speichern(name, datei):
            (tmp/name).write_bytes(datei)
        key = _serie(draw_dir, photo_dir, plan, seed, size, speichern)
        for meldung in key["warnungen"]:
            print("WARNUNG – KEINE FREIGABE –", meldung, file=sys.stderr)
        with (out/"key.json").open("xb") as f:
            os.chmod(f.name, 0o600)
            f.write(_key_bytes(key))
        blind = out/"blind"
        blind.mkdir()
        # In Losreihenfolge neu schreiben. Keine paarweise angelegte Dateireihenfolge.
        for b in key["bilder"]:
            p = blind/b["id"]
            p.write_bytes((tmp/b["id"]).read_bytes())
            os.utime(p, (946684800, 946684800))
    return key


def verify(draw_dir, photo_dir, plan, out, seed, size=(1024, 768)):
    """Vergleicht Schlüssel, Namensmenge und jedes einzelne Byte mit der Neuberechnung."""
    blind = Path(out)/"blind"
    privat = Path(out)/"key.json"
    if (blind.is_symlink() or not blind.is_dir() or privat.is_symlink() or
            not privat.is_file() or sorted(p.name for p in blind.iterdir()) !=
            [f"{i:06d}.png" for i in range(1, 2*len(plan)+1)]):
        raise ValueError("Unerwartete Namen, fehlende Datei oder Schlüssel im Blindordner")
    def vergleichen(name, datei):
        p = blind/name
        if (p.is_symlink() or not p.is_file() or p.stat().st_mtime_ns != 946684800000000000
                or datei != p.read_bytes()):
            raise ValueError(f"Bild, Zeitstempel, Metadaten oder Kompression verändert ({name})")
    key = _serie(draw_dir, photo_dir, plan, seed, size, vergleichen)
    if _key_bytes(key) != privat.read_bytes():
        raise ValueError("Schlüssel, Reihenfolge, Prüfwerte oder Quellen verändert")
    return key

# Auswertung. Nur die Versuchsleitung sieht diesen Teil und den Schlüssel.

_MIN_PAARE, _MIN_PRUEFER = 60, 12


def _wort(x, feld):
    if not isinstance(x, str) or not x.strip():
        raise ValueError(f"{feld} fehlt oder ist leer")
    return " ".join(unicodedata.normalize("NFC", x).casefold().split())


def _daten(key, answers):
    if (not isinstance(key, dict) or not isinstance(key.get("bilder"), list)
            or not key["bilder"] or not isinstance(key.get("warnungen"), list)):
        raise ValueError("Bildliste oder Selbstprüfung fehlt")
    if not isinstance(answers, list) or not answers:
        raise ValueError("Antwortliste fehlt oder ist leer")
    bilder, erwartet, gesehen, namen = {}, {}, set(), {}
    for b in key["bilder"]:
        if not isinstance(b, dict) or type(b.get("echt")) is not bool:
            raise ValueError("Ungültige Bildklasse im Schlüssel")
        i = _wort(b.get("id"), "Bild-ID")
        ort = _wort(b.get("ort"), "Ort")
        blick = _wort(b.get("blick", b["id"]), "Blick")
        s = (ort, blick, b["echt"])
        if i in bilder or s in gesehen:
            raise ValueError("Doppelte Bild-ID oder doppelter Blick einer Klasse")
        if not isinstance(b.get("alias", []), list):
            raise ValueError("Ortsalias muss eine Liste sein")
        gesehen.add(s)
        bilder[i] = b
        erwartet[i] = {ort} | {_wort(a, "Ortsalias") for a in b.get("alias", [])}
        for name in erwartet[i]:
            if name in {"?", "unbekannt", "unknown", "weiss nicht", "k.a.", "-"}:
                raise ValueError("Antwort für unbekannten Ort als Alias reserviert")
            if namen.setdefault(name, b["ort"]) != b["ort"]:
                raise ValueError("Ortsbezeichnung nicht eindeutig")
    antworten = defaultdict(dict)
    for a in answers:
        if not isinstance(a, dict) or type(a.get("echt")) is not bool:
            raise ValueError("echt muss true oder false sein")
        r = _wort(a.get("pruefer"), "Prüfer")
        i = _wort(a.get("id"), "Bild-ID")
        if i not in bilder or a["id"] != bilder[i]["id"]:
            raise ValueError("Unbekannte Bild-ID")
        if i in antworten[r]:
            raise ValueError(f"Doppelte Antwort von {r} für {i}")
        z = a.get("sicherheit")
        if type(z) is not int or not 0 <= z <= 100:
            raise ValueError("Sicherheit muss eine ganze Zahl von 0 bis 100 sein")
        antworten[r][i] = (a["echt"], _wort(a.get("ort"), "Ortsantwort") in erwartet[i],
                           z, _wort(a.get("grund"), "Grund"))
    for r, urteile in antworten.items():
        if urteile.keys() != bilder.keys():
            raise ValueError(f"Unvollständige Antworten von {r}")
    return bilder, antworten


def _bereich(x, gruppen):
    """Annäherung für gekreuzte Daten. Zeilen sind Prüfer, Spalten Bilder."""
    zeilen, spalten = x.shape
    if min(zeilen, len(gruppen)) < 2:
        return [0., 1.]
    p = float(x.mean())
    # Varianz des Mittelwerts aus Gruppenbeiträgen, auch bei ungleichen Größen.
    rest = x.mean(axis=0) - p
    g = len(gruppen)
    v = sum(float(rest[ix].sum())**2 for ix in gruppen) * g / ((g - 1) * spalten**2)
    v += float(x.mean(axis=1).var(ddof=1)) / zeilen
    # Konservative t-Faktoren am unteren Rand der jeweiligen Größenklasse.
    n = min(zeilen, g)
    z = 3.2 if n >= 12 else 4.7 if n >= 5 else 10 if n >= 3 else 64
    halb = z * math.sqrt(v)
    # Unabhängiges Wilson-Intervall als Mindestbreite, auch bei 0 oder 100 %.
    u = z*z / x.size
    mitte = (p + u / 2) / (1 + u)
    rand = math.sqrt(u * (p*(1-p) + u / 4)) / (1 + u)
    return [max(0., min(mitte-rand, p-halb)), min(1., max(mitte+rand, p+halb))]


def _auswertung(ids, bilder, antworten, warnungen, mehrere_orte=False):
    klasse = np.array([bilder[i]["echt"] for i in ids])
    zeilen = [[urteile[i] for i in ids] for urteile in antworten.values()]
    echt = np.array([[a[0] for a in z] for z in zeilen])
    ort = np.array([[a[1] for a in z] for z in zeilen])
    sicherheit = np.array([[a[2] for a in z] for z in zeilen])
    richtig = echt == klasse
    gruppen = [(bilder[i]["ort"], bilder[i].get("blick", i)) for i in ids]

    def statistik(maske):
        if not maske.any():
            return None
        h = defaultdict(list)
        ix = np.flatnonzero(maske)
        for k, j in enumerate(ix):
            h[gruppen[j][0] if mehrere_orte else gruppen[j]].append(k)
        roh = richtig[:, ix]
        erkannt = ort[:, ix]
        sicher = sicherheit[:, ix] >= 80
        gruende = Counter(z[j][3] for z in zeilen for j in ix)
        korrekt = Counter(z[j][3] for k, z in enumerate(zeilen) for j in ix if richtig[k, j])
        return {
            "bilder": len(ix), "pruefer": len(zeilen), "antworten": int(roh.size),
            "trefferquote": float(roh.mean()), "trefferbereich": _bereich(roh, h.values()),
            "ort_erkannt": float(erkannt.mean()), "ortsbereich": _bereich(erkannt, h.values()),
            "sicherheit_mittel": float(sicherheit[:, ix].mean()),
            "sichere_urteile": int(sicher.sum()),
            "sichere_trefferquote": float(roh[sicher].mean()) if sicher.any() else None,
            "gruende": dict(gruende.most_common(10)),
            "gruende_bei_treffern": dict(korrekt.most_common(10))
        }

    ergebnis = statistik(np.ones(len(ids), dtype=bool))
    sperren = []
    if warnungen:
        sperren.extend(warnungen)
    if any(v != 2 for v in Counter(gruppen).values()):
        sperren.append("Unvollständige Vergleichspaare")
    if len(set(gruppen)) < _MIN_PAARE or len(zeilen) < _MIN_PRUEFER:
        sperren.append(f"Mindestens {_MIN_PAARE} Blickpaare und {_MIN_PRUEFER} Prüfer nötig")
    for name, maske in (("foto", klasse), ("zeichnung", ~klasse)):
        teil = ergebnis[name] = statistik(maske)
        if not teil:
            sperren.append(f"{name} fehlt")
            continue
        if not .45 <= teil["trefferquote"] <= .55:
            sperren.append(f"{name} außerhalb 45 bis 55 %")
        # Eine gegensätzliche Tendenz zum Ja-Sagen kann im Paarmittel verschwinden.
        unten, oben = teil["trefferbereich"]
        if unten <= .35 or oben >= .65:
            sperren.append(f"{name} als eigene Klasse zu unsicher eingegrenzt")
        if teil["ort_erkannt"] < .80 or teil["ortsbereich"][0] < .70:
            sperren.append(f"{name} als Ort zu selten oder zu unsicher erkannt")
    lo, hi = ergebnis["trefferbereich"]
    if lo <= .4 or hi >= .6:
        sperren.append("Unterscheidbarkeit nicht eng genug um Zufallsniveau eingegrenzt")
    elif not lo <= .5 <= hi:
        sperren.append("Auch der kleine Gesamtunterschied schließt 50 % aus")
    if ergebnis["sichere_urteile"] >= 20 and not .35 <= ergebnis["sichere_trefferquote"] <= .65:
        sperren.append("Sichere Urteile verraten die Herkunft oder ihre Umkehrung")
    pruefer = {}
    for k, r in enumerate(antworten):
        q, rate = float(echt[k].mean()), float(richtig[k].mean())
        pruefer[r] = {"anteil_echt": q, "trefferquote": rate, "ort_erkannt": float(ort[k].mean())}
        if not .2 <= q <= .8:
            sperren.append(f"{r} antwortet zu einseitig")
        if not .30 < rate < .70:
            sperren.append(f"{r} trennt die Klassen deutlich, eventuell umgekehrt")
    if len(ids) >= 2*_MIN_PAARE and len({row.tobytes() for row in echt}) < len(zeilen):
        sperren.append("Identische Urteilsfolgen unter verschiedenen Prüfern")
    # Auffällige Einzelbilder dürfen im Mittel nicht verschwinden.
    enttarnt = [ids[j] for j in range(len(ids))
                if float((richtig[:, j] & (sicherheit[:, j] >= 80)).mean()) >= .85
                or (len(zeilen) >= _MIN_PRUEFER and richtig[:, j].all())]
    if enttarnt:
        sperren.append("Mindestens ein Bild mit hohem Trefferkonsens")
    ergebnis.update(einzelbilder=enttarnt, je_pruefer=pruefer, sperren=sperren,
                    bestanden=not sperren)
    return ergebnis


def score(key, answers):
    """Alle Personen müssen alle IDs genau einmal beurteilen. Keine Imputation."""
    bilder, antworten = _daten(key, answers)
    sets = defaultdict(list)
    kontroll_ids = []
    for i, b in bilder.items():
        if type(b.get("kontrolle", False)) is not bool:
            raise ValueError("Ungültige Kontrollmarkierung")
        if b.get("kontrolle"):
            kontroll_ids.append(i)
        else:
            sets[b["ort"]].append(i)
    if not sets:
        raise ValueError("Testbilder fehlen")
    paare = Counter((bilder[i]["ort"], bilder[i]["blick"]) for i in kontroll_ids)
    if any(n != 2 or ort in sets for (ort, blick), n in paare.items()):
        raise ValueError("Kontrollen brauchen vollständige Paare an separaten Orten")
    sperren = list(key["warnungen"])
    nachweis = {}
    if len(paare) < 12:
        sperren.append("Weniger als zwölf verdeckte Kontrollpaare")
    for person, urteile in antworten.items():
        zahlen = {}
        for klasse, name in ((True, "foto"), (False, "zeichnung")):
            richtig = sum(urteile[i][0] == klasse for i in kontroll_ids
                          if bilder[i]["echt"] == klasse)
            zahlen[name] = richtig
            if paare and richtig * 6 < len(paare) * 5:
                sperren.append(f"Kontrolle {person}, {name} verfehlt")
        nachweis[person] = zahlen
    test_ids = [i for i in bilder if not bilder[i].get("kontrolle")]
    orte = {ort: _auswertung(ids, bilder, antworten, sperren)
            for ort, ids in sets.items()}
    gesamt = _auswertung(test_ids, bilder, antworten, sperren, len(orte) > 1)
    if any(not teil["bestanden"] for teil in orte.values()):
        gesamt["sperren"].append("Mindestens ein Ort ohne Freigabe")
        gesamt["bestanden"] = False
    return {"gesamt": gesamt, "orte": orte, "warnungen": sperren,
            "kontrollpaare": len(paare), "kontrolltreffer": nachweis}


def _fenster(n, zaehler, nenner):
    """Exakte Binomialsumme über das geschlossene Intervall [45 %, 55 %]."""
    lo, hi = (45*n + 99)//100, 55*n//100
    a = zaehler
    b = nenner - a
    summand = math.comb(n, lo) * a**lo * b**(n-lo)
    s = 0
    for k in range(lo, hi+1):
        s += summand
        summand = summand * (n-k) * a // ((k+1) * b)
    return Decimal(s) / Decimal(nenner**n)


def risk_table():
    """Obergrenzen im Modell. Dezimaltexte erhalten auch extrem kleine Risiken."""
    rows = []
    with localcontext() as ctx:
        ctx.prec = 30
        for paare, r in ((2, 1), (4, 3), (10, 6), (30, 12), (60, 12), (60, 24),
                         (100, 12), (120, 24)):
            row = {"bilder": 2*paare, "pruefer": r,
                   "mindestens": paare >= _MIN_PAARE and r >= _MIN_PRUEFER}
            for p, a, b in (("75", 3, 4), ("90", 9, 10)):
                einzeln = _fenster(paare*r, a, b)
                row["nur_zeichnung"+p] = format(einzeln, ".5E")
                row["p"+p] = format(einzeln**2, ".5E")
                row["bild"+p] = format(_fenster(paare, a, b)**2, ".5E")
                row["paar"+p] = format(_fenster(paare, a, b), ".5E")
            rows.append(row)
    return rows

def _lese_json(datei):
    def eindeutig(paare):
        if len(dict(paare)) != len(paare):
            raise ValueError(f"Doppeltes JSON-Feld in {datei}")
        return dict(paare)
    return json.loads(Path(datei).read_text(encoding="utf-8"), object_pairs_hook=eindeutig)


def main():
    parser = argparse.ArgumentParser(description="Drohnen-Test. Nur lokal bei der Versuchsleitung ausführen.")
    sub = parser.add_subparsers(dest="aktion", required=True)
    sub.add_parser("risiko", help="Binomialrechnung für mehrere Stichproben")
    for aktion in ("mischen", "pruefen", "auswerten"):
        p = sub.add_parser(aktion)
        for arg in ("zeichnungen", "fotos", "plan", "ziel"):
            p.add_argument(arg, type=Path)
        p.add_argument("--seed", type=int, required=True, help="geheimer Startwert")
        p.add_argument("--format", type=int, nargs=2, default=(1024, 768), metavar=("BREITE", "HOEHE"))
        if aktion == "auswerten":
            p.add_argument("antworten", type=Path)
    a = parser.parse_args()
    if a.aktion == "risiko":
        ergebnis = risk_table()
    else:
        f = mix if a.aktion == "mischen" else verify
        key = f(a.zeichnungen, a.fotos, _lese_json(a.plan), a.ziel, a.seed, a.format)
        if a.aktion == "auswerten":
            ergebnis = score(key, _lese_json(a.antworten))
        else:
            ergebnis = {"bilder": len(key["bilder"]), "warnungen": key["warnungen"],
                        "selbsttest": key["selbsttest"]}
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError) as e:
        sys.exit(f"ABBRUCH – {e}")

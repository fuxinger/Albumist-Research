#!/usr/bin/env python3
"""Teil 48. python3 rechnung.py [zahlen.json] [--kurz] [--bestand ../drohnentest/fotos.json]
Tests mit python3 rechnung.py --test.
Nur lokale Arithmetik. Die Tests verwenden die mitgelieferte Standarddatei.
Alle Speicherangaben dezimal. Keine Annahme über Bilder pro tatsächlicher Reise.
"""
import argparse
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
import json
from math import ceil, isfinite, log, log1p
from pathlib import Path
import unittest

DATEI = Path(__file__).with_name("zahlen.json")


def lesen(pfad=DATEI):
    return json.loads(pfad.read_text(encoding="utf-8"))


def positiv(x, ganz=False):
    if (type(x) not in (int, float) or not isfinite(x) or x <= 0
            or (ganz and type(x) is not int)):
        raise ValueError(f"Positive {'ganze ' if ganz else ''}Zahl erwartet, erhalten {x!r}")
    return x


def grenzen(p, h):
    """Fréchet-Schranken für gleiche Randanteile, dazwischen Unabhängigkeit."""
    positiv(h, True)
    if not 0 <= p <= 1:
        raise ValueError("Anteil außerhalb [0,1]")
    return [round(100 * x, 6) for x in (max(0, 1 - h * (1 - p)), p ** h, p)]


def pakete(anzahl, ids, mb):
    """Gleichmäßig nach Stückzahl. Jedes Element steht für ein ganzes Paket."""
    if anzahl == ids == 0:
        return []
    positiv(ids, True)
    positiv(anzahl, True)
    if ids > anzahl:
        raise ValueError("Leere Pakete")
    q, r = divmod(anzahl, ids)
    return [(q + (i < r)) * mb for i in range(ids)]


def sekunden(mb, rate):
    return round(8 * mb / positiv(rate), 6)


def preis(gb, g):
    wert = max(0, ceil(gb) - g["P1_frei_gb"]) * Decimal(g["P1_usd_gb_monat"])
    return str(wert.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def dez(x):
    wert = Decimal(str(x))
    if not wert.is_finite() or wert < 0:
        raise ValueError("Nichtnegativer Preis oder Speicherwert erwartet")
    return wert


def cent(x):
    return str(x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def sicherung(s, gb):
    """Kosten einer Kopie und angenommener Rücklesungen im 30-Tage-Beispiel."""
    tage = dez(positiv(s["P2_tage"]))
    kurz = dez(positiv(s["belegt_tage_kurz"]))
    if kurz > tage:
        raise ValueError("Belegung länger als der Abrechnungszeitraum")
    menge = dez(gb) + dez(s["weitere_gb"])
    preis30 = max(0, menge - dez(s["P2_frei_gb"])) * dez(s["P2_usd_tb"]) / 1000
    abruf = menge * dez(s["vollstaendige_abrufe"])

    def transfer(dauer):
        frei = menge * dez(s["P2_abruf_faktor"]) * dauer / tage
        extra = max(Decimal(0), abruf - frei)
        return {"zusatz_gb": float(extra), "zusatz_usd": cent(extra * dez(s["P2_abruf_usd_gb"]))}

    return {"gb": float(menge), "speicher_usd": cent(preis30),
            "speicher_perioden_usd": cent(preis30 * positiv(s["perioden"], True)),
            "abruf_normal": transfer(tage), "abruf_kurz": transfer(kurz)}


def probe(s):
    def teil(name, tarif):
        z = s[name]
        stundensatz = (dez(z[tarif]) + dez(s["S4_euro_ip_h"]) +
                       dez(positiv(z["platte_gb"])) * dez(s["S3_euro_gb_h"]))
        return stundensatz * dez(positiv(z["stunden"]))
    cpu, gpu = teil("cpu", "S1_euro_h"), teil("gpu", "S2_euro_h")
    return {"cpu": cent(cpu), "gpu": cent(gpu), "zusammen": cent(cpu + gpu)}


def abnahme(a):
    """Einseitig, null Fehler. Gleichzeitige Schranke per Summenregel."""
    p, konf = a["erfolg"], a["vertrauen"]
    k = positiv(len(a["gruppen"]), True)
    if not (0 < p < 1 and 0 < konf < 1 and len(set(a["gruppen"])) == k
            and a["fehlertoleranz"] == 0):
        raise ValueError("Getrennte Gruppen, gültige Anteile und Nullfehler-Test erforderlich")
    if positiv(a["mindestens_stimmen"], True) > positiv(a["blind_personen"], True):
        raise ValueError("Mehr Stimmen als Personen")
    n = ceil((log1p(-konf) - log(k)) / log(p))
    stimmen = 2 * positiv(a["R15_personen"], True)
    test = stimmen * positiv(a["R15_paare"], True)
    kontrolle = stimmen * positiv(a["R15_kontrollen"], True)
    return {"testurteile": test, "kontrollurteile": kontrolle, "antworten": test + kontrolle,
            "gruppen": k, "reisen_je_gruppe": n, "reisen": n * k,
            "fehlergrenze": k * p**n, "mit_einer_weniger": k * p**(n - 1)}


def nachweise(d, katalog):
    """R16. Ausschließlich Anzahlen aus dem öffentlichen Begleitverzeichnis."""
    ziel = positiv(d["master"]["abnahme"]["R15_paare"], True)
    auswahl = [*katalog["ziele"], *(x for x in katalog["lose"] if x["auswahl"] is True)]
    mengen = [len(eintrag["fotos"]) for eintrag in auswahl]
    return {"orte": len(mengen), "nachweise": sum(mengen), "hoechstens": max(mengen, default=0),
            "mit_genug_nachweisen": sum(n >= ziel for n in mengen),
            "fehlend_mindestens_ohne_kontrollen": sum(max(0, ziel - n) for n in mengen)}


def master(d, r):
    v, g, a, m = (d[k] for k in ("vorlage_R1", "grenzen", "annahmen", "master"))
    w, k = m["welt"], m["kaggle"]
    n, z = v["gegenden"], r["zutaten_gesamt_gb"]
    ids = positiv(w["anzahl_ids"], True)
    anteil, nenner = (positiv(x, True) for x in w["I12_ersparnis_anteil"])
    if anteil >= nenner or not w["pakete_gb"]:
        raise ValueError("Packziel oder Versuchsstufen ungültig")
    szenarien = []
    for gb in w["pakete_gb"]:
        rest = dez(positiv(gb)) - dez(w["bibliothek_gb"]) - dez(w["ausserhalb_gb"])
        if rest <= 0:
            raise ValueError("Kein Platz für die untersuchten Gegenden")
        mb = 1000 * gb + a["grundwelt_mb"]
        szenarien.append({
            "apple_gb": gb, "gb_je_id_im_mittel": gb / ids,
            "summen_und_erste_einreichung_ok": (ids <= min(g["A1_pakete"], g["A2_je_einreichung"])
                                                 and gb <= g["A1_gb"]),
            "installation_mb": mb, "sekunden": {str(rate): sekunden(mb, rate) for rate in a["mbit_s"]},
            "staende_mb_ohne_zusatz": mb * positiv(w["gleichzeitige_staende"], True),
            "regionen_gb": float(rest), "mittel_max_mb": float(rest * 1000 / n),
            "faktor_zu_zutaten": float(dez(z) / rest),
            "volle_reisen_gemessen_prozent": None
        })
    b = positiv(k["halte_im_block"], True)
    h = [b * x / 60 for x in r["lokal"]["min_je_halt"]]
    aus = [x * b / 1000 for x in v["halt_mb"]]
    if (positiv(k["zeitbudget_h"]) > positiv(k["K2_cpu_h"]) or
            positiv(k["ausgabebudget_gb"]) > positiv(k["K8_ausgabe_gb"])):
        raise ValueError("Kaggle-Budget über veröffentlichter Grenze")
    nach_packen = dez(z) * (nenner - anteil) / nenner
    return {
        "G": szenarien,
        "nach_vereinfachtem_packziel_gb": float(nach_packen),
        "darueber_gb": float(max(0, nach_packen - dez(g["A1_gb"]))),
        "bloecke": {"anzahl": ceil(n * a["orte_je_gegend"] / b),
                    "vierkernstunden_pro_vollem_block": h, "ergebnis_gb": aus,
                    "im_modell_innerhalb": (max(h) <= k["zeitbudget_h"] and
                                            max(aus) <= k["ausgabebudget_gb"]),
                    "zutaten_ueber_privatem_limit_gb": max(0, z - k["K7_private_gb"])},
        "archiv_inklusive": [sicherung(m["sicherung"], x) for x in v["bestand_gb"]],
        "archiv_plus_zutaten": [sicherung(m["sicherung"], dez(x) + dez(z)) for x in v["bestand_gb"]],
        "probe_euro": probe(m["probe"]), "abnahme": abnahme(m["abnahme"])
    }


def rechne(d):
    v, g, a = d["vorlage_R1"], d["grenzen"], d["annahmen"]
    h, n = positiv(a["beispiel_halte"], True), positiv(v["gegenden"], True)
    for k in ("A1_gb", "A1_pakete", "A2_je_einreichung", "A7_app_gb"):
        positiv(g[k], True)
    if not a["mbit_s"] or h not in a["halte"] or h > n:
        raise ValueError("Datenrate oder Beispielreise fehlt")
    if not 0 <= a["startreserve_s"] < g["I1_start_s"] or a["ballast_prozent"] < 0:
        raise ValueError("Zeitreserve oder Aufschlag ungültig")
    budget = g["I1_start_s"] - a["startreserve_s"]
    for k in ("halt_mb", "zeichnen_min", "umrechnen_min", "bestand_gb"):
        if len(v[k]) != 2 or not 0 < v[k][0] <= v[k][1]:
            raise ValueError(k)
    for k in ("nacht_min", "arbeitsschritt_s", "grundwelt_mb", "rezept_mb", "paketfaktor"):
        positiv(a[k])
    positiv(a["geraete"], True)
    z = positiv(v["zutat_mb"])
    m = positiv(a["orte_je_gegend"], True)
    p = {0: 0.0, **{int(k): x / 100 for k, x in v["rang_tage_prozent"].items()}}
    if any(not 0 <= x <= 1 for x in p.values()) or sorted(p.values()) != [p[k] for k in sorted(p)]:
        raise ValueError("Die Rangtabelle muss steigen")
    gesamt = v["tage_gesamt_prozent"] / 100
    minuten = [x + y for x, y in zip(v["zeichnen_min"], v["umrechnen_min"])]
    limit = g["A1_gb"]
    faktor = a["paketfaktor"]
    def zeiten(mb):
        return {str(rate): [sekunden(x, rate) for x in mb] for rate in a["mbit_s"]}

    def anteile(x):
        return {str(j): grenzen(x, j) for j in a["halte"]}

    def reise(mb):
        return {"mb": mb, "sekunden": zeiten(mb),
                "gb_bei_beispielgeraeten": [x * a["geraete"] / 1000 for x in mb]}

    basis = a["grundwelt_mb"]
    ganz = [n * m * x / 1000 for x in v["halt_mb"]]
    result = {
        "hinweis": "Prozent je Haltzahl = untere Schranke, unabhängig, obere Schranke. "
                   "Gleiche angenommene Randanteile. Rein rechnerisch nach Qualitätsfreigabe. "
                   "Alle Größenpaare sind Szenarien klein/groß, keine Messintervalle.",
        "konflikt_rang_gesamt": any(k <= n and x > gesamt for k, x in p.items()),
        "grundwelt": reise([basis]),
        "app_rest_ungepackt_mb": g["A7_app_gb"] * 1000 - basis,
        "zutaten_gesamt_gb": n * z / 1000,
        "fertig_extrapoliert_gb": ganz,
        "bestand_ueber_apple_gb_falls_vergleichbar": [max(0, x - limit) for x in v["bestand_gb"]],
        "max_mb_je_gegend_bei_apple": limit * 1000 / n,
        "vorarbeit_rechnerstunden_alle_orte": [n * m * x / 60 for x in minuten],
        "preisvergleich_usd_monat": [preis(x, g) for x in v["bestand_gb"]],
        "anteile_aller_raenge": {str(k): anteile(x) for k, x in p.items() if k},
        "netzbudget_mb": {str(r): budget * positiv(r) / 8 for r in a["mbit_s"]},
        "lokal": {
            "min_je_halt": minuten,
            "min_reise_seriell": [h * x for x in minuten],
            "nur_zeichnen_min_reise": [h * x for x in v["zeichnen_min"]],
            "beschleunigung_bei_lokalen_zutaten": [60 * h * x / budget for x in minuten],
            "beschleunigung_nacht": [h * x / a["nacht_min"] for x in minuten],
            "nacht_schritte_max": int(a["nacht_min"] * 60 // a["arbeitsschritt_s"]),
            "ausgabe_mb": [h * x for x in v["halt_mb"]]
        }
    }
    for name, weg in d["varianten"].items():
        f, b = weg["fertig_bis"], weg["zutaten_bis"]
        if not (0 <= f <= b <= n and f in p and b in p):
            raise ValueError(f"{name}: nur belegte Ränge, keine Interpolation")
        fest = weg.get("fest", False)
        ids = weg["fertig_pakete"] + weg["zutaten_pakete"]
        positiv(ids, True)
        summen, gross, einzel = [], [], []
        for x in v["halt_mb"]:
            packs = pakete(f * m, weg["fertig_pakete"], x * faktor)
            packs += pakete(b - f, weg["zutaten_pakete"], z * faktor)
            packs.sort(reverse=True)
            summen.append(round(sum(packs) / 1000, 9))
            gross.append(sum(packs[:h]))
            einzel.append(packs[0])
        stress = [round(x * (1 + a["ballast_prozent"] / 100), 9) for x in summen]
        # „Kalt“ = sofort aus lokal abspielbarem Bestand nach Installation.
        # Die Zeitspalte misst separat, wie lange ein fehlender Download braucht.
        result[name] = {
            "anbieter_gb": summen, "ids": ids,
            "einreichungen_mindestens": ceil(ids / g["A2_je_einreichung"]),
            "platz_ok": [ids <= g["A1_pakete"] and x <= limit for x in summen],
            "stress_gb": stress,
            "stress_ok": [ids <= g["A1_pakete"] and x <= limit for x in stress],
            "groesstes_paket_mb": einzel,
            "installation_mit_basis": reise(
                [basis + (1000 * x if fest else 0) for x in summen]),
            "zusatz_je_reise_max": reise([0, 0] if fest else gross),
            "kalt_prozent": anteile(p[f] if fest else 0),
            "fertig_bei_vorrat_prozent": anteile(p[f]),
            "warm_mit_lokalem_bau_prozent": anteile(p[b]),
            "vorarbeit_fertige_rechnerstunden": [f * m * x / 60 for x in minuten]
        }
    result["C"] = {
        "anbieter_gb": v["bestand_gb"], "startquote_bestaetigt": False,
        "zusatz_je_reise": reise([h * x for x in v["halt_mb"]]),
        "kalt_prozent": anteile(0), "warm_wenn_verfuegbar_prozent": anteile(gesamt)
    }
    raster = positiv(a["raster_seite"], True) ** 2 * positiv(a["byte_pro_punkt"], True)
    result["F"] = {"bytes_raster": raster, "bytes_rest": a["rezept_mb"] * 1_000_000 - raster,
                   "meter_je_zelle": 1000 * a["breite_km_beispiel"] / a["raster_seite"],
                   "installation_mit_basis": reise([basis + n * a["rezept_mb"]]),
                   "rezept_faktor": z / a["rezept_mb"], "volle_naehe_prozent": anteile(0)}
    pilot = a["pilot"]
    mb = [x * positiv(pilot["orte"], True) * faktor for x in v["halt_mb"]]
    result["pilot"] = {"paket": reise(mb), "installation_mit_basis": reise(
                           [basis + x * pilot["pakete"] for x in mb]), "innerhalb_ziel": max(mb) <= pilot["max_mb"],
                       "vorarbeit_min": [x * pilot["orte"] * pilot["pakete"] for x in minuten]}
    result["master"] = master(d, result)
    return result


def kurz(d, r):
    """Vergleich wie im Plan, mit frei wählbarem Reise- und Netzszenario."""
    h = str(d["annahmen"]["beispiel_halte"])

    def zahl(x):
        return f"{x:.3f}".rstrip("0").rstrip(".").replace(".", ",")

    def spanne(xs):
        return "–".join(dict.fromkeys(zahl(x) for x in xs))

    yield f"{h} Halte, volle Güte nur als Modell mit unabhängigen Halten."
    if r["konflikt_rang_gesamt"]:
        yield "Achtung: Gesamtanteil und Rangtabelle passen nicht zusammen."
    for k in sorted([*d["varianten"], "C"]):
        v = r[k]
        fest = d["varianten"].get(k, {}).get("fest", False)
        art = "Installation inkl. Grundwelt" if fest else "zusätzlich bei Bedarf"
        if k == "C":
            netz, warm = v["zusatz_je_reise"], v["warm_wenn_verfuegbar_prozent"]
            status = "Startquote offen"
        else:
            netz = v["installation_mit_basis" if fest else "zusatz_je_reise_max"]
            warm = v["warm_mit_lokalem_bau_prozent"]
            status = "passt" if all(v["platz_ok"]) else "Budget prüfen!"
        zeit = ", ".join(f"{rate} Mbit/s → {spanne(s)} s" for rate, s in netz["sekunden"].items())
        yield (f"{k} · {spanne(v['anbieter_gb'])} GB ({status}) · {spanne(netz['mb'])} MB "
               f"{art} · {zeit} · sofort {zahl(v['kalt_prozent'][h][1])} %, "
               f"vorbereitet {zahl(warm[h][1])} %")
    yield f"F · Fernsicht samt Grundwelt {spanne(r['F']['installation_mit_basis']['mb'])} MB"
    yield f"Eigenbau seriell am Vergleichsrechner {spanne(r['lokal']['min_reise_seriell'])} min"
    m = r["master"]
    for s in m["G"]:
        zeit = ", ".join(f"{r} Mbit/s → {zahl(x)} s" for r, x in s["sekunden"].items())
        status = "im Summenbudget" if s["summen_und_erste_einreichung_ok"] else "Grenze prüfen!"
        yield (f"G · {zahl(s['apple_gb'])} GB ({status}) · {zahl(s['installation_mb'])} MB inkl. Basis · "
               f"{zeit} · höchstens Ø {zahl(s['mittel_max_mb'])} MB je Gegend · Güte ungemessen")
    b, t = m["bloecke"], m["abnahme"]
    yield (f"{b['anzahl']} Blöcke · voll je {spanne(b['vierkernstunden_pro_vollem_block'])} "
           f"Vergleichsstunden · {spanne(b['ergebnis_gb'])} GB Ergebnis")
    for name in ("archiv_inklusive", "archiv_plus_zutaten"):
        preise = "–".join(s["speicher_usd"] for s in m[name])
        yield f"{name} · {preise} USD Speicher je {d['master']['sicherung']['P2_tage']} Tage"
    yield f"Übertragung bei später Belegung · {m['archiv_inklusive'][-1]['abruf_kurz']['zusatz_usd']} USD (oberes Beispiel)"
    yield f"Probe außerhalb · {m['probe_euro']['zusammen']} EUR vor Steuern"
    yield (f"Vorschlag · {t['antworten']} Bildantworten je Sitzung · separater Techniktest "
           f"{t['gruppen']} × {t['reisen_je_gruppe']} = {t['reisen']} Reisen ohne Fehler")
    if "bestand" in r:
        yield f"R16 · {r['bestand']}"


class Tests(unittest.TestCase):
    def setUp(self):
        self.d = lesen()
        self.r = rechne(self.d)

    def test_rangkonflikt(self):
        self.assertTrue(self.r["konflikt_rang_gesamt"])
        self.assertEqual(self.r["C"]["warm_wenn_verfuegbar_prozent"]["1"][1], 98)

    def test_groessen(self):
        self.assertEqual(self.r["zutaten_gesamt_gb"], 323.4)
        self.assertEqual(self.r["fertig_extrapoliert_gb"], [343, 519.4])
        self.assertEqual(self.r["bestand_ueber_apple_gb_falls_vergleichbar"], [200, 500])

    def test_anteile(self):
        self.assertEqual(grenzen(.9, 3), [70, 72.9, 90])
        self.assertEqual(grenzen(.23, 3), [0, 1.2167, 23])
        self.assertEqual(grenzen(.96, 1), [96, 96, 96])
        self.assertEqual(grenzen(0, 6), [0, 0, 0])
        self.assertEqual(grenzen(1, 6), [100, 100, 100])

    def test_volle_pakete(self):
        self.assertEqual(pakete(7, 3, 10), [30, 20, 20])
        self.assertEqual(self.r["A"]["zusatz_je_reise_max"]["mb"], [1575, 2385])
        self.assertEqual(self.r["B"]["zusatz_je_reise_max"]["sekunden"]["20"], [990, 990])
        self.assertEqual(self.r["D"]["zusatz_je_reise_max"]["mb"], [2871, 2871])

    def test_mischung(self):
        self.assertEqual(self.r["D"]["anbieter_gb"], [167, 185])
        self.assertEqual(self.r["D"]["stress_ok"], [True, False])
        self.assertEqual(self.r["D"]["fertig_bei_vorrat_prozent"]["3"][1], 34.3)
        self.assertEqual(self.r["D"]["warm_mit_lokalem_bau_prozent"]["3"][1], 88.4736)

    def test_lokal(self):
        self.assertEqual(self.r["lokal"]["min_je_halt"], [12, 19])
        self.assertEqual(self.r["lokal"]["beschleunigung_bei_lokalen_zutaten"], [180, 285])
        self.assertEqual(self.r["lokal"]["beschleunigung_nacht"], [2.4, 3.8])

    def test_installation(self):
        self.assertEqual(self.r["E"]["installation_mit_basis"]["mb"], [2250, 3150])
        self.assertEqual(self.r["E"]["zusatz_je_reise_max"]["mb"], [0, 0])
        self.assertEqual(self.r["E"]["einreichungen_mindestens"], 1)
        self.assertEqual(self.r["A"]["einreichungen_mindestens"], 20)
        self.assertEqual(self.r["E"]["kalt_prozent"]["3"][1], 1.2167)
        self.assertEqual(self.r["F"]["installation_mit_basis"]["mb"], [2460])

    def test_raster(self):
        self.assertEqual(self.r["F"]["bytes_rest"], 3392)
        self.assertEqual(self.r["F"]["bytes_raster"], 196608)
        self.assertEqual(self.r["F"]["meter_je_zelle"], 195.3125)
        self.assertEqual(self.r["pilot"]["installation_mit_basis"]["mb"], [675, 765])

    def test_cloud(self):
        self.assertEqual(self.r["C"]["zusatz_je_reise"]["sekunden"]["100"], [8.4, 12.72])
        self.assertEqual(self.r["preisvergleich_usd_monat"], ["7.22", "12.77"])
        self.assertEqual(preis(10, self.d["grenzen"]), "0.00")

    def test_variation(self):
        d = deepcopy(self.d)
        d["annahmen"]["orte_je_gegend"] = 2
        r = rechne(d)
        self.assertEqual(r["A"]["platz_ok"], [False, False])
        self.assertEqual(r["B"]["anbieter_gb"], [165, 165])
        self.assertEqual(r["D"]["anbieter_gb"], [202, 238])
        d["grenzen"]["A1_pakete"] = 199
        self.assertFalse(any(rechne(d)["B"]["platz_ok"]))

    def test_ein_paket_nur_einmal(self):
        d = deepcopy(self.d)
        d["varianten"]["A"]["fertig_pakete"] = 1
        self.assertEqual(rechne(d)["A"]["zusatz_je_reise_max"]["mb"], [105000, 159000])

    def test_kurz(self):
        ansicht = list(kurz(self.d, self.r))
        self.assertTrue(any("3150 MB" in zeile and "1,217 %" in zeile for zeile in ansicht))
        self.assertTrue(any("Startquote offen" in zeile for zeile in ansicht))

    def test_ungueltig(self):
        for fn in (lambda: sekunden(1, 0), lambda: grenzen(1.1, 3),
                   lambda: pakete(2, 3, 1), lambda: grenzen(.3, 0)):
            with self.assertRaises(ValueError):
                fn()
        for k, x in [("startreserve_s", 15), ("mbit_s", []), ("orte_je_gegend", 0)]:
            d = deepcopy(self.d)
            d["annahmen"][k] = x
            with self.assertRaises(ValueError):
                rechne(d)

    def test_welt(self):
        m = self.r["master"]
        self.assertEqual(m["nach_vereinfachtem_packziel_gb"], 215.6)
        self.assertEqual(m["darueber_gb"], 15.6)
        self.assertEqual([x["installation_mb"] for x in m["G"]], [12500, 24500, 48500])
        self.assertEqual([x["staende_mb_ohne_zusatz"] for x in m["G"]], [25000, 49000, 97000])
        self.assertEqual([x["sekunden"]["20"] for x in m["G"]], [5000, 9800, 19400])
        self.assertEqual([x["sekunden"]["100"] for x in m["G"]], [1000, 1960, 3880])
        self.assertTrue(all(x["volle_reisen_gemessen_prozent"] is None for x in m["G"]))
        self.assertAlmostEqual(m["G"][0]["faktor_zu_zutaten"], 32.34)

    def test_packen_und_geraete(self):
        w = self.d["master"]["welt"]
        w.update(pakete_gb=[200, 201], I12_ersparnis_anteil=[1, 2])
        r = rechne(self.d)["master"]
        self.assertEqual([x["summen_und_erste_einreichung_ok"] for x in r["G"]], [True, False])
        self.assertEqual(r["nach_vereinfachtem_packziel_gb"], 161.7)
        self.assertEqual(r["darueber_gb"], 0)

    def test_speicherreserve(self):
        w = self.d["master"]["welt"]
        w.update(ausserhalb_gb=5, anzahl_ids=11)
        g = rechne(self.d)["master"]["G"][0]
        self.assertFalse(g["summen_und_erste_einreichung_ok"])
        self.assertAlmostEqual(g["mittel_max_mb"], 5000 / 9800)
        w["ausserhalb_gb"] = 10
        with self.assertRaises(ValueError):
            rechne(self.d)

    def test_bloecke(self):
        b = self.r["master"]["bloecke"]
        self.assertEqual(b["anzahl"], 409)
        self.assertEqual(b["vierkernstunden_pro_vollem_block"], [4.8, 7.6])
        self.assertTrue(b["im_modell_innerhalb"])
        self.d["master"]["kaggle"]["halte_im_block"] = 50
        self.assertFalse(rechne(self.d)["master"]["bloecke"]["im_modell_innerhalb"])

    def test_b2(self):
        m = self.r["master"]
        self.assertEqual([v["speicher_usd"] for v in m["archiv_inklusive"]], ["2.71", "4.80"])
        self.assertEqual([v["speicher_usd"] for v in m["archiv_plus_zutaten"]], ["4.96", "7.04"])
        self.assertEqual(m["archiv_inklusive"][1]["abruf_normal"]["zusatz_usd"], "0.00")
        self.assertEqual(m["archiv_inklusive"][1]["abruf_kurz"]["zusatz_usd"], "6.30")
        s = self.d["master"]["sicherung"]
        self.assertEqual(sicherung(s, 10)["speicher_usd"], "0.00")
        s["vollstaendige_abrufe"] = 4
        self.assertEqual(sicherung(s, 700)["abruf_normal"]["zusatz_usd"], "7.00")

    def test_probe(self):
        self.assertEqual(self.r["master"]["probe_euro"],
                         {"cpu": "0.67", "gpu": "8.56", "zusammen": "9.24"})

    def test_stichprobe(self):
        a = self.r["master"]["abnahme"]
        self.assertEqual((a["reisen_je_gruppe"], a["reisen"]), (505, 4040))
        self.assertLessEqual(a["fehlergrenze"], .05)
        self.assertGreater(a["mit_einer_weniger"], .05)
        self.assertEqual((a["testurteile"], a["kontrollurteile"], a["antworten"]), (4800, 1152, 5952))
        self.d["master"]["abnahme"]["fehlertoleranz"] = 1
        with self.assertRaises(ValueError):
            rechne(self.d)

    def test_katalog(self):
        x = {"ziele": [{"fotos": [1] * 101}],
             "lose": [{"auswahl": True, "fotos": [1]}, {"auswahl": False, "fotos": [2]}],
             "zusatz": [{"fotos": [3]}]}
        r = nachweise(self.d, x)
        self.assertEqual((r["nachweise"], r["mit_genug_nachweisen"]), (102, 1))
        self.assertEqual(r["fehlend_mindestens_ohne_kontrollen"], 99)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datei", nargs="?", type=Path, default=DATEI)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--kurz", action="store_true", help="nur der Vergleich, sonst alle Werte als JSON")
    parser.add_argument("--bestand", type=Path, help="optionale Belegzählung aus Teil 47 (R16)")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=[__file__], verbosity=2)
    else:
        daten = lesen(args.datei)
        ausgabe = rechne(daten)
        if args.bestand:
            ausgabe["bestand"] = nachweise(daten, lesen(args.bestand))
        if args.kurz:
            print(*kurz(daten, ausgabe), sep="\n")
        else:
            print(json.dumps(ausgabe, ensure_ascii=False, indent=2))

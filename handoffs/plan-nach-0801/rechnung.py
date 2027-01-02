#!/usr/bin/env python3
"""Teil 48. python3 rechnung.py [zahlen.json] [--kurz] oder python3 rechnung.py --test.
Nur lokale Arithmetik. Die Tests verwenden die mitgelieferte Standarddatei.
Alle Speicherangaben dezimal. Keine Annahme über Bilder pro tatsächlicher Reise.
"""
import argparse
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
import json
from math import ceil, isfinite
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datei", nargs="?", type=Path, default=DATEI)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--kurz", action="store_true", help="nur der Vergleich, sonst alle Werte als JSON")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=[__file__], verbosity=2)
    else:
        daten = lesen(args.datei)
        ausgabe = rechne(daten)
        if args.kurz:
            print(*kurz(daten, ausgabe), sep="\n")
        else:
            print(json.dumps(ausgabe, ensure_ascii=False, indent=2))

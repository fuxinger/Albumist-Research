#!/usr/bin/env python3
"""App-Testkampagnen auf GitHub-Linux (A137-VERBUND/r1, Fuchs 15.12.2026 05:07 ChatGPT-Chat, 05:11/05:15 Claude-Strang).

Rechnet die Zufallsmediatheken der App (`RandomLibraryTests`, Regeln 1 bis 7) für neue Seed-Bereiche auf
`ubuntu-24.04` (x64) und `ubuntu-24.04-arm`. Nur künstliche Daten: jede Mediathek entsteht im Test aus ihrem Seed.
Kampagnen sind nie ein Tor (E30-49); ein roter Seed ist ein Befund für den Bau-Strang.

Befehle (der Ablauf `.github/workflows/kampagne-linux.yml` ruft sie auf):
  plan        Matrix aus disjunkten Bereichen je Architektur (ab Seed 100.001, A137: Oracle rechnet 2.001 bis ~32.000)
  rechnen     einen Bereich in Blöcken rechnen, je Block `swift test --filter RandomLibraryTests`, Ergebnis als JSON;
              mit --a148 N danach die ersten N Seeds des Bereichs auch durch die A148-Regeln (LibraryPropertyTests,
              LibraryRuleTests; Fable-Prüfung des Testplans 16.12.2026, B4), eigene Zeilen im Befund
  auswerten   alle Ergebnisse zusammenfassen und die Gegenprobe planen (rote Seeds auf der anderen Architektur)
  befund      Ergebnisse und Gegenprobe einstufen (ChatGPT A137-Gegenprüfung F1 @0b30249):
              rot auf einer Architektur = Befund „unbestätigt“, rot auf beiden = „bestätigt“, nur eine rot = „nur <arch>“
              (Architektur-Befund, nie verworfen). Rechnerfehler (Bau, Absturz der Maschine, kein Ergebnis) getrennt.

Die Regressions-Seeds der App laufen in jedem Block mit (Schalter ALBUMIST_STRESS_FIRST_SEED, bis zum Bau-PR Z218/Z219
über den Patch k2-erster-seed, danach in der App selbst); sie zählen je Architektur nur einmal. `rechnen` liest die Liste
aus dem geprüften App-Stand und vermerkt sie im Ergebnis, weil der Bau sie erweitert (16314 mit Z218/Z219).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import resource
import subprocess
import sys
import time
from pathlib import Path

SCHEMA = "a137-kampagne-linux/1"
ERSTER_ERLAUBT = 100_001  # GitHub-Linux getrennt von Oracle-K2 (2.001 bis ~32.000) und dem A136-Pilot (2.001 bis 2.300)
REGRESSIONEN = (230, 582, 967, 1667, 1830)  # Stand c923e8e; nur Ersatz für Ergebnisse ohne eigene Liste
REGRESSIONEN_ZEILE = re.compile(r"static let regressions(?:\s*:\s*\[Int\])?\s*=\s*\[(?P<liste>[^\]]*)\]")
LAEUFER = {"x64": "ubuntu-24.04", "arm": "ubuntu-24.04-arm"}
ANDERE = {"x64": "arm", "arm": "x64"}
MAX_JE_JOB = 10_000
MAX_JOBS_JE_ARCH = 4
MAX_GEGENPROBE = 20
GENERATOR = (
    "Tests/AlbumistEngineTests/RandomLibraryTests.swift",
    "Tests/AlbumistEngineTests/LoadTests.swift",
    "Sources/AlbumistTestSupport/Fixtures.swift",
)

# Swift Testing, echte Ausgabe von Swift 6.4.3 (gespeichert in tests/daten/kampagne-*-swift643.log):
#   ✘ Test everyRuleHoldsForARandomLibrary(seed:) recorded an issue with 1 argument seed → 100005 at …: Expectation failed: …
#   ✘ Test everyRuleHoldsForARandomLibrary(seed:) with 15 test cases failed after 4.766 seconds with 2 issues.
#   ✔ Test everyRuleHoldsForARandomLibrary(seed:) with 25 test cases passed after 6.888 seconds.
#   ✔ Test run with 1 test in 1 suite passed after 6.889 seconds.
ROTER_FALL = re.compile(r"✘ Test .*? with \d+ arguments? seed → (?P<seed>\d+)\b")
FAELLE = re.compile(r"[✔✘] Test everyRuleHoldsForARandomLibrary\(seed:\) with (?P<n>\d+) test cases? (?:passed|failed)")
LAUF_GRUEN = re.compile(r"✔ Test run with \d+ tests? in \d+ suites? passed after")
HAENGER = re.compile(r"^TEST_HANG (?P<name>.+) running for (?P<s>\d+) s$")
# A148-Regeln: dieselbe Ausgabe von Swift Testing, aber zehn Tests je Seed; ein roter Fall nennt Test und Seed.
A148_FILTER = "LibraryPropertyTests|LibraryRuleTests"
A148_ROT = re.compile(r"✘ Test (?P<test>\w+)\(seed:\) recorded an issue with \d+ arguments? seed → (?P<seed>\d+)\b")
A148_FAELLE = re.compile(r"[✔✘] Test (?P<test>\w+)\(seed:\) with (?P<n>\d+) test cases? (?:passed|failed)")
MAX_A148_JE_JOB = 2_000
ABSTURZ = re.compile(r"Fatal error|Crash|signal (?:4|5|6|11)\b|Illegal instruction|Segmentation fault|💣")


def plan(erster: int, je_job: int, jobs_je_arch: int, architekturen: str) -> list[dict]:
    if erster < ERSTER_ERLAUBT:
        raise SystemExit(f"erster Seed {erster} < {ERSTER_ERLAUBT}: dieser Bereich gehört Oracle (A137)")
    if not 1 <= je_job <= MAX_JE_JOB:
        raise SystemExit(f"Seeds je Job {je_job} nicht in 1 bis {MAX_JE_JOB}")
    if not 1 <= jobs_je_arch <= MAX_JOBS_JE_ARCH:
        raise SystemExit(f"Jobs je Architektur {jobs_je_arch} nicht in 1 bis {MAX_JOBS_JE_ARCH}")
    arches = {"beide": ["x64", "arm"], "x64": ["x64"], "arm": ["arm"]}.get(architekturen)
    if arches is None:
        raise SystemExit(f"Architekturen „{architekturen}“ unbekannt (beide, x64, arm)")
    eintraege, start = [], erster
    for arch in arches:
        for _ in range(jobs_je_arch):
            eintraege.append({"arch": arch, "runner": LAEUFER[arch], "erster": start, "anzahl": je_job, "liste": ""})
            start += je_job
    return eintraege


def bloecke(erster: int, anzahl: int, block: int, liste: list[int]) -> list[tuple[int, int]]:
    if liste:
        return [(seed, 1) for seed in liste]
    return [(s, min(block, erster + anzahl - s)) for s in range(erster, erster + anzahl, block)]


def lies_block(text: str, exit_code: int) -> dict:
    """Stuft einen Block nach seinem Log ein. Nie grün ohne die grüne Abschlusszeile von Swift Testing."""
    rote = sorted({int(m.group("seed")) for m in ROTER_FALL.finditer(text)})
    zeilen = [z for z in text.splitlines() if z.lstrip().startswith(("✘", "↳"))][:60]
    haenger = [m.group("name") for z in text.splitlines() if (m := HAENGER.match(z.strip()))]
    gruen, faelle = LAUF_GRUEN.search(text), FAELLE.search(text)
    if exit_code == 124 or haenger:
        status = "haenger"  # App-Befund (swift_test_watch.py), nie wiederholt bis grün
    elif exit_code == 0 and gruen and not rote:
        status = "gruen"
    elif rote:
        status = "rot"
    elif ABSTURZ.search(text):
        status = "absturz"  # App-Befund ohne Seed: der Testprozess ist abgestürzt
    else:
        status = "rechnerfehler"  # kein verwertbares Ergebnis: Maschine, Bau, Abbruch
    return {"status": status, "exit": exit_code, "faelle": int(faelle.group("n")) if faelle else None, "rote_seeds": rote, "haenger": haenger,
            "zeilen": zeilen}


def lies_a148(text: str, exit_code: int) -> dict:
    """Stuft einen A148-Block ein. Nie grün ohne die grüne Abschlusszeile und ohne gezählte Fälle."""
    rote = sorted({(m.group("test"), int(m.group("seed"))) for m in A148_ROT.finditer(text)})
    zaehler = list(A148_FAELLE.finditer(text))
    faelle = sum(int(m.group("n")) for m in zaehler)
    zeilen = [z for z in text.splitlines() if z.lstrip().startswith(("✘", "↳"))][:60]
    haenger = [m.group("name") for z in text.splitlines() if (m := HAENGER.match(z.strip()))]
    if exit_code == 124 or haenger:
        status = "haenger"
    elif exit_code == 0 and LAUF_GRUEN.search(text) and not rote and faelle:
        status = "gruen"
    elif rote:
        status = "rot"
    elif ABSTURZ.search(text):
        status = "absturz"
    else:
        status = "rechnerfehler"  # auch: kein A148-Test gefunden (Filter oder App-Stand ohne die Suiten)
    return {"status": status, "exit": exit_code, "faelle": faelle, "tests": sorted({m.group("test") for m in zaehler}),
            "rote": [{"test": t, "seed": s} for t, s in rote], "haenger": haenger, "zeilen": zeilen}


def app_regressionen(app: Path) -> list[int] | None:
    """Die Regressions-Seeds, wie sie im geprüften App-Stand stehen; None, wenn die Zeile nicht zu finden ist."""
    try:
        text = (app / GENERATOR[0]).read_text(encoding="utf-8")
    except OSError:
        return None
    m = REGRESSIONEN_ZEILE.search(text)
    if not m:
        return None
    ohne_kommentar = "\n".join(z.split("//", 1)[0] for z in m.group("liste").splitlines())
    return [int(s) for s in re.findall(r"\d+", ohne_kommentar)]


def regressionen(e: dict) -> set[int]:
    return set(e.get("regressionen") or REGRESSIONEN)


def git_blob(app: Path, pfad: str) -> str | None:
    r = subprocess.run(["git", "hash-object", pfad], cwd=app, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def rechnen(args) -> int:
    app, aus = Path(args.app).resolve(), Path(args.aus).resolve()
    aus.mkdir(parents=True, exist_ok=True)
    liste = [int(s) for s in args.liste.split(",") if s.strip()] if args.liste else []
    if len(liste) > MAX_GEGENPROBE:
        raise SystemExit(f"höchstens {MAX_GEGENPROBE} Seeds in der Liste")
    if not liste and args.erster < ERSTER_ERLAUBT:
        raise SystemExit(f"erster Seed {args.erster} < {ERSTER_ERLAUBT}")
    if not 0 <= args.a148 <= MAX_A148_JE_JOB:
        raise SystemExit(f"--a148 zwischen 0 und {MAX_A148_JE_JOB}")
    watch = app / ".github" / "scripts" / "swift_test_watch.py"
    ergebnis = {
        "schema": SCHEMA, "art": "gegenprobe" if liste else "bereich", "arch": args.arch, "maschine": platform.machine(),
        "kerne": os.cpu_count(), "app_commit": args.app_commit, "patch_sha256": args.patch_sha256, "patch": args.patch,
        "regressionen": app_regressionen(app),
        "generator": {p: git_blob(app, p) for p in GENERATOR}, "breite": args.breite,
        "erster": None if liste else args.erster, "anzahl": len(liste) if liste else args.anzahl, "liste": liste,
        "lauf": os.environ.get("GITHUB_RUN_ID"), "versuch": os.environ.get("GITHUB_RUN_ATTEMPT"), "bloecke": [],
    }
    for erster, anzahl in bloecke(args.erster, args.anzahl, args.block, liste):
        log = aus / f"block-{args.arch}-{erster}.log"
        env = dict(os.environ, ALBUMIST_STRESS_FIRST_SEED=str(erster), ALBUMIST_STRESS_SEEDS=str(anzahl),
                   SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=str(args.breite))
        befehl = [sys.executable, str(watch), "--minutes", str(args.minuten), "--quiet", "--log", str(log), "--",
                  "swift", "test", "--skip-build", "--filter", "RandomLibraryTests"]
        start = time.monotonic()
        code = subprocess.run(befehl, cwd=app, env=env).returncode
        sekunden = round(time.monotonic() - start, 1)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
        block = {"erster": erster, "anzahl": anzahl, "sekunden": sekunden,
                 "max_rss_mb_bisher": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024),
                 **lies_block(text, code)}
        ergebnis["bloecke"].append(block)
        print(f"BLOCK {args.arch} {erster}+{anzahl}: {block['status']} in {sekunden} s, Fälle {block['faelle']}, "
              f"rot {block['rote_seeds']}", flush=True)
        if block["status"] == "rechnerfehler" and len(ergebnis["bloecke"]) >= 2 and \
                ergebnis["bloecke"][-2]["status"] == "rechnerfehler":
            print("Zwei Rechnerfehler nacheinander: Job hört auf, Rest bleibt ungerechnet", flush=True)
            break
    ziel = aus / f"ergebnis-{args.arch}-{ergebnis['erster'] or 'liste'}.json"
    ziel.write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.a148 and not liste:  # erst nach dem Haupt-Ergebnis: bricht der Job hier ab, bleibt jenes erhalten
        ergebnis["a148"] = a148_rechnen(args, app, aus, watch)
        ziel.write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0  # das Urteil fällt in „befund“; ein roter Seed macht diesen Job nicht rot


def a148_rechnen(args, app: Path, aus: Path, watch: Path) -> dict:
    """Die ersten --a148 Seeds des Bereichs durch die A148-Regeln, in Blöcken, mit Zeitgrenze für den ganzen Teil."""
    a148 = {"erster": args.erster, "anzahl": args.a148, "schrumpfen_sekunden": args.a148_schrumpfen,
            "minuten_gesamt": args.a148_minuten_gesamt, "abgebrochen_bei": None, "bloecke": []}
    funde = aus / f"a148-funde-{args.arch}"
    funde.mkdir(parents=True, exist_ok=True)  # der Test schreibt jeden Fund als JSON hierher (Lauf 23: fehlte)
    beginn = time.monotonic()
    for erster, anzahl in bloecke(args.erster, args.a148, args.a148_block, []):
        if time.monotonic() - beginn > args.a148_minuten_gesamt * 60:
            a148["abgebrochen_bei"] = erster
            print(f"A148 {args.arch}: Zeitgrenze {args.a148_minuten_gesamt} min erreicht, Rest ab {erster} ungerechnet",
                  flush=True)
            break
        log = aus / f"a148-{args.arch}-{erster}.log"
        env = dict(os.environ, ALBUMIST_PROPERTY_FIRST_SEED=str(erster), ALBUMIST_PROPERTY_SEEDS=str(anzahl),
                   ALBUMIST_PROPERTY_SHRINK_SECONDS=str(args.a148_schrumpfen),
                   ALBUMIST_PROPERTY_FINDINGS=str(funde),
                   SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=str(args.breite))
        befehl = [sys.executable, str(watch), "--minutes", str(args.minuten), "--quiet", "--log", str(log), "--",
                  "swift", "test", "--skip-build", "--filter", A148_FILTER]
        start = time.monotonic()
        code = subprocess.run(befehl, cwd=app, env=env).returncode
        sekunden = round(time.monotonic() - start, 1)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
        block = {"erster": erster, "anzahl": anzahl, "sekunden": sekunden, **lies_a148(text, code)}
        a148["bloecke"].append(block)
        rot = [f"{r['test']}@{r['seed']}" for r in block["rote"]]
        print(f"A148 {args.arch} {erster}+{anzahl}: {block['status']} in {sekunden} s, Fälle {block['faelle']}, rot {rot}",
              flush=True)
        if block["status"] == "rechnerfehler" and len(a148["bloecke"]) >= 2 and \
                a148["bloecke"][-2]["status"] == "rechnerfehler":
            print("A148: zwei Rechnerfehler nacheinander, Rest bleibt ungerechnet", flush=True)
            break
    return a148


def lade(verzeichnis: Path, art: str) -> list[dict]:
    return [e for p in sorted(Path(verzeichnis).rglob("ergebnis-*.json"))
            if (e := json.loads(p.read_text(encoding="utf-8"))).get("schema") == SCHEMA and e.get("art") == art]


def zusammenfassen(ergebnisse: list[dict]) -> dict:
    je_arch: dict[str, dict] = {}
    for e in ergebnisse:
        a = je_arch.setdefault(e["arch"], {"neue_seeds": 0, "neue_seeds_gruen_geprueft": 0, "rot": set(),
                                           "regression_rot": set(), "haenger": [], "absturz": [], "rechnerfehler": [],
                                           "sekunden": 0.0, "max_rss_mb": 0, "a148_verlangt": 0, "a148_geprueft": 0,
                                           "a148_faelle": 0, "a148_rot": set(), "a148_haenger": [], "a148_absturz": [],
                                           "a148_rechnerfehler": [], "a148_sekunden": 0.0})
        x = e.get("a148") or {}
        a["a148_verlangt"] += x.get("anzahl", 0)
        for b in x.get("bloecke", []):
            a["a148_faelle"] += b["faelle"]
            a["a148_sekunden"] += b["sekunden"]
            a["a148_rot"].update(f"{r['test']}@{r['seed']}" for r in b["rote"])
            if b["status"] in ("gruen", "rot"):
                a["a148_geprueft"] += b["anzahl"]
            else:
                a[f"a148_{b['status']}"].append(f"{b['erster']}+{b['anzahl']}")
        for b in e["bloecke"]:
            neue = list(range(b["erster"], b["erster"] + b["anzahl"])) if e["art"] == "bereich" else []
            a["neue_seeds"] += len(neue)
            a["sekunden"] += b["sekunden"]
            a["max_rss_mb"] = max(a["max_rss_mb"], b["max_rss_mb_bisher"])
            for s in b["rote_seeds"]:
                (a["regression_rot"] if s in regressionen(e) and s not in neue else a["rot"]).add(s)
            if b["status"] in ("gruen", "rot"):  # verwertbares Ergebnis: jeder nicht rote neue Seed ist grün geprüft
                a["neue_seeds_gruen_geprueft"] += len([x for x in neue if x not in b["rote_seeds"]])
            else:
                a[b["status"]].append(f"{b['erster']}+{b['anzahl']}")
    for a in je_arch.values():
        a["rot"], a["regression_rot"] = sorted(a["rot"]), sorted(a["regression_rot"])
        a["a148_rot"], a["a148_sekunden"] = sorted(a["a148_rot"]), round(a["a148_sekunden"], 1)
        a["sekunden"] = round(a["sekunden"], 1)
        a["faelle_je_sekunde"] = round(a["neue_seeds"] / a["sekunden"], 2) if a["sekunden"] else None
    return je_arch


def auswerten(args) -> int:
    je_arch = zusammenfassen(lade(Path(args.verzeichnis), "bereich"))
    gegenprobe = []
    for arch, a in sorted(je_arch.items()):
        seeds = (a["rot"] + a["regression_rot"])[:MAX_GEGENPROBE]
        if seeds:
            andere = ANDERE[arch]
            gegenprobe.append({"arch": andere, "runner": LAEUFER[andere], "erster": 0, "anzahl": 0,
                               "liste": ",".join(map(str, seeds))})
    ausgabe = os.environ.get("GITHUB_OUTPUT")
    zeile = f"gegenprobe={json.dumps(gegenprobe)}\nhat_gegenprobe={'ja' if gegenprobe else 'nein'}\n"
    if ausgabe:
        with open(ausgabe, "a", encoding="utf-8") as f:
            f.write(zeile)
    print(zeile, end="")
    return 0


def befund(args) -> int:
    verzeichnis = Path(args.verzeichnis)
    je_arch = zusammenfassen(lade(verzeichnis, "bereich"))
    gegen = lade(verzeichnis, "gegenprobe")
    gegen_rot: dict[str, set] = {}
    gegen_gruen: dict[str, set] = {}
    for e in gegen:
        rot = gegen_rot.setdefault(e["arch"], set())
        geprueft = gegen_gruen.setdefault(e["arch"], set())
        for b in e["bloecke"]:
            if b["status"] in ("gruen", "rot"):  # nur ein verwertbares Ergebnis zählt als geprüft
                rot.update(b["rote_seeds"])
                geprueft.update({b["erster"], *regressionen(e)})
    for arch in gegen_gruen:
        gegen_gruen[arch] -= gegen_rot[arch]
    funde = []
    alle_regressionen = set().union(*(regressionen(e) for e in lade(verzeichnis, "bereich") + gegen))
    for arch, a in sorted(je_arch.items()):
        andere = ANDERE[arch]
        for s in a["rot"] + a["regression_rot"]:
            if s in gegen_rot.get(andere, set()):
                stufe = "bestätigt"
            elif s in gegen_gruen.get(andere, set()):
                stufe = f"nur {arch}"
            else:
                stufe = "unbestätigt"
            funde.append({"seed": s, "arch": arch, "stufe": stufe, "regression": s in alle_regressionen})
    a148_funde = [{"fall": f, "arch": arch} for arch, a in sorted(je_arch.items()) for f in a["a148_rot"]]
    app_befund = bool(funde) or bool(a148_funde) or any(
        a["haenger"] or a["absturz"] or a["a148_haenger"] or a["a148_absturz"] for a in je_arch.values())
    a148_verlangt = any(a["a148_verlangt"] for a in je_arch.values())
    a148_luecke = any(a["a148_geprueft"] < a["a148_verlangt"] for a in je_arch.values())
    rechner = any(a["rechnerfehler"] for a in je_arch.values()) or not je_arch
    # Ergebnisse vor dem Feld „patch“ hatten den Patch immer angewendet.
    patch = sorted({e.get("patch") or "angewendet" for e in lade(verzeichnis, "bereich") + gegen})
    gesamt = {"schema": SCHEMA, "je_arch": je_arch, "funde": funde, "app_befund": app_befund,
              "rechnerfehler": rechner, "ergebnisse": len(lade(verzeichnis, "bereich")), "gegenproben": len(gegen),
              "patch": patch, "a148_funde": a148_funde, "a148_luecke": a148_luecke}
    Path(args.aus).write_text(json.dumps(gesamt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    zeilen = ["## A137 Kampagne Linux (RandomLibraryTests)", "",
              "| Architektur | neue Seeds | davon grün geprüft | rot | Regression rot | Hänger | Absturz | "
              "Rechnerfehler | Sekunden | Fälle/s | max. RSS MB |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for arch, a in sorted(je_arch.items()):
        zeilen.append(f"| {arch} | {a['neue_seeds']} | {a['neue_seeds_gruen_geprueft']} | {a['rot'] or '—'} | "
                      f"{a['regression_rot'] or '—'} | {a['haenger'] or '—'} | {a['absturz'] or '—'} | "
                      f"{a['rechnerfehler'] or '—'} | {a['sekunden']} | {a['faelle_je_sekunde']} | {a['max_rss_mb']} |")
    zeilen += ["", "Funde: " + (", ".join(f"Seed {f['seed']} ({f['arch']}, {f['stufe']})" for f in funde) or "keine")]
    zeilen.append("Startwert-Patch: " + (", ".join(patch) or "—"))
    if a148_verlangt:
        zeilen += ["", "## A148-Regeln (LibraryPropertyTests, LibraryRuleTests; ohne Gegenprobe)", "",
                   "| Architektur | Seeds verlangt | geprüft | Fälle | rot (Test@Seed) | Hänger | Absturz | "
                   "Rechnerfehler | Sekunden |", "|---|---|---|---|---|---|---|---|---|"]
        for arch, a in sorted(je_arch.items()):
            zeilen.append(f"| {arch} | {a['a148_verlangt']} | {a['a148_geprueft']} | {a['a148_faelle']} | "
                          f"{a['a148_rot'] or '—'} | {a['a148_haenger'] or '—'} | {a['a148_absturz'] or '—'} | "
                          f"{a['a148_rechnerfehler'] or '—'} | {a['a148_sekunden']} |")
        zeilen += ["", "A148-Funde: " + (", ".join(f"{f['fall']} ({f['arch']})" for f in a148_funde) or "keine")]
    zeilen.append("Urteil: " + ("BEFUND für den Bau-Strang" if app_befund else
                                "RECHNERFEHLER, kein Urteil über die App" if rechner else
                                "grün; A148 nicht vollständig geprüft" if a148_luecke else "grün"))
    text = "\n".join(zeilen) + "\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text)
    return 1 if app_befund or rechner else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="befehl", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--erster", type=int, required=True)
    pl.add_argument("--je-job", type=int, required=True)
    pl.add_argument("--jobs-je-arch", type=int, required=True)
    pl.add_argument("--architekturen", required=True)
    r = sub.add_parser("rechnen")
    r.add_argument("--app", required=True)
    r.add_argument("--aus", required=True)
    r.add_argument("--arch", choices=sorted(LAEUFER), required=True)
    r.add_argument("--app-commit", required=True)
    r.add_argument("--patch-sha256", required=True)
    r.add_argument("--patch", choices=("angewendet", "uebersprungen"), required=True,
                   help="ob der Lauf den Startwert-Patch anwandte oder die App den Schalter schon hatte")
    r.add_argument("--erster", type=int, default=0)
    r.add_argument("--anzahl", type=int, default=0)
    r.add_argument("--liste", default="")
    r.add_argument("--block", type=int, default=1000)
    r.add_argument("--breite", type=int, default=4)
    r.add_argument("--minuten", type=int, default=25)
    r.add_argument("--a148", type=int, default=0, help="Seeds je Job zusätzlich durch die A148-Regeln (0 = aus)")
    r.add_argument("--a148-block", type=int, default=25)
    r.add_argument("--a148-schrumpfen", type=int, default=20, help="Sekunden zum Verkleinern je rotem Fall")
    r.add_argument("--a148-minuten-gesamt", type=int, default=45, help="Zeitgrenze für den ganzen A148-Teil")
    a = sub.add_parser("auswerten")
    a.add_argument("--verzeichnis", required=True)
    b = sub.add_parser("befund")
    b.add_argument("--verzeichnis", required=True)
    b.add_argument("--aus", required=True)
    args = p.parse_args(argv)
    if args.befehl == "plan":
        matrix = plan(args.erster, args.je_job, args.jobs_je_arch, args.architekturen)
        zeile = f"matrix={json.dumps(matrix)}\n"
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                f.write(zeile)
        print(zeile, end="")
        return 0
    return {"rechnen": rechnen, "auswerten": auswerten, "befund": befund}[args.befehl](args)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Dauertest je App-Stand (Fuchs 21.12.2026, E30-101 „Ja, beides“): die neuen Arten von Mediatheken der App
(`LibraryKindTests`), ChatGPTs A141-Mediatheken und, über `kampagne_linux.py`, die alten Zufalls-Mediatheken.

Vorher bestellte `kampagne-dauer.yml` ohne Ende neue Seeds der alten Art für denselben App-Code; nach rund 3,5 Millionen
Seeds fanden sie nichts mehr. Jetzt gibt es je App-Stand genau einen Lauf: Der Stand ist der Fingerabdruck des Codes,
den diese Tests ausführen (`stand`), er steht im Titel des Laufs, und `bestellen` bestellt keinen Stand zweimal.
Kampagnen sind nie ein Tor (E30-49). Nur ausgedachte Mediatheken aus öffentlichen Ortsdaten; die Logs sind öffentlich.

Befehle:
  stand      Fingerabdruck des App-Codes aus den Git-Bäumen (GitHub-API, ohne Checkout)
  bestellen  entscheidet, ob für diesen Stand ein Lauf bestellt wird, und mit welcher Laufnummer
  plan       Matrix wie `kampagne_linux.py plan`, je Job dazu die Seeds der Arten und der A141-Mediatheken
  rechnen    beides in einem Job: Arten in Blöcken, unerklärte rote Fälle noch einmal einzeln und verkleinert, dann A141
  befund     alle Jobs zusammen: je Art gerechnet, grün, bekannt rot (`bekannt.json`), unerklärt rot, nicht gemessen

Ein roter Fall ist „bekannt“, wenn `bekannt.json` Regel, Art und Text einer offenen Befundnummer nennt und die Frist
nicht abgelaufen ist. Bekannte Fälle stehen mit ihrer Zahl im Befund und machen ihn nicht rot. Die App meldet je
Mediathek die erste gebrochene Regel; eine bekannt rote Mediathek ist also nur bis zu dieser Regel geprüft.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kampagne_linux as alt  # noqa: E402

SCHEMA = "e30-101-dauertest/1"
ARTEN = ("clock", "route", "long", "sparse", "years", "move", "backToBack", "weekends", "foreign", "wrongClock", "bursts",
         "twoHomes", "justMoved")
ARTEN_DATEI = "Tests/AlbumistEngineTests/LibraryKindTests+Libraries.swift"
TEST = "LibraryKindTests/everyKindOfLibraryKeepsTheRules"
# Der Code, den diese Tests ausführen. Ändert sich nur die Oberfläche (App/), ein Test oder ein Text, bleibt der Stand.
CODE = ("AlbumistCore", "AlbumistEngine", "AlbumistStore")
MAX_BESTELLUNGEN = 2  # ein abgebrochener Lauf darf einmal nachbestellt werden
JE_STAND_JE_ART = 800  # so viele Mediatheken je Art verlangt der volle Umfang (Übergabe vom 21.12.2026)
ERSTER_ARTEN, ERSTER_A141, ERSTER_ALT = 1_001, 1_000, 10_000_001
# KIND|<Art>|<Seed>|<Regel oder ok>|<Sekunden> s|home found|<Beschreibung>|<Text>
ZEILE = re.compile(r"^KIND\|(?P<art>\w+)\|(?P<seed>\d+)\|(?P<regel>\w+)\|(?P<s>\d+) s\|home (?P<zuhause>found|asked)\|"
                   r"(?P<beschreibung>[^|]*)\|(?P<text>.*)$", re.M)
FERTIG = re.compile(r"[✔✘━] Test run with [1-9]\d* tests? in \d+ suites? (?:passed|failed) after")
TITEL = re.compile(r"Stand (?P<stand>[0-9a-f]{12}/\w+) · Lauf (?P<nr>\d+)")


# MARK: Stand und Bestellung

def fingerabdruck(wurzel: dict, quellen: dict) -> str:
    """Zwölf Zeichen aus den Baum-Prüfsummen von Kern, Analyse und Speicher und den festen Paketversionen."""
    teile = {e["path"]: e["sha"] for e in quellen["tree"] if e["path"] in CODE}
    if set(teile) != set(CODE):
        raise SystemExit(f"App-Ordner fehlen: {sorted(set(CODE) - set(teile))}")
    teile |= {e["path"]: e["sha"] for e in wurzel["tree"] if e["path"] == "Package.resolved"}
    return hashlib.sha256(json.dumps(teile, sort_keys=True).encode()).hexdigest()[:12]


def im_fenster(stunde: int, fenster: list[int] | None) -> bool:
    """`fenster` [von, bis) in Stunden UTC, auch über Mitternacht; ohne Fenster immer."""
    if not fenster:
        return True
    von, bis = fenster
    return von <= stunde < bis if von < bis else stunde >= von or stunde < bis


def entscheiden(laeufe: list[dict], stand: str, heute: str, stunde: int = 0, fenster: list[int] | None = None) -> dict:
    """Ob für diesen Stand bestellt wird. `laeufe`: die Läufe von `kampagne-linux.yml`, neueste zuerst."""
    def nein(grund: str) -> dict:
        return {"bestellen": False, "grund": grund}

    if heute > "2027-01-06":
        return nein("A137 endet am 06.01.2027")
    if any(lauf["status"] != "completed" for lauf in laeufe):
        return nein("ein Lauf rechnet oder wartet noch; danach kommt der dann neueste Stand dran")
    eigene = [(m, lauf) for lauf in laeufe if (m := TITEL.search(lauf.get("display_title") or ""))]
    gleich = [lauf for m, lauf in eigene if m["stand"] == stand]
    if any(lauf["conclusion"] in ("success", "failure") for lauf in gleich):
        return nein(f"Stand {stand} ist schon gerechnet")
    if len(gleich) >= MAX_BESTELLUNGEN:
        return nein(f"Stand {stand} wurde schon {len(gleich)}-mal ohne Ergebnis bestellt")
    if len(laeufe) >= 2 and all(kaputt(lauf) for lauf in laeufe[:2]):
        return nein("die letzten zwei Läufe endeten nach unter 20 Minuten ohne Erfolg (kaputter Stand?)")
    if not im_fenster(stunde, fenster):
        return nein(f"Stand {stand} ist neu, wartet aber bis {fenster[0]} Uhr UTC: Am Tag haben die Macs der Bau-Strecke Vorfahrt (E30-242)")
    return {"bestellen": True, "grund": f"Stand {stand} ist neu", "lauf_nr": 1 + max((int(m["nr"]) for m, _ in eigene), default=0)}


def kaputt(lauf: dict) -> bool:
    zeit = [dt.datetime.fromisoformat(lauf[k].replace("Z", "+00:00")) for k in ("run_started_at", "updated_at")]
    return lauf["conclusion"] != "success" and (zeit[1] - zeit[0]).total_seconds() < 1_200


def plan(erster: int, je_job: int, jobs_je_arch: int, architekturen: str, lauf_nr: int, arten: int, a141: int) -> list[dict]:
    """Jeder Lauf bekommt neue Seeds: die Laufnummer verschiebt die Bereiche, je Job schließen sie aneinander an."""
    if lauf_nr < 1 or not 0 <= arten <= 200 or not 0 <= a141 <= 300:
        raise SystemExit(f"Laufnummer {lauf_nr}, Arten je Job {arten} (0 bis 200) oder A141 je Job {a141} (0 bis 300)")
    matrix = alt.plan(erster, je_job, jobs_je_arch, architekturen)
    for i, eintrag in enumerate(matrix):
        platz = (lauf_nr - 1) * len(matrix) + i
        eintrag |= {"arten_erster": ERSTER_ARTEN + platz * arten, "arten": arten,
                    "a141_erster": ERSTER_A141 + platz * a141, "a141": a141}
    return matrix


# MARK: Rechnen

def arten_der_app(app: Path) -> list[str]:
    """Die Arten, die der geprüfte App-Stand kennt: Eine neue Art ist sofort dabei, und eine, die er noch nicht kennt, macht
    den Block nicht zum Rechnerfehler (die App übergeht unbekannte Namen, dann fehlten Fälle)."""
    m = re.search(r"\benum Kind\b[^{]*\{(.*?)^    \}", (app / ARTEN_DATEI).read_text(encoding="utf-8"), re.S | re.M)
    arten = re.findall(r"^\s+case (\w+)\s*$", m.group(1), re.M) if m else []
    if not arten:
        raise SystemExit(f"Keine Arten in {ARTEN_DATEI} gefunden")
    return arten


def lies_arten(text: str, exit_code: int, erwartet: int) -> dict:
    """Ein Block der Arten. Nie grün ohne die Abschlusszeile von Swift Testing und ohne alle erwarteten Mediatheken."""
    faelle = [m.groupdict() for m in ZEILE.finditer(text)]
    rot = [{"art": f["art"], "seed": int(f["seed"]), "regel": f["regel"], "text": f["text"][:400],
            "mediathek": f["beschreibung"][:200]}
           for f in faelle if f["regel"] != "ok"]
    if exit_code == 124:
        status = "haenger"
    elif FERTIG.search(text) and len(faelle) == erwartet and (exit_code == 0) == (not rot):
        status = "rot" if rot else "gruen"
    elif alt.ABSTURZ.search(text):
        status = "absturz"
    else:
        status = "rechnerfehler"  # auch: ein App-Stand ohne die neuen Arten
    return {"status": status, "exit": exit_code, "gerechnet": dict(Counter(f["art"] for f in faelle)), "rot": rot,
            "gefragt": sum(f["zuhause"] == "asked" for f in faelle)}


def swift_arten(app: Path, log: Path, arten, erster: int, anzahl: int, schrumpfen: int, minuten: int) -> dict:
    umgebung = dict(os.environ, ALBUMIST_KINDS=",".join(arten), ALBUMIST_KINDS_FIRST_SEED=str(erster),
                    ALBUMIST_KINDS_SEEDS=str(anzahl), ALBUMIST_KINDS_LOG="1",
                    ALBUMIST_PROPERTY_SHRINK_SECONDS=str(schrumpfen), SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH="4")
    befehl = [sys.executable, str(app / ".github/scripts/swift_test_watch.py"), "--minutes", str(minuten), "--quiet",
              "--log", str(log), "--", "swift", "test", "--skip-build", "--filter", TEST]
    start = time.monotonic()
    code = subprocess.run(befehl, cwd=app, env=umgebung).returncode
    text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    return {"erster": erster, "anzahl": anzahl, "sekunden": round(time.monotonic() - start, 1),
            **lies_arten(text, code, len(arten) * anzahl), "klein": kleinster_fall(text)}


def kleinster_fall(text: str) -> str | None:
    """Was die App zur verkleinerten Mediathek schreibt, für die Meldung an den Bau."""
    m = re.search(r"Smallest library still red after .*?(?=\n[✘◇✔━]|\Z)", text, re.S)
    return m.group(0)[:3_000] if m else None


def rechnen(args) -> int:
    app, aus = Path(args.app).resolve(), Path(args.aus).resolve()
    aus.mkdir(parents=True, exist_ok=True)
    bekannt, arten = lade_bekannt(args.bekannt), arten_der_app(app)
    ergebnis = {"schema": SCHEMA, "arch": args.arch, "app_commit": args.app_commit, "arten_verlangt": args.arten, "arten": arten,
                "bloecke": [], "nachgerechnet": [], "a141_verlangt": args.a141, "a141": None}
    ziel = aus / f"dauertest-{args.arch}-{args.arten_erster}.json"

    def sichern():
        ziel.write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    beginn = time.monotonic()
    for erster, anzahl in alt.bloecke(args.arten_erster, args.arten, args.block, []):
        if time.monotonic() - beginn > args.minuten_gesamt * 60:
            print(f"Zeitgrenze {args.minuten_gesamt} min, Rest ab Seed {erster} ungerechnet", flush=True)
            break
        b = swift_arten(app, aus / f"arten-{args.arch}-{erster}.log", arten, erster, anzahl, 0, args.minuten)
        ergebnis["bloecke"].append(b)
        sichern()
        neu = [f"{r['art']}@{r['seed']}:{r['regel']}" for r in b["rot"] if not befundnummer(r, bekannt)]
        print(f"Arten {args.arch} {erster}+{anzahl}: {b['status']} in {b['sekunden']} s, rot {len(b['rot'])}, davon neu {neu}",
              flush=True)
        if [x["status"] for x in ergebnis["bloecke"][-2:]] == ["rechnerfehler"] * 2:
            print("Zwei Rechnerfehler nacheinander, Rest bleibt ungerechnet", flush=True)
            break
    # Jeden unerklärten Fall noch einmal allein, mit Verkleinern: rot, wieder rot heißt wiederholbar.
    unerklaert = [r for b in ergebnis["bloecke"] for r in b["rot"] if not befundnummer(r, bekannt)]
    for r in unerklaert[:args.nachrechnen]:
        log = aus / f"nach-{args.arch}-{r['art']}-{r['seed']}.log"
        n = swift_arten(app, log, [r["art"]], r["seed"], 1, args.schrumpfen, args.minuten)
        ergebnis["nachgerechnet"].append({**r, "wieder_rot": any(x["regel"] == r["regel"] for x in n["rot"]),
                                          "status": n["status"], "klein": n["klein"]})
        sichern()
        print(f"Nachgerechnet {r['art']}@{r['seed']} {r['regel']}: {n['status']}\n{n['klein'] or ''}", flush=True)
    if args.a141:
        ergebnis["a141"] = a141_rechnen(args, app, aus)
    sichern()
    return 0  # das Urteil fällt in „befund“


def a141_rechnen(args, app: Path, aus: Path) -> dict:
    """ChatGPTs realistische Mediatheken mit seinem eigenen Vergleich (`a141.py`), ohne die großen Dateien im Artefakt."""
    ordner = Path(args.arbeit).resolve() / f"a141-{args.a141_erster}"
    seeds = f"{args.a141_erster}-{args.a141_erster + args.a141 - 1}"
    befehl = [sys.executable, "-I", str(Path(args.research).resolve() / "kampagnen/referenz-v2-swift/a141.py"), "--app", str(app),
              "--generator", str(Path(args.generator).resolve()), "--seeds", seeds, "--out", str(ordner), "--teile", "4",
              "--ohne-bau"]
    start = time.monotonic()
    code = subprocess.run(befehl).returncode
    bericht = ordner / "bericht.json"
    erg = {"seeds": seeds, "exit": code, "sekunden": round(time.monotonic() - start, 1), "urteile": {}, "funde": {},
           "kontext": {}, "beispiele": {}}
    if code == 0 and bericht.is_file():
        z = json.loads(bericht.read_text(encoding="utf-8"))["zusammenfassung"]
        erg |= {k: z[k] for k in ("urteile", "funde", "kontext", "beispiele")}
    print(f"A141 {args.arch} {seeds}: exit {code}, {erg['urteile']}, Funde {erg['funde']}", flush=True)
    return erg


# MARK: Befund

def lade_bekannt(pfad: str | Path, heute: str | None = None) -> list[dict]:
    """Die offenen Befunde mit gültiger Frist. Ein Eintrag ohne Nummer, Regel, Text oder Frist bricht ab."""
    heute = heute or dt.date.today().isoformat()
    eintraege = json.loads(Path(pfad).read_text(encoding="utf-8"))["bekannt"]
    for e in eintraege:
        if not (re.fullmatch(r"Z\d+", e.get("befund", "")) and e.get("regeln") and e.get("text") and
                re.fullmatch(r"\d{4}-\d\d-\d\d", e.get("bis", ""))) or not set(e.get("arten", ARTEN)) <= set(ARTEN):
            raise SystemExit(f"bekannt.json: unvollständiger Eintrag {e}")
        re.compile(e["text"])
        re.compile(e.get("mediathek", ""))
    return [e for e in eintraege if heute <= e["bis"]]


def befundnummer(rot: dict, bekannt: list[dict]) -> str | None:
    for e in bekannt:
        if (rot["regel"] in e["regeln"] and rot["art"] in e.get("arten", ARTEN) and re.search(e["text"], rot["text"]) and
                re.search(e.get("mediathek", ""), rot.get("mediathek", ""))):
            return e["befund"]
    return None


def zusammen(ergebnisse: list[dict], bekannt: list[dict]) -> dict:
    je_art = {a: {"gerechnet": 0, "bekannt": 0, "neu": 0} for e in ergebnisse or [{}] for a in e.get("arten", ARTEN)}
    bekannte, neue, kaputte = Counter(), [], []
    a141 = {"verlangt": 0, "urteile": Counter(), "funde": Counter(), "beispiele": [], "ohne_ergebnis": []}
    verlangt = 0
    for e in ergebnisse:
        verlangt += e["arten_verlangt"]
        wieder = {(n["art"], n["seed"]): n for n in e["nachgerechnet"]}
        for b in e["bloecke"]:
            if b["status"] not in ("gruen", "rot"):
                kaputte.append(f"{b['status']} {e['arch']} {b['erster']}+{b['anzahl']}")
                if b["status"] == "rechnerfehler":
                    continue
            for art, n in b["gerechnet"].items():
                je_art[art]["gerechnet"] += n
            for r in b["rot"]:
                nummer = befundnummer(r, bekannt)
                je_art[r["art"]]["bekannt" if nummer else "neu"] += 1
                if nummer:
                    bekannte[nummer] += 1
                else:
                    neue.append({**r, "arch": e["arch"], "nachgerechnet": wieder.get((r["art"], r["seed"]))})
        a141["verlangt"] += e["a141_verlangt"]
        if x := e["a141"]:
            a141["urteile"].update(x["urteile"])
            a141["funde"].update(x["funde"])
            a141["beispiele"] += [f"{art}: {b}" for art, liste in x["beispiele"].items() for b in liste[:2]]
        if e["a141_verlangt"] and not (x and x["exit"] == 0 and x["urteile"] and "UNMEASURED" not in x["urteile"]):
            a141["ohne_ergebnis"].append(f"{e['arch']} {x['seeds'] if x else ''}".strip())
    return {"schema": SCHEMA, "je_art": je_art, "verlangt_je_art": verlangt, "bekannt": dict(sorted(bekannte.items())),
            "neu": neue, "kaputt": kaputte, "a141": {k: dict(v) if isinstance(v, Counter) else v for k, v in a141.items()}}


def urteil(g: dict, jobs: int, erwartete_jobs: int) -> tuple[str, int]:
    haenger = [k for k in g["kaputt"] if not k.startswith("rechnerfehler")]
    if g["neu"] or haenger or g["a141"]["funde"]:
        return "BEFUND: unerklärt rot, ein Fall für die Befunde-Liste", 1
    luecken = [a for a, z in g["je_art"].items() if z["gerechnet"] < g["verlangt_je_art"]]
    if not jobs or jobs < erwartete_jobs or luecken or g["kaputt"] or g["a141"]["ohne_ergebnis"]:
        return "UNVOLLSTÄNDIG, kein Urteil über die App", 1
    return "grün" + (f", dazu bekannt rot: {', '.join(g['bekannt'])}" if g["bekannt"] else ""), 0


def befund(args) -> int:
    ergebnisse = [e for p in sorted(Path(args.verzeichnis).rglob("dauertest-*.json"))
                  if (e := json.loads(p.read_text(encoding="utf-8"))).get("schema") == SCHEMA]
    g = zusammen(ergebnisse, lade_bekannt(args.bekannt))
    text_urteil, code = urteil(g, len(ergebnisse), args.jobs)
    g |= {"jobs": len(ergebnisse), "jobs_erwartet": args.jobs, "urteil": text_urteil}
    Path(args.aus).write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    zeilen = ["## Dauertest: neue Arten von Mediatheken (E30-101)", "",
              f"Jobs {len(ergebnisse)} von {args.jobs}, je Art verlangt {g['verlangt_je_art']}.", "",
              "| Art | gerechnet | bekannt rot | unerklärt rot |", "|---|---|---|---|"]
    zeilen += [f"| {a} | {z['gerechnet']} | {z['bekannt'] or '—'} | {z['neu'] or '—'} |" for a, z in g["je_art"].items()]
    zeilen.append(f"| zusammen | {sum(z['gerechnet'] for z in g['je_art'].values())} | {sum(g['bekannt'].values()) or '—'} | "
                  f"{len(g['neu']) or '—'} |")
    zeilen += ["", "Bekannt: " + (", ".join(f"{b} {n}-mal" for b, n in g["bekannt"].items()) or "keine") +
               " (diese Mediatheken sind nur bis zur gebrochenen Regel geprüft)"]
    for r in g["neu"][:40]:
        nach = r["nachgerechnet"]
        wieder = "nicht nachgerechnet" if nach is None else "wiederholbar" if nach["wieder_rot"] else "beim zweiten Mal anders"
        zeilen.append(f"- neu: {r['art']} Seed {r['seed']} ({r['arch']}, {wieder}) Regel {r['regel']}: {r['text']}")
    if g["kaputt"]:
        zeilen.append("Ohne Ergebnis: " + ", ".join(g["kaputt"][:20]))
    x = g["a141"]
    if x["verlangt"]:
        zeilen += ["", f"A141 (ChatGPTs Mediatheken, {x['verlangt']} Seeds verlangt): {x['urteile'] or 'kein Ergebnis'}; Funde: "
                   f"{x['funde'] or 'keine'}" + (f"; ohne Ergebnis: {', '.join(x['ohne_ergebnis'])}" if x["ohne_ergebnis"] else "")]
        zeilen += [f"- A141 {b}"[:400] for b in x["beispiele"][:12]]
    zeilen += ["", "Urteil: " + text_urteil]
    text = "\n".join(zeilen) + "\n"
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text)
    return code


# MARK: Aufruf

def ausgabe(**werte) -> None:
    zeilen = "".join(f"{k}={v}\n" for k, v in werte.items())
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(zeilen)
    print(zeilen, end="")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="befehl", required=True)
    s = sub.add_parser("bestellen")
    for name in ("laeufe", "wurzel", "quellen", "umfang"):
        s.add_argument(f"--{name}", required=True, help="JSON-Datei")
    pl = sub.add_parser("plan")
    for name in ("erster", "je-job", "jobs-je-arch", "lauf-nr", "arten", "a141"):
        pl.add_argument(f"--{name}", type=int, required=True)
    pl.add_argument("--architekturen", required=True)
    r = sub.add_parser("rechnen")
    for name in ("app", "aus", "arch", "app-commit", "research", "generator", "bekannt"):
        r.add_argument(f"--{name}", required=True)
    for name in ("arten-erster", "arten", "a141-erster", "a141"):
        r.add_argument(f"--{name}", type=int, required=True)
    r.add_argument("--arbeit", default="arbeit", help="für die großen Dateien von A141, nicht im Artefakt")
    r.add_argument("--block", type=int, default=5, help="Seeds je Art und Block (mal zwölf Arten)")
    r.add_argument("--minuten", type=int, default=20, help="so lange darf ein einzelner Test ohne Ergebnis laufen")
    r.add_argument("--minuten-gesamt", type=int, default=100, help="danach kein neuer Block der Arten")
    r.add_argument("--nachrechnen", type=int, default=6, help="höchstens so viele unerklärte Fälle einzeln")
    r.add_argument("--schrumpfen", type=int, default=60, help="Sekunden zum Verkleinern beim Nachrechnen")
    b = sub.add_parser("befund")
    for name in ("verzeichnis", "aus", "bekannt"):
        b.add_argument(f"--{name}", required=True)
    b.add_argument("--jobs", type=int, required=True)
    args = p.parse_args(argv)
    if args.befehl == "bestellen":
        lies = {k: json.loads(Path(getattr(args, k)).read_text(encoding="utf-8")) for k in ("laeufe", "wurzel", "quellen", "umfang")}
        stand = f"{fingerabdruck(lies['wurzel'], lies['quellen'])}/{lies['umfang']['name']}"
        jetzt = dt.datetime.now(dt.timezone.utc)
        e = entscheiden(lies["laeufe"], stand, jetzt.date().isoformat(), jetzt.hour, lies["umfang"].get("bestellen_utc"))
        print(e["grund"])
        werte = {"bestellen": "ja" if e["bestellen"] else "nein", "stand": stand, "lauf_nr": e.get("lauf_nr", 0)}
        if e["bestellen"]:
            u = lies["umfang"]
            jobs = 2 * u["jobs_je_architektur"]
            werte |= {"erster_seed": ERSTER_ALT + (e["lauf_nr"] - 1) * jobs * u["seeds_je_job"],
                      **{k: u[k] for k in ("seeds_je_job", "jobs_je_architektur", "a148_je_job", "arten_je_job", "a141_je_job")}}
        ausgabe(**werte)
        return 0
    if args.befehl == "plan":
        matrix = plan(args.erster, args.je_job, args.jobs_je_arch, args.architekturen, args.lauf_nr, args.arten, args.a141)
        ausgabe(matrix=json.dumps(matrix))
        return 0
    return {"rechnen": rechnen, "befund": befund}[args.befehl](args)


if __name__ == "__main__":
    sys.exit(main())

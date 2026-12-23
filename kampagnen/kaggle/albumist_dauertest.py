# Albumist: Dauertest der zwölf Arten von Mediatheken (LibraryKindTests) auf einer Kaggle-CPU (Fragen-Strang, 23.12.2026).
# Ersetzt dort albumist_zufallstests.py: Die alten Zufalls-Mediatheken finden seit Millionen Seeds nichts mehr.
# Nur öffentlicher Code und ausgedachte Mediatheken aus Seeds; keine Fotos, keine Schlüssel. Nie ein Tor (E30-49).
# Der Lader im Notebook setzt nur ERSTER und APP_COMMIT. Eigener Seed-Bereich: ab 5.000.001, je Notebook eine Million.
# Das Log bleibt klein: je Job eine Zeile, am Ende die Zusammenfassung und je unerklärtem Fall ein Absatz.
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

APP_COMMIT = "HIER_APP_COMMIT"
ERSTER = 5_000_001
JE_JOB = 105                   # Seeds je Art wie ein GitHub-Job, mal zwölf Arten
FRIST_S = 11 * 3600            # danach beginnt kein neuer Job mehr (Kaggle beendet nach 12 h)
SWIFT = "6.4.3"
PATCH_URL = "HIER_PATCH_URL"

START = time.time()
OUT = pathlib.Path("/kaggle/working")
WORK = pathlib.Path("/tmp/albumist")
PROTOKOLL = OUT / "protokoll.txt"
ZUSAMMENFASSUNG = OUT / "zusammenfassung.json"
stand = {"app_commit": APP_COMMIT, "erster": ERSTER, "je_job": JE_JOB, "schritte": [], "jobs": [], "fehler": None}


def log(text, zeigen=False):
    zeile = f"[{time.strftime('%H:%M:%S', time.gmtime())}Z +{round((time.time() - START) / 60)} min] {text}"
    if zeigen:
        print(zeile[:1_800], flush=True)
    with PROTOKOLL.open("a", encoding="utf-8") as f:
        f.write(zeile + "\n")


def speichern():
    stand["minuten"] = round((time.time() - START) / 60, 1)
    ZUSAMMENFASSUNG.write_text(json.dumps(stand, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def sh(befehl, cwd=None, env=None, pflicht=True):
    log("$ " + befehl)
    r = subprocess.run(befehl, shell=True, cwd=cwd, env=env, text=True, capture_output=True)
    for teil in (r.stdout, r.stderr):
        if teil.strip():
            log(teil.strip()[-3000:])
    stand["schritte"].append({"befehl": befehl[:200], "code": r.returncode})
    speichern()
    if pflicht and r.returncode != 0:
        stand["fehler"] = f"Schritt fehlgeschlagen (Code {r.returncode}): {befehl[:200]}"
        log(f"FEHLER {stand['fehler']}\n{(r.stdout + r.stderr)[-1_200:]}", zeigen=True)
        speichern()
        raise SystemExit(stand["fehler"])
    return r


def plattform():
    werte = dict(z.split("=", 1) for z in pathlib.Path("/etc/os-release").read_text().splitlines() if "=" in z)
    os_id, version = werte.get("ID", "").strip('"'), werte.get("VERSION_ID", "").strip('"')
    log(f"System {os_id} {version}, {os.cpu_count()} Kerne")
    if os_id == "ubuntu" and version in ("22.04", "24.04"):
        return f"ubuntu{version.replace('.', '')}", f"ubuntu{version}"
    if os_id == "debian" and version.startswith("12"):
        return "debian12", "debian12"
    return "ubuntu2204", "ubuntu22.04"


OUT.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
speichern()
pfad, name = plattform()
sh("apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "
   "build-essential binutils git libcurl4-openssl-dev libedit2 libpython3-dev libsqlite3-dev libxml2-dev "
   "libz3-dev libncurses-dev pkg-config tzdata unzip uuid-dev zlib1g-dev", pflicht=False)
datei = f"swift-{SWIFT}-RELEASE-{name}"
sh(f"curl -fsSL -o {WORK}/swift.tar.gz https://download.swift.org/swift-{SWIFT}-release/{pfad}/"
   f"swift-{SWIFT}-RELEASE/{datei}.tar.gz && tar -xzf {WORK}/swift.tar.gz -C {WORK} && rm {WORK}/swift.tar.gz")
env = dict(os.environ, PATH=f"{WORK}/{datei}/usr/bin:" + os.environ["PATH"])
sh("swift --version", env=env)
sh(f"git clone -q --filter=blob:none https://github.com/fuxinger/albumist-ios {WORK}/app && "
   f"git -C {WORK}/app fetch -q origin {APP_COMMIT} && git -C {WORK}/app checkout -q {APP_COMMIT}")
sh(f"git clone -q --depth 1 https://github.com/fuxinger/Albumist-Research {WORK}/research")
# Zu strenge Regeln (Befund Z499), bis die Korrektur in main ist: nur Tests, passt sie nicht oder baut sie nicht, ohne sie.
patch = WORK / "regeln.patch"
patch.write_bytes(urllib.request.urlopen(PATCH_URL, timeout=120).read())
geht = sh(f"git apply {patch}", cwd=WORK / "app", pflicht=False).returncode == 0
if sh("swift build --build-tests", cwd=WORK / "app", env=env, pflicht=not geht).returncode != 0:
    geht = False
    sh("git checkout -q -- Tests", cwd=WORK / "app")
    sh("swift build --build-tests", cwd=WORK / "app", env=env)
stand["regeln_patch"] = "angewendet" if geht else "ohne"
speichern()
log(f"GEBAUT, Regeln-Patch {stand['regeln_patch']}", zeigen=True)

sys.path.insert(0, str(WORK / "research/.github/scripts"))
import dauertest  # noqa: E402

bekannt = dauertest.lade_bekannt(WORK / "research/kampagnen/linux/bekannt.json")
ergebnisse, erster, dauer_s = [], ERSTER, 110 * 60
while time.time() - START + dauer_s < FRIST_S:
    t0 = time.time()
    aus = WORK / f"erg-{erster}"
    r = sh(f"{sys.executable} research/.github/scripts/dauertest.py rechnen --app app --aus {aus} --arch x64 "
           f"--app-commit {APP_COMMIT} --research research --generator research --bekannt research/kampagnen/linux/bekannt.json "
           f"--arten-erster {erster} --arten {JE_JOB} --a141-erster 1 --a141 0 --minuten-gesamt 110 --nachrechnen 3",
           cwd=WORK, env=env, pflicht=False)
    dauer_s = max(dauer_s * 0.5, time.time() - t0)
    datei = aus / f"dauertest-x64-{erster}.json"
    if datei.is_file():
        ergebnisse.append(json.loads(datei.read_text(encoding="utf-8")))
    g = dauertest.zusammen(ergebnisse[-1:], bekannt) if datei.is_file() else None
    job = {"erster": erster, "minuten": round((time.time() - t0) / 60, 1), "code": r.returncode,
           "gerechnet": sum(z["gerechnet"] for z in g["je_art"].values()) if g else 0,
           "bekannt": g["bekannt"] if g else None, "neu": len(g["neu"]) if g else None, "kaputt": g["kaputt"] if g else "kein Ergebnis"}
    stand["jobs"].append(job)
    speichern()
    log(f"JOB {json.dumps(job, ensure_ascii=False)}", zeigen=True)
    erster += JE_JOB
g = dauertest.zusammen(ergebnisse, bekannt)
stand |= {"ergebnis": g, "naechster_freier_seed": erster}
speichern()
for r in g["neu"][:25]:
    nach = r["nachgerechnet"] or {}
    log(f"NEU {r['art']}@{r['seed']} {r['regel']} wieder rot: {nach.get('wieder_rot')} | {r['mediathek']} | {r['text'][:300]}"
        f"\n{(nach.get('klein') or '')[:700]}", zeigen=True)
log(f"FERTIG: {sum(z['gerechnet'] for z in g['je_art'].values())} Mediatheken, bekannt {g['bekannt']}, neu {len(g['neu'])}, "
    f"kaputt {g['kaputt'][:5]}, nächster freier Seed {erster}", zeigen=True)

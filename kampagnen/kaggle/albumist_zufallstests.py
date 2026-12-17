# Albumist: Zufallstests A137/A148 auf einer Kaggle-CPU (Fragen-Strang, 17.12.2026).
# Nur öffentlicher Code (fuxinger/albumist-ios, fuxinger/Albumist-Research) und künstliche Mediatheken aus Seeds;
# keine Fotos, keine Schlüssel. Ablauf wie ein Job „Rechnen“ von kampagne-linux.yml, nur mit eigenem Seed-Bereich.
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

APP_COMMIT = "254cc5c45803875e9c2a0c90076567a2e83e4687"
RESEARCH_REF = "claude/project-thread-15x6ew"
PATCH_SHA256 = "d8a1852763a78533406a26c8b5971f1892ba02b864c43f18130cf443a4b93f2e"
ERSTER = 500_000_001          # eigener Bereich für Kaggle (GitHub-Linux ab 100.001 aufwärts, Oracle-A148 ab 100.000.001)
JE_JOB = 10_000               # wie ein GitHub-Job
A148 = 250                    # die ersten Seeds je Job zusätzlich durch die A148-Regeln
FRIST_S = 8 * 3600            # danach kein neuer Job mehr (Kaggle beendet nach 12 h)
SWIFT = "6.4.3"

START = time.time()
OUT = pathlib.Path("/kaggle/working")
WORK = pathlib.Path("/tmp/albumist")
PROTOKOLL = OUT / "protokoll.txt"
ZUSAMMENFASSUNG = OUT / "zusammenfassung.json"
stand = {"app_commit": APP_COMMIT, "erster": ERSTER, "je_job": JE_JOB, "a148": A148, "schritte": [], "jobs": [],
         "fehler": None}


def log(text):
    zeile = f"[{time.strftime('%H:%M:%S', time.gmtime())}Z +{round((time.time() - START) / 60)} min] {text}"
    print(zeile, flush=True)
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
sh(f"git clone -q https://github.com/fuxinger/albumist-ios {WORK}/app && git -C {WORK}/app checkout -q {APP_COMMIT}")
sh(f"git clone -q --depth 1 --branch {RESEARCH_REF} https://github.com/fuxinger/Albumist-Research {WORK}/research")
rlt = (WORK / "app/Tests/AlbumistEngineTests/RandomLibraryTests.swift").read_text(encoding="utf-8")
patch = "uebersprungen"
if '"ALBUMIST_STRESS_FIRST_SEED"' not in rlt:
    sh(f"echo '{PATCH_SHA256}  research/kampagnen/linux/k2-erster-seed.patch' | sha256sum -c - && "
       f"git -C app apply ../research/kampagnen/linux/k2-erster-seed.patch", cwd=WORK)
    patch = "angewendet"
t0 = time.time()
sh("swift build --build-tests", cwd=WORK / "app", env=env)
stand["bau_minuten"] = round((time.time() - t0) / 60, 1)
speichern()

dauer_s = 110 * 60
erster = ERSTER
while time.time() - START + dauer_s < FRIST_S:
    aus = WORK / f"erg-{erster}"
    t0 = time.time()
    r = sh(f"{sys.executable} research/.github/scripts/kampagne_linux.py rechnen --app app --aus {aus} --arch x64 "
           f"--app-commit {APP_COMMIT} --patch-sha256 {PATCH_SHA256} --patch {patch} --erster {erster} "
           f"--anzahl {JE_JOB} --a148 {A148}", cwd=WORK, env=env, pflicht=False)
    dauer_s = max(dauer_s * 0.5, time.time() - t0)
    job = {"erster": erster, "anzahl": JE_JOB, "minuten": round((time.time() - t0) / 60, 1), "code": r.returncode}
    erg = aus / f"ergebnis-x64-{erster}.json"
    try:
        auswerten = erg.exists()
    except OSError:
        auswerten = False
    if auswerten:
      try:
        daten = json.loads(erg.read_text(encoding="utf-8"))
        bloecke = daten.get("bloecke", [])
        job["bloecke"] = {s: sum(1 for b in bloecke if b.get("status") == s) for s in {b.get("status") for b in bloecke}}
        job["rote_seeds"] = sorted({s for b in bloecke for s in (b.get("rote_seeds") or [])})
        a = daten.get("a148") or {}
        ab = a.get("bloecke", [])
        job["a148"] = {"bloecke": {s: sum(1 for b in ab if b.get("status") == s) for s in {b.get("status") for b in ab}},
                       "abgebrochen_bei": a.get("abgebrochen_bei"),
                       "rot": sorted({f"{r.get('test')}@{r.get('seed')}" for b in ab for r in (b.get("rote") or [])})}
        ziel = OUT / f"erg-{erster}"
        ziel.mkdir(exist_ok=True)
        shutil.copy(erg, ziel / erg.name)
        if (aus / "a148-funde-x64").is_dir():
            shutil.copytree(aus / "a148-funde-x64", ziel / "a148-funde-x64", dirs_exist_ok=True)
        for b in bloecke:
            if b.get("status") != "gruen":
                blog = aus / f"block-x64-{b.get('erster')}.log"
                if blog.exists():
                    shutil.copy(blog, ziel / blog.name)
        for b in ab:
            if b.get("status") != "gruen":
                blog = aus / f"a148-x64-{b.get('erster')}.log"
                if blog.exists():
                    shutil.copy(blog, ziel / blog.name)
      except Exception as fehler:  # die Zusammenfassung darf den Lauf nie beenden
        job["auswertung_fehler"] = repr(fehler)[:300]
    else:
        job["fehlt"] = "kein Ergebnis"
    stand["jobs"].append(job)
    speichern()
    log(f"JOB {erster}: {json.dumps(job, ensure_ascii=False)[:600]}")
    erster += JE_JOB
stand["naechster_freier_seed"] = erster
speichern()
log(f"FERTIG: {len(stand['jobs'])} Jobs, nächster freier Seed {erster}")

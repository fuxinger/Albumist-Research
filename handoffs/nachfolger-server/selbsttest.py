"""Lokale Schranke für A1. Keine Kontoberechtigung, keine Jobanforderung."""

import getpass
import warnings
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess as sp
import sys
import urllib.request as http

G = 1024**3
ROOT = Path("/var/lib/filmplatz")
HOME = ROOT / ".albumist-oci"
TOOLS = HOME / "werkzeuge"
ENV = TOOLS / "umgebung"
RUN = HOME / "a136-runner"
PROOF = Path("/etc/filmplatz/konto.json")
STOP = HOME / "a136.stop"
PACKAGES = """python=3.13 pytorch-cpu torchvision onnxruntime transformers pdal python-pdal gdal libjxl-tools ffmpeg nodejs ispc
openimagedenoise linux-perf hyperfine osmium-tool tippecanoe duckdb-cli whitebox_tools cxx-compiler cmake ninja git numpy scipy
pillow numba pyarrow shapely pyproj rasterio pyogrio geopandas py-opencv imagecodecs scikit-image scikit-learn brotli-python
pmtiles laspy lazrs-python requests hypothesis pytest matplotlib-base trimesh nss nspr atk-1.0 at-spi2-atk at-spi2-core libcups
libdrm libxkbcommon libgbm pango cairo alsa-lib dbus expat xorg-libx11 xorg-libxcomposite xorg-libxdamage xorg-libxext
xorg-libxfixes xorg-libxrandr libxcb glib fontconfig freetype fonts-conda-forge""".split()
EXTRA = ["playwright", "mitsuba"]
TAG = "albumist-2x12"
IMDS = "http://169.254.169.254/opc/v2/instance/"


class Halt(Exception):
    pass


def need(ok, reason):
    if not ok:
        raise Halt(reason)


class Direct(http.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise Halt("Unerwartete Weiterleitung")


def metadata():
    client = http.build_opener(http.ProxyHandler({}), Direct())

    def get(p):
        req = http.Request(IMDS + p, headers={"Authorization": "Bearer Oracle"})
        with client.open(req, timeout=5) as r:
            return r.read(16384).decode().strip()

    return (
        get("shape"),
        get("regionInfo/regionIdentifier"),
        json.loads(get("shapeConfig")),
    )


def size(info, arch, cores, mem, disks, free, minimum):
    shape, region, cfg = info
    need(
        shape == "VM.Standard.A1.Flex"
        and arch == "aarch64"
        and cores == 2
        and cfg["ocpus"] == 2
        and cfg["memoryInGBs"] == 12
        and 10 * G <= mem <= 12 * G,
        "Falsche Form, Kernzahl oder RAM",
    )
    need(
        len(disks) == 1 and 90 * G <= disks[0] <= 100 * G,
        "Genau ein 100-GB-Startvolume erwartet",
    )
    need(free >= minimum * G, "Zu wenig freier Speicherplatz")
    return region


def machine(minimum=15):
    mi = Path("/proc/meminfo").read_text()
    disks = json.loads(sp.check_output(["lsblk", "-bdJ", "-o", "NAME,TYPE,SIZE"]))[
        "blockdevices"
    ]
    return size(
        metadata(),
        platform.machine(),
        os.cpu_count(),
        int(re.search(r"MemTotal:\s+(\d+)", mi)[1]) * 1024,
        [
            int(x["size"])
            for x in disks
            if x["type"] == "disk" and not x["name"].startswith("zram")
        ],
        shutil.disk_usage(ROOT if ROOT.exists() else "/var").free,
        minimum,
    )


def quota(doc, region):
    need(
        doc["heimat"] == region and doc["gratis"] is True,
        "Heimatregion oder Gratisstatus ungeklärt",
    )
    for key, mini, maxi in (
        ("kerne", 2, 2),
        ("ram", 12, 12),
        ("platten", 100, 200),
        ("sicherungen", 0, 5),
        ("ocpuh", 0, 1500),
        ("gbh", 0, 9000),
        ("ausgang_gb", 0, 10000),
    ):
        v = doc[key]
        need(type(v) is int and mini <= v <= maxi, "Kontogrenze prüfen: " + key)


def tools():
    names = {
        json.loads(f.read_text())["name"] for f in (ENV / "conda-meta").glob("*.json")
    }
    need(all(p.split("=")[0] in names for p in PACKAGES), "Paketliste unvollständig")
    for cmd in ("python", "ffmpeg", "git", "ispc", "node", "pdal", "gdalinfo"):
        need(os.access(ENV / "bin" / cmd, os.X_OK), "Werkzeug fehlt: " + cmd)
    sp.run(
        [
            ENV / "bin/python",
            "-I",
            "-c",
            "import sys, numpy, cv2, pyarrow, rasterio, shapely, torch, pdal, playwright, mitsuba; "
            "sys.exit(sys.version_info[:2] != (3,13))",
        ],
        check=True,
        timeout=100,
        stdout=sp.DEVNULL,
        stderr=sp.DEVNULL,
    )
    need(any((TOOLS / "browser").glob("chromium_headless_shell-*")), "Browser fehlt")
    for f in ("config.sh", "run.sh", "bin/Runner.Listener"):
        need(os.access(RUN / f, os.X_OK), "Läufer fehlt")
    sp.run(
        [RUN / "bin/Runner.Listener", "--version"],
        cwd=RUN,
        check=True,
        timeout=25,
        stdout=sp.DEVNULL,
        stderr=sp.DEVNULL,
    )


def ready():
    return all(
        (RUN / k).is_file() and (RUN / k).stat().st_size > 0
        for k in (".runner", ".credentials", ".credentials_rsaparams")
    )


def swap():
    lines = Path("/proc/swaps").read_text().splitlines()[1:]
    need(
        len(lines) == 1
        and lines[0].split()[0].startswith("/dev/zram")
        and int(lines[0].split()[2]) >= 1900 * 1024,
        "Nur 2 GiB zram als Swap zulässig",
    )


def check(registered=True, live=False):
    need(not STOP.exists(), "Lokaler Halt")
    region = machine()
    need(PROOF.is_file(), "Kontoprüfung fehlt")
    quota(json.loads(PROOF.read_text()), region)
    swap()
    tools()
    if registered:
        need(ready(), "Anmeldung fehlt oder unvollständig")
    if live:
        props = sp.check_output(
            [
                "systemctl",
                "show",
                "filmplatz.service",
                "-p",
                "ActiveState",
                "-p",
                "CPUQuotaPerSecUSec",
                "-p",
                "MemoryMax",
                "-p",
                "MainPID",
            ],
            text=True,
        )
        a = dict(l.split("=", 1) for l in props.splitlines())
        need(
            a["ActiveState"] == "active"
            and int(a["MainPID"]) > 0
            and a["CPUQuotaPerSecUSec"] in ("2s", "2000000")
            and int(a["MemoryMax"]) == 9 * G,
            "Dienst oder Grenzen prüfen",
        )
        cg = Path("/sys/fs/cgroup/system.slice/filmplatz.service/cgroup.procs")
        need(
            any(
                Path("/proc", p, "comm").read_text().strip() == "Runner.Listener"
                for p in cg.read_text().split()
            ),
            "Kein aktiver Listener",
        )


def confirm():
    need(os.geteuid() == 0 and sys.stdin.isatty(), "Nur interaktiv als Administrator")
    r = machine()
    d = {
        "heimat": input("Heimatregion (Regionskürzel): ").strip(),
        "gratis": input(
            "Kein Upgrade, nur freie Ressourcen und private, geprüfte 2-Kern-Aufträge? JA: "
        )
        == "JA",
    }
    print(
        "Gesamtes Konto mit neuer VM. Monatsprognosen aufrunden. Bei Unklarheit abbrechen."
    )
    for key, label in (
        ("kerne", "A1 OCPU"),
        ("ram", "A1 RAM GB"),
        ("platten", "Boot + Block GB"),
        ("sicherungen", "Sicherungen"),
        ("ocpuh", "A1 OCPU-Stunden"),
        ("gbh", "A1 GB-Stunden"),
        ("ausgang_gb", "Ausgang GB"),
    ):
        d[key] = int(input(label + ": "))
    quota(d, r)
    temp = PROOF.with_suffix(".neu")
    temp.write_text(json.dumps(d))
    temp.chmod(0o644)
    temp.replace(PROOF)


def register():
    check(False)
    if ready():
        return
    need(
        not any(
            (RUN / f).exists()
            for f in (".runner", ".credentials", ".credentials_rsaparams")
        ),
        "Teilweise Anmeldung prüfen, nichts überschrieben",
    )
    need(sys.stdin.isatty() and sys.stderr.isatty(), "Privates Terminal nötig")
    url = input("URL des geprüften privaten GitHub-Repos: ").strip()
    need(
        re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", url)
        and not url.endswith(".git")
        and ".." not in url,
        "Repository-Adresse prüfen",
    )
    warnings.simplefilter("error", getpass.GetPassWarning)
    code = getpass.getpass("Kurzzeitcode (nur den Wert): ")
    need(re.fullmatch("[a-zA-Z0-9_-]{16,256}", code), "Kein gültiger Kurzzeitcode")
    env = dict(os.environ, ACTIONS_RUNNER_INPUT_TOKEN=code)
    try:
        # Kein Tokenargument, keine Shell, keine Weitergabe an den Dienst.
        sp.run(
            [
                "./config.sh",
                "--unattended",
                "--no-default-labels",
                "--url",
                url,
                "--name",
                "filmplatz-2x12",
                "--labels",
                TAG,
                "--work",
                "_work",
            ],
            cwd=RUN,
            env=env,
            stdin=sp.DEVNULL,
            stdout=sp.DEVNULL,
            stderr=sp.DEVNULL,
            timeout=120,
            check=True,
        )
    finally:
        env.clear()
        del code
    need(ready(), "Anmeldung nicht bestätigt")


if __name__ == "__main__":
    try:
        mode = sys.argv[1:] or ["dienst"]
        if mode == ["groesse"]:
            machine(15)
        elif mode == ["konto"]:
            confirm()
        elif mode == ["werkzeuge"]:
            tools()
        elif mode == ["anmelden"]:
            register()
        elif mode == ["bereit"]:
            check()
        elif mode == ["dienst"]:
            check(live=True)
        else:
            raise Halt("Unbekannte Prüfung")
        print(
            "OK",
            mode[0],
            "- Kontoangaben sind manuell, Online-Status in GitHub prüfen.",
        )
    except Halt as e:
        sys.exit("HALT: " + str(e))
    except (Exception, KeyboardInterrupt):
        sys.exit("HALT: Eingabe, Netz, Metadaten oder Installation prüfen.")

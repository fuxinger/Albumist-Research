#!/bin/bash
# Nur als OCI-Initialisierung einer neuen Ubuntu-24.04-ARM64-VM.
set -euo pipefail
umask 022
[[ $EUID -eq 0 ]]
exec 8>/run/filmplatz-install.lock
flock -n 8 || exit 75
D=/opt/filmplatz
install -d -m755 "$D" /etc/filmplatz
cat > "$D/selbsttest.neu" <<'PYTHON'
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
PYTHON
mv "$D/selbsttest.neu" "$D/selbsttest.py"
python3 -I "$D/selbsttest.py" groesse
if ! id filmplatz >/dev/null 2>&1; then
    useradd --system --create-home --home-dir /var/lib/filmplatz --shell /usr/sbin/nologin filmplatz
fi
[[ "$(getent passwd filmplatz | cut -d: -f6-7)" == /var/lib/filmplatz:/usr/sbin/nologin ]]
[[ "$(id -u filmplatz)" != 0 ]]
cat > "$D/setup.neu" <<'SETUP'
#!/bin/bash
set -euo pipefail
umask 077
cd "$HOME"
export ALBUMIST_OCI="$HOME/.albumist-oci"
T="$ALBUMIST_OCI/werkzeuge"
R="$ALBUMIST_OCI/a136-runner"
V=/opt/filmplatz/selbsttest.py
mkdir -p "$T" "$R"
exec 9>"$HOME/.einrichten"
flock -n 9 || exit 75
[[ ! -e "$ALBUMIST_OCI/a136.stop" ]] || exit 77

holen() {
    curl --proto '=https' --proto-redir '=https' -fLsS --connect-timeout 15 --max-time 600 --retry 2 -o "$2.part" "$1"
    printf '%s  %s\n' "$3" "$2.part" | sha256sum --check --status -
    mv "$2.part" "$2"
}
platz() {
    test "$(df -Pk . | awk 'END{print $4}')" -ge "$(($1*1024*1024))"
}
einrichten() {
    platz 15
    if [[ ! -f "$T/fertig.json" ]]; then
        platz 42
        holen https://conda.anaconda.org/conda-forge/linux-aarch64/micromamba-2.10.0-1.tar.bz2 "$T/paket" e36cb66243374ea21d98a635e5ed697f270e0b0d4007972512bab2a10bad2174
        tar -xOjf "$T/paket" bin/micromamba > "$T/mamba.neu"
        chmod 700 "$T/mamba.neu"
        mv "$T/mamba.neu" "$T/micromamba"
        export MAMBA_ROOT_PREFIX="$T/wurzel" PLAYWRIGHT_BROWSERS_PATH="$T/browser"
        mapfile -t pakete < <(python3 -I -c 'import runpy,sys; print(*runpy.run_path(sys.argv[1])["PACKAGES"],sep="\n")' "$V")
        (( ${#pakete[@]} > 40 ))
        # Das reservierte Präfix bei unterbrochener Installation weiterverwenden.
        op=create
        if [[ -d "$T/umgebung/conda-meta" ]]; then op=install; fi
        "$T/micromamba" "$op" -y -p "$T/umgebung" --no-rc -c conda-forge --strict-channel-priority "${pakete[@]}" pip
        py="$T/umgebung/bin/python"
        "$py" -m pip install --no-cache-dir --only-binary=:all: playwright mitsuba
        "$py" -m playwright install chromium-headless-shell
    fi
    if [[ ! -e "$R/.software" ]]; then
        [[ ! -e "$R/.runner" && ! -e "$R/.credentials" && ! -e "$R/.credentials_rsaparams" ]] || return 78
        holen https://github.com/actions/runner/releases/download/v2.335.1/actions-runner-linux-arm64-2.335.1.tar.gz "$T/runner.gz" 6d1e85bfd1a506a8b17c1f1b9b57dba458ffed90898799aaa9f599520b0d9207
        tar -xzf "$T/runner.gz" -C "$R"
        "$R/bin/Runner.Listener" --version
        touch "$R/.software"
    fi
    python3 -I "$V" werkzeuge
    platz 15
    python3 -I - "$V" "$T" <<'PY'
import runpy, hashlib, json, sys, pathlib
m=runpy.run_path(sys.argv[1])
s=hashlib.sha256(" ".join(m["PACKAGES"]+m["EXTRA"]).encode()).hexdigest()
p=pathlib.Path(sys.argv[2])/"fertig.neu"
p.write_text(json.dumps({"soll":s}))
p.replace(p.with_name("fertig.json"))
PY
}
einrichten
SETUP
mv "$D/setup.neu" "$D/setup"
cat > "$D/vorbereiten" <<'VOR'
#!/bin/bash
set -euo pipefail
python3 -I /opt/filmplatz/selbsttest.py groesse
if [[ ! -f /etc/filmplatz/basis ]]; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get -o Acquire::Retries=2 -o APT::Update::Error-Mode=any update
    apt-get -o DPkg::Lock::Timeout=180 install -y --no-install-recommends curl ca-certificates git bzip2 unzip libicu74 libssl3t64 libkrb5-3 zlib1g kmod
    touch /etc/filmplatz/basis
fi
if [[ -z "$(swapon --show=NAME --noheadings)" ]]; then
    modprobe zram
    z=$(zramctl --find --size 2G)
    [[ "$z" =~ ^/dev/zram[0-9]+$ ]]
    mkswap "$z"
    swapon "$z"
fi
python3 -I -c 'import runpy;runpy.run_path("/opt/filmplatz/selbsttest.py")["swap"]()'
VOR
cat > /etc/systemd/system/filmplatz-basis.service <<'UNIT'
[Unit]
After=network-online.target
Wants=network-online.target
[Service]
Type=oneshot
RemainAfterExit=yes
TimeoutStartSec=20min
ExecStart=/bin/bash /opt/filmplatz/vorbereiten
UNIT
cat > /etc/systemd/system/filmplatz-setup.service <<'UNIT'
[Unit]
After=filmplatz-basis.service
Requires=filmplatz-basis.service
[Service]
Type=oneshot
User=filmplatz
RemainAfterExit=yes
TimeoutStartSec=90min
MemoryMax=9G
CPUQuota=200%
NoNewPrivileges=yes
UMask=0077
ExecStart=/bin/bash /opt/filmplatz/setup
[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/filmplatz.service <<'UNIT'
[Unit]
After=filmplatz-setup.service
Requires=filmplatz-setup.service
ConditionPathExists=/etc/filmplatz/konto.json
ConditionPathExists=!/var/lib/filmplatz/.albumist-oci/a136.stop
StartLimitBurst=3
StartLimitIntervalSec=900
[Service]
User=filmplatz
WorkingDirectory=/var/lib/filmplatz/.albumist-oci/a136-runner
UMask=0077
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ReadWritePaths=/var/lib/filmplatz
LimitCORE=0
MemoryHigh=8G
MemoryMax=9G
MemorySwapMax=1G
CPUQuota=200%
TasksMax=512
Environment=ALBUMIST_OCI=/var/lib/filmplatz/.albumist-oci OMP_NUM_THREADS=2 NUMBA_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
Environment=PLAYWRIGHT_BROWSERS_PATH=/var/lib/filmplatz/.albumist-oci/werkzeuge/browser
ExecStartPre=/usr/bin/python3 -I /opt/filmplatz/selbsttest.py bereit
ExecStart=/bin/bash ./run.sh
Restart=on-failure
RestartSec=60
TimeoutStartSec=180
[Install]
WantedBy=multi-user.target
UNIT
cat > /usr/local/sbin/filmplatz <<'CTL'
#!/bin/bash
set -euo pipefail
ulimit -c 0
exec 8>/run/filmplatz-konto.lock
flock -n 8 || exit 75
V=/opt/filmplatz/selbsttest.py
als() { runuser -u filmplatz -- env -i HOME=/var/lib/filmplatz PATH=/usr/bin:/bin /usr/bin/python3 -I "$V" "$1"; }
case "${1:-test}" in
  anmelden)
    systemctl start filmplatz-setup.service
    python3 -I "$V" konto
    als anmelden
    als bereit
    systemctl enable --now filmplatz.service
    ;;
  test) als dienst ;;
  erneut) systemctl start filmplatz-setup.service ;;
  halt) systemctl disable --now filmplatz.service ;;
  *) exit 2 ;;
esac
CTL
chmod 755 /usr/local/sbin/filmplatz
systemctl daemon-reload
systemctl enable --now --no-block filmplatz-setup.service

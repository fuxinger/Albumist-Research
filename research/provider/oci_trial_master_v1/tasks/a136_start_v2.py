#!/usr/bin/env python3
"""A136 Stufe B2: Listener-Start per Cron und Wächter für App-main. Kein Root, keine neuen Zugangsdaten.

Einmal vom privaten Queue-Läufer ohne Argumente gestartet (unter dessen private-task.lock und
telemetry.lock): prüft die Anmeldung aus B1, legt ~/.albumist-oci/a136/ an, kopiert sich als
waechter.py dorthin, schreibt listener.sh und ergänzt die Crontab um drei markierte Zeilen. Danach
startet Cron jede Minute den Listener unter einem exklusiven flock (Neustart binnen 2 Minuten; nie
nach der Frist; bei a136.stop beendet er einen laufenden Listener) und alle 2 Minuten den Wächter.
Der Bericht geht als Terminal-Ref oracle-a136-start-v2-terminal in das private Logs-Repo.

r2 (Works Gegenprüfung von r1, Research handoffs/chatgpt-20261215-A136-B2-r1.md): F1 Stopp-Datei und frische Uhr vor
jeder Push-Anfrage (auch Wiederholungen) und vor der Crontab-Änderung, bei Stopp oder Fristende endet der Durchgang
ohne Auslöser; F2 der Läufer muss genau beim freigegebenen Repo angemeldet sein (gitHubUrl aus .runner), sonst wird
keine Datei angelegt und die Crontab nicht angefasst.

Wächter (Cron, Argument „waechter“): liest App-main aus der öffentlichen Ref-Liste und meldet einen
neuen Stand als ausloeser/app-main.json auf Logs-main (Deploy-Key wie telemetry.py; dieser Push
startet oracle-kampagne). Er nimmt telemetry.lock nie, damit Steuerung und Lebenszeichen nicht
blockieren; abgelehnte Pushes holt er neu und wiederholt sie. Vertrag: a136/SCHNITTSTELLE.md im
Logs-Repo.
"""
from __future__ import annotations

import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

ID = 'a136-start-v2'
UTC = dt.timezone.utc
DEADLINE = dt.datetime(2027, 1, 6, 22, 59, tzinfo=UTC)
LOGS_REMOTE = 'ssh://git@ssh.github.com:443/fuxinger/Albumist-Research-Logs.git'
APP_REFS = 'https://github.com/fuxinger/albumist-ios.git/info/refs?service=git-upload-pack'
MARK = ' # albumist-a136-v1'
AUSLOESER = 'ausloeser/app-main.json'
STAND = 'stand.json'
NEU_MELDEN = dt.timedelta(minutes=30)
LAUF_HOECHSTENS = dt.timedelta(hours=13)   # länger als jeder Job (720 min): ein so alter laeuft-Eintrag ist verwaist
MAX_MELDUNGEN = 3
RUNNER_NAME = 'albumist-oracle-a136'
# Genau die Adresse, mit der B1 angemeldet hat (config.sh --url, a136_register_runner_v1.py). Zulässig ist nur noch
# derselbe Text mit einem Schrägstrich am Ende; jede andere Schreibweise (.git, http, Groß/klein, Unterpfad) gilt als
# fremd. Ein .runner mit doppelten Schlüsseln ist mehrdeutig.
RUNNER_URLS = ('https://github.com/fuxinger/Albumist-Research-Logs',
               'https://github.com/fuxinger/Albumist-Research-Logs/')
IDENT = b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
SHA_RE = re.compile(r'[0-9a-f]{40}')
PFAD_RE = re.compile(r'/[A-Za-z0-9/._-]+')
LISTENER_SH = """#!/bin/sh
# A136: startet den Listener des Oracle-Läufers (Cron @reboot und jede Minute). Ein exklusiver flock verhindert einen
# zweiten Listener. Nach der Frist (2027-01-06 22:59 UTC) oder solange a136.stop existiert, startet nichts, und ein
# laufender Listener wird mit SIGTERM beendet (er beendet sich geordnet).
R='{wurzel}'
if [ -e "$R/a136.stop" ] || [ "$(/usr/bin/date -u +%s)" -ge {frist} ]; then
  /usr/bin/pkill -TERM -u "$(/usr/bin/id -u)" -f "^$R/a136-runner/bin/Runner.Listener" || true
  exit 0
fi
L="$R/a136/listener.log"
if [ -f "$L" ] && [ "$(/usr/bin/stat -c %s "$L")" -gt 10485760 ]; then /usr/bin/mv -f "$L" "$L.1"; fi
cd "$R/a136-runner" || exit 0
exec /usr/bin/flock -n -o "$R/a136/listener.lock" ./run.sh >>"$L" 2>&1
"""


def need(ok, code):
    if not ok:
        raise ValueError(code)


class Halt(Exception):
    """Stopp-Datei oder Fristende: der Durchgang endet ohne Auslöser und ohne Fehler."""


def jetzt() -> dt.datetime:
    return dt.datetime.now(UTC)


def iso(t: dt.datetime) -> str:
    return t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def von_iso(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=UTC)


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def json_bytes(x) -> bytes:
    return (json.dumps(x, sort_keys=True, indent=1, ensure_ascii=False) + '\n').encode()


def atomar(p: Path, daten: bytes, modus: int = 0o600) -> None:
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix='.' + p.name + '-')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(daten)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, modus)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def halt_pruefen(r: Path, uhr=None, vorlauf: dt.timedelta = dt.timedelta(0)) -> None:
    """Vor jeder Push-Anfrage und vor der Crontab-Änderung: Stopp-Datei und eine frisch gelesene Uhr."""
    if (r / 'a136.stop').exists():
        raise Halt('A136_STOP')
    if (uhr or jetzt)() + vorlauf >= DEADLINE:
        raise Halt('DEADLINE')


def wurzel() -> Path:
    r = Path(pwd.getpwuid(os.getuid()).pw_dir) / '.albumist-oci'
    need(os.getuid() != 0 and r.is_dir() and r.resolve() == r and r.stat().st_uid == os.getuid(), 'ROOT_SCOPE')
    return r


# ---------------------------------------------------------------- App-main aus der öffentlichen Ref-Liste

def main_aus_refs(daten: bytes) -> str:
    """refs/heads/main aus der Ref-Liste des Git-Smart-HTTP-Protokolls (pkt-line, Version 0/1)."""
    i, gefunden = 0, None
    while i + 4 <= len(daten):
        try:
            laenge = int(daten[i:i + 4], 16)
        except ValueError:
            raise ValueError('APP_REFS_FORMAT') from None
        if laenge < 4:                       # 0000 flush, 0001/0002 Trenner
            i += 4
            continue
        need(i + laenge <= len(daten), 'APP_REFS_FORMAT')
        zeile = daten[i + 4:i + laenge].split(b'\0', 1)[0].rstrip(b'\n')
        i += laenge
        teile = zeile.split(b' ')
        if len(teile) == 2 and teile[1] == b'refs/heads/main':
            gefunden = teile[0].decode('ascii', 'replace')
    need(gefunden is not None and SHA_RE.fullmatch(gefunden), 'APP_MAIN_FEHLT')
    return gefunden


def app_main(url: str = APP_REFS) -> str:
    req = urllib.request.Request(url, headers={'User-Agent': 'git/2.43.0 albumist-a136'})
    with urllib.request.urlopen(req, timeout=20) as f:
        need(f.status == 200, 'APP_REFS_STATUS')
        daten = f.read(8 * 1024 * 1024 + 1)
    need(len(daten) <= 8 * 1024 * 1024, 'APP_REFS_GROESSE')
    return main_aus_refs(daten)


# ---------------------------------------------------------------- Logs-Repo über den Deploy-Key (dulwich)

def _refs(client, path) -> dict:
    r = client.get_refs(path)
    return getattr(r, 'refs', r)


def ohne_signatur(porcelain) -> dict:
    """Nie signieren, auch wenn eine Git-Konfiguration es verlangt (neuere dulwich lesen commit.gpgsign)."""
    import inspect
    return {'sign': False} if 'sign' in inspect.signature(porcelain.commit).parameters else {}


class Logs:
    """Liest und schreibt Logs-main wie telemetry.py, ohne telemetry.lock: bei Ablehnung neu holen, höchstens 3-mal."""

    def __init__(self, remote: str, ssh_command, arbeit: Path, pause=time.sleep, vor_push=lambda: None):
        self.remote, self.ssh, self.arbeit, self.pause = remote, ssh_command, arbeit, pause
        self.vor_push = vor_push   # wirft Halt bei Stopp oder Fristende (F1)

    def _kw(self) -> dict:
        return {'ssh_command': self.ssh} if self.ssh else {}

    def _klonen(self, tmp: Path) -> Path:
        from dulwich import porcelain
        ziel = tmp / 'repo'
        porcelain.clone(self.remote, str(ziel), branch='main', **self._kw()).close()
        return ziel

    def lesen(self, pfad: str):
        self.arbeit.mkdir(mode=0o700, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='a136-lesen-', dir=str(self.arbeit)) as t:
            p = self._klonen(Path(t)) / pfad
            return p.read_bytes() if p.is_file() and not p.is_symlink() else None

    def schreiben(self, pfad: str, inhalt: bytes, nachricht: bytes) -> str:
        from dulwich import porcelain
        from dulwich.client import get_transport_and_path
        need(b'skip' not in nachricht.lower(), 'SPERRMARKE')
        self.arbeit.mkdir(mode=0o700, exist_ok=True)
        grund = 'PUSH'
        for versuch in range(3):
            self.vor_push()
            with tempfile.TemporaryDirectory(prefix='a136-schreiben-', dir=str(self.arbeit)) as t:
                repo = self._klonen(Path(t))
                ziel = repo / pfad
                ziel.parent.mkdir(parents=True, exist_ok=True)
                need(not ziel.is_symlink(), 'ZIEL_SYMLINK')
                ziel.write_bytes(inhalt)
                porcelain.add(str(repo), paths=[str(ziel)])
                commit = porcelain.commit(str(repo), message=nachricht, author=IDENT, committer=IDENT,
                                          **ohne_signatur(porcelain))
                self.vor_push()   # nach Klon und Commit, unmittelbar vor der Push-Anfrage (F1)
                try:
                    porcelain.push(str(repo), self.remote, refspecs=[b'refs/heads/main:refs/heads/main'], **self._kw())
                except Exception as e:  # noqa: BLE001 - abgelehnt (main bewegt) oder Netz: neu holen
                    grund = 'PUSH_' + type(e).__name__
                    self.pause(2 + 3 * versuch)
                    continue
                client, path = get_transport_and_path(self.remote, **self._kw())
                if _refs(client, path).get(b'refs/heads/main') == commit:
                    return commit.decode('ascii')
                grund = 'PUSH_READBACK'
                self.pause(2 + 3 * versuch)
        raise ValueError(grund)


# ---------------------------------------------------------------- Wächter

def ausloeser(app: str, versuch: int, t: dt.datetime) -> bytes:
    return json_bytes({'schema': 'albumist-a136-ausloeser-v1', 'art': 'app-main', 'app_commit': app,
                       'versuch': versuch, 'gemeldet_utc': iso(t)})


def nachricht(app: str, versuch: int) -> bytes:
    return ('A136 Wächter: App-main %s (Meldung %d)' % (app[:12], versuch)).encode()


def waechter_schritt(z: dict, app: str, stand_lesen, melden, t: dt.datetime) -> dict:
    """Ein Schritt, rein und testbar. stand_lesen() -> dict oder None; melden(app, versuch) -> Logs-Commit."""
    z = dict(z)
    z['geprueft_utc'] = iso(t)
    if z.get('app_commit') != app:
        commit = melden(app, 1)
        for k in ('bestaetigt_utc', 'grund', 'wartet_auf_lauf'):
            z.pop(k, None)
        z.update(app_commit=app, versuch=1, gemeldet_utc=iso(t), status='GEMELDET',
                 naechste_pruefung_utc=iso(t + NEU_MELDEN), logs_commit=commit)
        return z
    if z.get('status') != 'GEMELDET' or t < von_iso(z['naechste_pruefung_utc']):
        return z
    stand = stand_lesen() or {}
    angenommen = ((stand.get('app_main') or {}).get('angenommen') or {}).get('app_commit')
    if angenommen == app:
        z.pop('wartet_auf_lauf', None)
        z.update(status='BESTAETIGT', bestaetigt_utc=iso(t))
        return z
    laeuft = stand.get('laeuft') or {}
    try:
        seit = von_iso(laeuft['seit_utc']) if laeuft else None
    except (KeyError, TypeError, ValueError):
        seit = None
    if seit is not None and t - seit < LAUF_HOECHSTENS:
        # Ein Lauf arbeitet gerade (z. B. eine lange Kampagne): der Stand wartet in der Reihe, kein neues Melden.
        z.update(naechste_pruefung_utc=iso(t + NEU_MELDEN), wartet_auf_lauf=laeuft.get('run_id'))
        return z
    if z.get('versuch', 1) >= MAX_MELDUNGEN:
        z.pop('wartet_auf_lauf', None)
        z.update(status='UNBESTAETIGT', grund='A136_AUSLOESER_UNBESTAETIGT')
        return z
    v = z.get('versuch', 1) + 1
    commit = melden(app, v)
    z.pop('wartet_auf_lauf', None)
    z.update(versuch=v, gemeldet_utc=iso(t), naechste_pruefung_utc=iso(t + NEU_MELDEN), logs_commit=commit)
    return z


def waechter(r: Path, logs=None, app_lesen=app_main, t=None, uhr=None) -> int:
    home = r / 'a136'
    with (home / 'waechter.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 0
        pfad = home / 'waechter.json'
        z = json.loads(pfad.read_text()) if pfad.is_file() else {}
        z['schema'] = 'albumist-a136-waechter-v1'
        uhr = uhr or jetzt
        t = t or uhr()
        if (r / 'a136.stop').exists() or t >= DEADLINE:
            z.update(angehalten=True, geprueft_utc=iso(t))
            atomar(pfad, json_bytes(z))
            return 0
        z.pop('angehalten', None)
        z.pop('halt', None)

        def melden(a: str, v: int) -> str:
            halt_pruefen(r, uhr)          # Ref-Abruf und Klon können dauern: vor dem Melden neu prüfen (F1)
            return logs.schreiben(AUSLOESER, ausloeser(a, v, t), nachricht(a, v))
        try:
            if logs is None:
                sys.path.insert(0, str(r))
                import telemetry as tel
                need(tel.REMOTE == LOGS_REMOTE, 'REMOTE_SCOPE')
                logs = Logs(tel.REMOTE, tel.SSH, home / 'tmp')
            logs.vor_push = lambda: halt_pruefen(r, uhr)   # auch vor jeder Wiederholung im Logs-Repo
            app = app_lesen()
            neu = waechter_schritt(z, app, lambda: json.loads(logs.lesen(STAND) or b'null'), melden, t)
            for k in ('fehler', 'fehler_utc'):
                neu.pop(k, None)
            neu['fehler_folge'] = 0
        except Halt as e:
            # kein Auslöser, kein Fehler; der Stand gilt als nicht gemeldet und wird nach dem Stopp neu gemeldet
            neu = dict(z, angehalten=True, halt=str(e), geprueft_utc=iso(uhr()))
        except Exception as e:  # noqa: BLE001 - nächster Takt versucht es wieder; der Grund steht im Zustand
            neu = dict(z, fehler=str(e)[:80] if isinstance(e, ValueError) else type(e).__name__, fehler_utc=iso(t),
                       fehler_folge=z.get('fehler_folge', 0) + 1)
        atomar(pfad, json_bytes(neu))
        return 0


# ---------------------------------------------------------------- Einrichtung (einmal aus der Queue)

def listener_sh(r: Path) -> str:
    need(PFAD_RE.fullmatch(str(r)) is not None, 'PFAD')
    return LISTENER_SH.replace('{wurzel}', str(r)).replace('{frist}', str(int(DEADLINE.timestamp())))


def cron_zeilen(r: Path, python: str) -> list:
    for p in (str(r), python):
        need(PFAD_RE.fullmatch(p) is not None, 'PFAD')
    h = r / 'a136'
    return ['@reboot /bin/sh %s%s' % (h / 'listener.sh', MARK),
            '* * * * * /bin/sh %s%s' % (h / 'listener.sh', MARK),
            '*/2 * * * * /usr/bin/timeout --kill-after=10 110 %s %s waechter >%s 2>&1%s'
            % (python, h / 'waechter.py', h / 'waechter-last.log', MARK)]


def neue_crontab(alt: str, zeilen: list) -> str:
    """Fremde Zeilen bleiben unverändert, eigene (Marke) werden ersetzt: wiederholbar ohne Doppel."""
    behalten = [z for z in alt.splitlines() if not z.rstrip().endswith(MARK.strip())]
    return '\n'.join(behalten + list(zeilen)) + '\n'


def crontab_lesen(crontab: str, env: dict) -> str:
    p = subprocess.run([crontab, '-l'], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=15, check=False)
    if p.returncode != 0 and b'no crontab' in p.stderr.lower():
        return ''
    need(p.returncode == 0 and len(p.stdout) <= 65536, 'CRONTAB_LESEN')
    return p.stdout.decode('utf-8')


def listener_pid(runner: Path):
    ziel = str(runner / 'bin' / 'Runner.Listener')
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():
            continue
        try:
            if p.stat().st_uid != os.getuid():
                continue
            argv0 = (p / 'cmdline').read_bytes().split(b'\0', 1)[0].decode(errors='replace')
        except OSError:
            continue
        if argv0 == ziel:
            return int(p.name)
    return None


def letzte_zeilen(p: Path, n: int = 20) -> list:
    try:
        with p.open('rb') as f:
            f.seek(max(0, p.stat().st_size - 16384))
            text = f.read().decode('utf-8', 'replace')
    except OSError:
        return []
    return [z[:200] for z in text.splitlines() if z.strip()][-n:]


def _ohne_doppel(paare: list) -> dict:
    schluessel = [k for k, _ in paare]
    need(len(schluessel) == len(set(schluessel)), 'B1_RUNNER_MEHRDEUTIG')
    return dict(paare)


def laeufer_pruefen(runner: Path, bericht: dict) -> None:
    """F2: Name und Repo des angemeldeten Läufers aus .runner (ohne Geheimnisse, die stehen in .credentials). Nur der
    Läufer von B1 am freigegebenen Logs-Repo zählt; fehlend, fremd oder mehrdeutig heißt: nichts anlegen."""
    p = runner / '.runner'
    need(p.is_file() and not p.is_symlink() and p.stat().st_size <= 65536, 'B1_LAEUFER')
    try:
        info = json.loads(p.read_text(encoding='utf-8-sig'), object_pairs_hook=_ohne_doppel)
    except (OSError, UnicodeDecodeError):
        raise ValueError('B1_RUNNER_UNLESBAR') from None
    except ValueError as e:
        raise ValueError('B1_RUNNER_MEHRDEUTIG' if 'MEHRDEUTIG' in str(e) else 'B1_RUNNER_UNLESBAR') from None
    need(isinstance(info, dict), 'B1_RUNNER_UNLESBAR')
    bericht['runner_name'], bericht['runner_repo'] = info.get('agentName'), info.get('gitHubUrl')
    need(bericht['runner_name'] == RUNNER_NAME, 'B1_NAME')
    need(isinstance(bericht['runner_repo'], str) and bericht['runner_repo'] in RUNNER_URLS, 'B1_REPO')


def voraussetzungen(r: Path, runner: Path, bericht: dict) -> None:
    """Vor der ersten Datei und noch einmal unmittelbar vor der Crontab-Änderung (F1, F2)."""
    try:
        halt_pruefen(r, vorlauf=dt.timedelta(minutes=10))
    except Halt as e:
        raise ValueError(str(e)) from None
    laeufer_pruefen(runner, bericht)


def installieren(r: Path, python: str, quelle: bytes, crontab: str = '/usr/bin/crontab',
                 warte_listener: float = 75, bericht=None) -> dict:
    """Schreibt in `bericht` (auch bei Blockiert stehen Name und Repo des Läufers darin)."""
    bericht = {} if bericht is None else bericht
    reg = r / 'a136-registration.json'
    need(reg.is_file() and not reg.is_symlink() and reg.stat().st_size <= 65536, 'B1_BERICHT')
    need(json.loads(reg.read_text()).get('status') == 'CONFIGURED', 'B1_NICHT_KONFIGURIERT')
    runner = r / 'a136-runner'
    need(all((runner / n).is_file() for n in ('.runner', 'run.sh', 'bin/Runner.Listener')), 'B1_LAEUFER')
    voraussetzungen(r, runner, bericht)   # vor der ersten Datei
    need(Path(python).is_file(), 'PYTHON')
    home = r / 'a136'
    home.mkdir(mode=0o700, exist_ok=True)
    st = home.lstat()
    need(st.st_uid == os.getuid() and not home.is_symlink() and st.st_mode & 0o022 == 0, 'A136_ORDNER')
    (home / 'tmp').mkdir(mode=0o700, exist_ok=True)
    atomar(home / 'waechter.py', quelle, 0o600)
    atomar(home / 'listener.sh', listener_sh(r).encode(), 0o700)
    env = {'HOME': str(r.parent), 'PATH': '/usr/bin:/bin', 'LC_ALL': 'C'}
    alt = crontab_lesen(crontab, env)
    neu = neue_crontab(alt, cron_zeilen(r, python))
    sicherung = home / ('crontab-vor-%s.txt' % ID)
    if not sicherung.exists():
        atomar(sicherung, alt.encode())
    voraussetzungen(r, runner, bericht)   # Stopp, Frist und Läufer unmittelbar vor der Crontab-Änderung
    subprocess.run([crontab, '-'], input=neu.encode(), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                   timeout=15, check=True)
    need(crontab_lesen(crontab, env) == neu, 'CRONTAB_READBACK')
    bericht.update(cron_zeilen=len(cron_zeilen(r, python)), waechter_sha256=sha256(quelle),
                   listener_sh_sha256=sha256(listener_sh(r).encode()))
    bis = time.monotonic() + warte_listener
    pid = listener_pid(runner)
    while pid is None and time.monotonic() < bis:
        time.sleep(3)
        pid = listener_pid(runner)
    bericht['listener_gesehen'] = pid is not None
    bericht['listener_log'] = letzte_zeilen(home / 'listener.log')
    bericht['status'] = 'INSTALLED' if pid is not None else 'INSTALLED_LISTENER_NOT_SEEN'
    return bericht


def veroeffentlichen(r: Path, tel, bericht: dict) -> None:
    """Terminal-Ref wie Stufe A, aber ohne telemetry.lock: die Queue hält ihn während dieser Aufgabe selbst."""
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref = ('refs/heads/oracle-' + ID + '-terminal').encode()
    client, path = get_transport_and_path(tel.REMOTE, ssh_command=tel.SSH)
    need(ref not in _refs(client, path), 'REPORT_EXISTS')
    with tempfile.TemporaryDirectory(prefix='a136-report-', dir=str(r)) as tmp:
        repo = Path(tmp) / 'repo'
        porcelain.clone(tel.REMOTE, str(repo), branch='main', ssh_command=tel.SSH).close()
        ziel = repo / ('oracle-' + ID + '.json')
        ziel.write_bytes(json_bytes(bericht))
        porcelain.add(str(repo), paths=[str(ziel)])
        commit = porcelain.commit(str(repo), message=b'A136 B2 r2 listener and watcher terminal', author=IDENT,
                                  committer=IDENT, **ohne_signatur(porcelain))
        porcelain.push(str(repo), tel.REMOTE, refspecs=[tel.BRANCH + b':' + ref], ssh_command=tel.SSH)
        need(_refs(client, path).get(ref) == commit, 'REPORT_READBACK')


def einrichten() -> int:
    r = wurzel()
    need(os.uname().machine == 'aarch64', 'HOST')
    need(jetzt() + dt.timedelta(minutes=10) < DEADLINE, 'DEADLINE')
    need(not (r / 'a136.stop').exists(), 'A136_STOP')
    sys.path.insert(0, str(r))
    import telemetry as tel
    need(tel.REMOTE == LOGS_REMOTE, 'REMOTE_SCOPE')
    os.umask(0o077)
    quelle = Path(__file__).read_bytes()
    bericht = {'schema': 'albumist-a136-start-v1', 'id': ID, 'source_sha256': sha256(quelle), 'status': 'BLOCKED'}
    try:
        installieren(r, sys.executable, quelle, bericht=bericht)
    except Exception as e:  # noqa: BLE001 - Grund in den Bericht, nie Befehlsausgaben oder Pfade mit Geheimnissen
        bericht['grund'] = str(e)[:80] if isinstance(e, ValueError) else type(e).__name__
    bericht['utc'] = iso(jetzt())
    if (r / 'a136').is_dir():
        atomar(r / 'a136' / 'start.json', json_bytes(bericht))
    veroeffentlichen(r, tel, bericht)
    print('A136_START_' + bericht['status'], flush=True)
    return 0 if bericht['status'] == 'INSTALLED' else 75


if __name__ == '__main__':
    try:
        if sys.argv[1:] == ['waechter']:
            sys.exit(waechter(wurzel()))
        need(len(sys.argv) == 1, 'ARGS')
        sys.exit(einrichten())
    except Exception as e:  # noqa: BLE001
        print('A136_START_BLOCKED', type(e).__name__, file=sys.stderr)
        sys.exit(75)

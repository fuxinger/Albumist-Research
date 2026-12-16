"""A148: ChatGPTs Grenzfall-Satz (PANEL-R4) und seine Profile durch die Reiseerkennung der App.

Unabhängiger Harness zu `BoundaryPanelExportTests` im App-Repo: prüft die Pins, gibt Swift eine Kopie nur aus
manifest.json, input/ und actions/ (reference/ und truth/ fehlen dort wirklich), baut und exportiert, belegt je Fall
den Kontext (`a148-boundary-context/1`) und lässt ChatGPTs `boundary_compare.py` vergleichen. Kein Tor, keine
Kosten, nur synthetische Daten. Aufruf und Flag-Regeln: README.md.
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

SHA_RE = re.compile(r'^[0-9a-f]{40}$')
HEX64_RE = re.compile(r'^[0-9a-f]{64}$')
# Quellstellen, die die App am gepinnten Stand haben muss, damit ein Flag gilt (gelesen, nie angenommen).
KERN_FUENF = ('Sources/AlbumistCore/Trips/TripDetector.swift', re.compile(r'public var minPhotos: Int = 5\b'))
EXPORT_TEST = 'Tests/AlbumistEngineTests/BoundaryPanelExportTests.swift'
HEIM_RADIUS_M = 1_000


class Abbruch(Exception):
    """Ein Pin oder eine Voraussetzung stimmt nicht: kein Fall wird gemessen."""


def sha256(daten: bytes) -> str:
    return hashlib.sha256(daten).hexdigest()


def kanonisch(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def satz_pruefen(panel: Path, manifest_sha: str) -> dict:
    """Manifest gegen den unabhängig gepinnten Hash, dann jede input/actions-Datei gegen ihre Manifestzeile."""
    if not HEX64_RE.match(manifest_sha):
        raise Abbruch('MANIFEST_PIN_FORM')
    roh = (panel / 'manifest.json').read_bytes()
    if sha256(roh) != manifest_sha:
        raise Abbruch('MANIFEST_PIN')
    m = json.loads(roh)
    if m.get('schema') not in ('a141-boundary-manifest/1', 'a141-variant-manifest/1') or not SHA_RE.match(str(m.get('app_commit'))):
        raise Abbruch('MANIFEST_SCHEMA')
    for zeile in m['cases']:
        for ordner, feld in (('input', 'input_sha256'), ('actions', 'actions_sha256')):
            if sha256((panel / ordner / (zeile['case'] + '.json')).read_bytes()) != zeile[feld]:
                raise Abbruch('DATEI_PIN:%s/%s' % (ordner, zeile['case']))
    return m


def nur_eingabe(panel: Path, ziel: Path) -> None:
    """Was Swift sehen darf: manifest.json (nur Hashes und Zählungen), input/, actions/. Nie reference/ oder truth/."""
    ziel.mkdir(parents=True)
    shutil.copy2(panel / 'manifest.json', ziel / 'manifest.json')
    for ordner in ('input', 'actions'):
        shutil.copytree(panel / ordner, ziel / ordner)


def git(app: Path, *args) -> str:
    return subprocess.run(['git', '-C', str(app), *args], check=True, capture_output=True, text=True).stdout.strip()


def app_pruefen(app: Path, commit: str) -> dict:
    """Kopf und sauberer Baum am Manifest-Pin; die Quellstellen der Flags werden gelesen."""
    kopf = git(app, 'rev-parse', 'HEAD')
    sauber = git(app, 'status', '--porcelain') == ''
    pfad, muster = KERN_FUENF
    kern_fuenf = bool(muster.search((app / pfad).read_text(encoding='utf-8')))
    return {'kopf': kopf, 'kopf_gleich': kopf == commit, 'sauber': sauber, 'kern_fuenf': kern_fuenf,
            'export_test': (app / EXPORT_TEST).is_file()}


def abstand_m(a: dict, b: dict) -> float:
    p1, p2 = math.radians(a['lat']), math.radians(b['lat'])
    h = (math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b['lon'] - a['lon']) / 2) ** 2)
    return 2 * 6_371_000 * math.asin(min(1.0, math.sqrt(h)))


def heimuhr_utc(eingabe: dict, aktionen: dict) -> bool:
    """Die Erkennung zählt Tage auf der Uhr UTC (der Rahmen des Satzes für das Zuhause). Das stimmt, wenn jedes Foto am
    bestätigten Zuhause (ohne eines: jedes Foto) Versatz 0 hat; Ziele mit eigener Uhr (DST-Fälle) betrifft das nicht."""
    heime = aktionen.get('confirmed_home_locations') or []
    for asset in eingabe['assets']:
        if asset.get('offset_minutes') in (None, 0):
            continue
        ort = asset.get('location')
        if not heime or (ort and any(abstand_m(ort, h) <= HEIM_RADIUS_M for h in heime)):
            return False
    return True


def kontext(zeile: dict, commit: str, beobachtung: bytes, eingabe: dict, aktionen: dict, app: dict, bau_ok: bool) -> dict:
    flags = {
        'build_verified': bau_ok and app['kopf_gleich'] and app['sauber'],
        'input_replayed': True,
        'clock_geocoder_controlled': heimuhr_utc(eingabe, aktionen),
        'home_context_controlled': len(aktionen.get('confirmed_home_locations') or []) <= 1,
        'classification_complete': bau_ok,
        'core_scope_complete': bau_ok,
        'core_config_five': app['kern_fuenf'],
        # Vorschläge exportiert der Test nicht (null); R2 hat die App noch nicht; Akteure kennt die App nicht.
        'proposal_scope_complete': False,
        'r2_active': False,
        'shared_actor_controlled': False,
    }
    return {'schema': 'a148-boundary-context/1', 'data_class': 'synthetic', 'case': zeile['case'], 'app_commit': commit,
            'input_sha256': zeile['input_sha256'], 'actions_sha256': zeile['actions_sha256'],
            'observation_sha256': sha256(beobachtung), 'evidence_kind': 'native_reported', 'flags': flags}


def swift(app: Path, logs: Path, umgebung: dict) -> dict:
    """Bauen und exportieren; Rückgabe-Codes und Dauer, die Logs als Dateien."""
    erg = {}
    for name, befehl in (('bau', ['swift', 'build', '--build-tests']),
                         ('export', ['swift', 'test', '--skip-build', '--filter', 'BoundaryPanelExportTests/exportPanel'])):
        start = time.monotonic()
        with (logs / (name + '.log')).open('wb') as log:
            rc = subprocess.run(befehl, cwd=app, env=umgebung, stdout=log, stderr=subprocess.STDOUT, timeout=3600).returncode
        erg[name] = {'rc': rc, 'sekunden': round(time.monotonic() - start, 1)}
        if rc != 0 and name == 'bau':
            break
    return erg


def app_vorbedingung(app: dict) -> None:
    if not app['kopf_gleich'] or not app['sauber']:
        raise Abbruch('APP_PIN_ODER_BAUM')
    if not app['export_test']:
        raise Abbruch('EXPORT_TEST_FEHLT')


def swift_ok(laeufe: dict) -> bool:
    # Presence of an export record does not mean the export succeeded.
    return all(type(laeufe.get(k, {}).get('rc')) is int and laeufe[k]['rc'] == 0
               for k in ('bau', 'export'))


def bericht_vollstaendig(bericht: dict, m: dict, manifest_sha: str, comparison_commit: str) -> bool:
    # Transport, not a product gate: FINDING and measured UNMEASURED are allowed.
    try:
        s, rows = bericht['summary'], bericht['records']
        expected = [r['case'] for r in m['cases']]
        if (s['schema'] != 'a148-boundary-summary/1' or s['not_a_gate'] is not True
                or s['manifest_sha256'] != manifest_sha or s['comparison_commit'] != comparison_commit
                or s['app_commit'] != m['app_commit'] or s['planned'] != len(expected)
                or [r['case'] for r in rows] != expected):
            return False
        return all(r['status'] in ('PASS', 'FINDING', 'UNMEASURED')
                   and r['evidence_kind'] == 'native_reported'
                   and HEX64_RE.fullmatch(r['observation_sha256'])
                   and HEX64_RE.fullmatch(r['context_sha256']) for r in rows)
    except (KeyError, TypeError, AttributeError):
        return False


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--panel', type=Path, required=True)
    p.add_argument('--manifest-sha256', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--vergleich', type=Path, required=True, help='kampagnen/referenz-v2 am Vergleichs-Commit')
    p.add_argument('--referenz', type=Path, required=True, help='Ordner mit reference.py und contract_policy.py (Pins)')
    p.add_argument('--comparison-commit', required=True)
    a = p.parse_args(argv)
    for key in ('app', 'panel', 'out', 'vergleich', 'referenz'):
        setattr(a, key, getattr(a, key).resolve())
    a.out.mkdir(parents=True)  # neu, nie überschreiben
    m = satz_pruefen(a.panel, a.manifest_sha256)
    commit = m['app_commit']
    app = app_pruefen(a.app, commit)
    app_vorbedingung(app)
    nur_eingabe(a.panel, a.out / 'eingabe')
    satz_pruefen(a.out / 'eingabe', a.manifest_sha256)
    for ordner in ('beobachtungen', 'kontexte', 'logs'):
        (a.out / ordner).mkdir()
    umgebung = dict(os.environ, ALBUMIST_BOUNDARY_PANEL=str(a.out / 'eingabe'),
                    ALBUMIST_BOUNDARY_OUT=str(a.out / 'beobachtungen'), ALBUMIST_BOUNDARY_APP_COMMIT=app['kopf'])
    laeufe = swift(a.app, a.out / 'logs', umgebung)
    app_nachher = app_pruefen(a.app, commit)
    satz_pruefen(a.out / 'eingabe', a.manifest_sha256)
    bau_ok = swift_ok(laeufe) and app_nachher == app
    for zeile in m['cases']:
        datei = a.out / 'beobachtungen' / (zeile['case'] + '.json')
        if not datei.is_file():
            continue  # fehlt: der Vergleich zählt MISSING_EXPORT
        eingabe = json.loads((a.out / 'eingabe' / 'input' / (zeile['case'] + '.json')).read_bytes())
        aktionen = json.loads((a.out / 'eingabe' / 'actions' / (zeile['case'] + '.json')).read_bytes())
        k = kontext(zeile, commit, datei.read_bytes(), eingabe, aktionen, app, bau_ok)
        (a.out / 'kontexte' / (zeile['case'] + '.json')).write_bytes(kanonisch(k) + b'\n')
    pfad = os.pathsep.join([str(a.referenz), str(a.vergleich)])
    vergleich = subprocess.run(
        [sys.executable, str(a.vergleich / 'boundary_compare.py'), str(a.panel), str(a.out / 'beobachtungen'),
         str(a.out / 'kontexte'), str(a.out / 'bericht.json'), '--manifest-sha256', a.manifest_sha256,
         '--comparison-commit', a.comparison_commit],
        cwd=a.vergleich, env=dict(os.environ, PYTHONPATH=pfad), capture_output=True, text=True, timeout=1800)
    lauf = {'schema': 'a148-grenzfall-lauf/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app': app,
            'manifest_sha256': a.manifest_sha256, 'comparison_commit': a.comparison_commit, 'swift': laeufe,
            'vergleich_rc': vergleich.returncode, 'vergleich_fehler': vergleich.stderr[-2000:]}
    (a.out / 'lauf.json').write_bytes(kanonisch(lauf) + b'\n')
    print(vergleich.stdout.strip() or vergleich.stderr[-2000:])
    if vergleich.returncode != 0 or not bau_ok:
        return 1
    try:
        bericht = json.loads((a.out / 'bericht.json').read_bytes())
    except (OSError, ValueError):
        return 1
    return 0 if bericht_vollstaendig(bericht, m, a.manifest_sha256, a.comparison_commit) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Abbruch as fehler:
        print('A148-Grenzfälle: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

"""A148: ChatGPTs Grenzfall-Satz (PANEL-R4) und seine Profile durch die Reiseerkennung der App.

Unabhängiger Harness zu `BoundaryPanelExportTests` im App-Repo: prüft die Pins, gibt Swift eine Kopie nur aus
manifest.json, input/ und actions/ (reference/ und truth/ fehlen dort wirklich), baut und exportiert, belegt je Fall
den Kontext (`a148-boundary-context/1`) und lässt ChatGPTs `boundary_compare.py` vergleichen. Kein Tor, keine
Kosten, nur synthetische Daten. Aufruf und Flag-Regeln: README.md.

`BoundaryPanelExportTests` kennt nur die Reiseerkennung, keine Alben. Mit `--vorschlaege` gehen dieselben Welten auch
durch die ganze Analyse (`WorldExportTests`, wie in `welten.py`), und ihre Album-Vorschläge ergänzen die Beobachtung.
Erst damit messen die Regeln, die von Alben sprechen (E30-91 R4, R5, R7; E30-58 R2). Swift sieht auch dabei weder
`truth` noch `provenance`.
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
ALBUM_FUENF = ('Sources/AlbumistCore/Proposals/OrganizationSettings.swift', re.compile(r'public var minShots = 5\b'))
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
    def steht(stelle):
        datei = app / stelle[0]
        return datei.is_file() and bool(stelle[1].search(datei.read_text(encoding='utf-8')))
    return {'kopf': kopf, 'kopf_gleich': kopf == commit, 'sauber': sauber, 'kern_fuenf': steht(KERN_FUENF),
            'album_fuenf': steht(ALBUM_FUENF), 'export_test': (app / EXPORT_TEST).is_file()}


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


def welten_schreiben(panel: Path, m: dict, ziel: Path) -> dict:
    """Der Satz als Eingabe von `WorldExportTests`: je Fall die Mediathek ohne `truth` und `provenance`, dazu das
    bestätigte Zuhause aus actions/. Rückgabe je Fall: Manifestzeile und Rohbytes für `welten.kontext`."""
    from welten import nur_eingabe as ohne_wahrheit
    (ziel / 'fixtures').mkdir(parents=True)
    faelle, uhren = {}, set()
    for zeile in m['cases']:
        name = zeile['case']
        roh = (panel / 'reference' / (name + '.json')).read_bytes()
        if sha256(roh) != zeile['fixture_sha256']:
            raise Abbruch('DATEI_PIN:reference/%s' % name)
        heime = json.loads((panel / 'actions' / (name + '.json')).read_bytes()).get('confirmed_home_locations') or []
        uhren.add(json.loads((panel / 'input' / (name + '.json')).read_bytes())['test_clock'])
        (ziel / 'fixtures' / (name + '.json')).write_bytes(ohne_wahrheit(roh))
        faelle[name] = {'zeile': {'case': name, 'fixture': name, 'fixture_sha256': zeile['fixture_sha256'],
                                  'confirmed_home': heime[0] if heime else None}, 'roh': roh}
    if len(uhren) != 1:
        raise Abbruch('UHR_NICHT_EINDEUTIG')
    uhr = uhren.pop()
    (ziel / 'manifest.json').write_bytes(kanonisch({'schema': 'a148-world-manifest/1', 'clock': uhr,
                                                    'cases': [f['zeile'] for f in faelle.values()]}))
    return {'uhr': uhr, 'faelle': faelle}


def vorschlaege_ergaenzen(kern: bytes, welt, probleme: list):
    """Die Album-Vorschläge der ganzen Analyse in die Beobachtung der Reiseerkennung. Stimmt an der Analyse etwas
    nicht (pausiert, andere Uhr, falsche Namen, andere Tage), bleiben sie `null`, also ungemessen."""
    if welt is None or probleme:
        return kern, False
    beob = json.loads(kern)
    beob['trip_proposals'] = [v['members'] for v in welt['proposals'] if v['kind'] == 'trip' and v['members']]
    beob['place_proposals'] = [v['members'] for v in welt['proposals'] if v['members'] and
                               (v['kind'].startswith('placeCollection(') or v['kind'] == 'frequentPlace')]
    return kanonisch(beob), True


def kontext(zeile: dict, commit: str, beobachtung: bytes, eingabe: dict, aktionen: dict, app: dict, bau_ok: bool,
            vorschlaege: bool = False) -> dict:
    flags = {
        'build_verified': bau_ok and app['kopf_gleich'] and app['sauber'],
        'input_replayed': True,
        'clock_geocoder_controlled': heimuhr_utc(eingabe, aktionen),
        'home_context_controlled': len(aktionen.get('confirmed_home_locations') or []) <= 1,
        'classification_complete': True,
        'core_scope_complete': True,
        'core_config_five': app['kern_fuenf'],
        # Vorschläge liefert nur `--vorschlaege` (sonst null); die Schwelle R2 wird im Quelltext gelesen.
        'proposal_scope_complete': vorschlaege,
        'r2_active': app['album_fuenf'],
        # Wer ein Foto gemacht hat, kennt die App nicht.
        'shared_actor_controlled': False,
    }
    return {'schema': 'a148-boundary-context/1', 'data_class': 'synthetic', 'case': zeile['case'], 'app_commit': commit,
            'input_sha256': zeile['input_sha256'], 'actions_sha256': zeile['actions_sha256'],
            'observation_sha256': sha256(beobachtung), 'evidence_kind': 'native_reported', 'flags': flags}


def swift(app: Path, logs: Path, umgebung: dict, vorschlaege: bool = False) -> dict:
    """Bauen und exportieren; Rückgabe-Codes und Dauer, die Logs als Dateien."""
    erg = {}
    schritte = [('bau', ['swift', 'build', '--build-tests']),
                ('export', ['swift', 'test', '--skip-build', '--filter', 'BoundaryPanelExportTests/exportPanel'])]
    if vorschlaege:
        schritte.append(('vorschlaege', ['swift', 'test', '--skip-build', '--filter', 'WorldExportTests/exportWorlds']))
    for name, befehl in schritte:
        start = time.monotonic()
        with (logs / (name + '.log')).open('wb') as log:
            rc = subprocess.run(befehl, cwd=app, env=umgebung, stdout=log, stderr=subprocess.STDOUT, timeout=3600).returncode
        erg[name] = {'rc': rc, 'sekunden': round(time.monotonic() - start, 1)}
        if rc != 0 and name == 'bau':
            break
    return erg


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--panel', type=Path, required=True)
    p.add_argument('--manifest-sha256', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--vergleich', type=Path, required=True, help='kampagnen/referenz-v2 am Vergleichs-Commit')
    p.add_argument('--referenz', type=Path, required=True, help='Ordner mit reference.py und contract_policy.py (Pins)')
    p.add_argument('--comparison-commit', required=True)
    p.add_argument('--vorschlaege', action='store_true', help='dieselben Welten auch durch die ganze Analyse (Alben)')
    a = p.parse_args(argv)
    a.out.mkdir(parents=True)  # neu, nie überschreiben
    m = satz_pruefen(a.panel, a.manifest_sha256)
    commit = m['app_commit']
    app = app_pruefen(a.app, commit)
    if not app['export_test']:
        raise Abbruch('EXPORT_TEST_FEHLT')
    nur_eingabe(a.panel, a.out / 'eingabe')
    for ordner in ('beobachtungen', 'kontexte', 'logs'):
        (a.out / ordner).mkdir()
    umgebung = dict(os.environ, ALBUMIST_BOUNDARY_PANEL=str(a.out / 'eingabe'),
                    ALBUMIST_BOUNDARY_OUT=str(a.out / 'beobachtungen'), ALBUMIST_BOUNDARY_APP_COMMIT=app['kopf'])
    if a.vorschlaege:
        import welten
        satz = welten_schreiben(a.panel, m, a.out / 'welten')
        (a.out / 'welten-beobachtungen').mkdir()
        umgebung.update(ALBUMIST_WORLDS_IN=str(a.out / 'welten'), ALBUMIST_WORLDS_OUT=str(a.out / 'welten-beobachtungen'),
                        ALBUMIST_WORLDS_APP_COMMIT=app['kopf'], ALBUMIST_WORLDS_SHARDS='4')
        referenz = welten.module_laden(a.vergleich, a.referenz, module=())['reference']
    laeufe = swift(a.app, a.out / 'logs', umgebung, a.vorschlaege)
    bau_ok = laeufe['bau']['rc'] == 0 and 'export' in laeufe
    alben = {}
    for zeile in m['cases']:
        datei = a.out / 'beobachtungen' / (zeile['case'] + '.json')
        if not datei.is_file():
            continue  # fehlt: der Vergleich zählt MISSING_EXPORT
        eingabe = json.loads((a.panel / 'input' / (zeile['case'] + '.json')).read_bytes())
        aktionen = json.loads((a.panel / 'actions' / (zeile['case'] + '.json')).read_bytes())
        mit = False
        if a.vorschlaege:
            fall = satz['faelle'][zeile['case']]
            pfad = a.out / 'welten-beobachtungen' / (zeile['case'] + '.json')
            welt = json.loads(pfad.read_bytes()) if pfad.is_file() else None
            probleme, zahlen = welten.kontext(referenz, fall['zeile'], welt, fall['roh'], app['kopf'], satz['uhr'])
            kern = datei.read_bytes()
            ganz, mit = vorschlaege_ergaenzen(kern, welt, probleme)
            (a.out / 'kern').mkdir(exist_ok=True)
            (a.out / 'kern' / datei.name).write_bytes(kern)
            datei.write_bytes(ganz)
            # Beide Wege der App müssen dieselben Reisen erkennen, sonst vergleicht der Satz zwei verschiedene Dinge.
            alben[zeile['case']] = {'gemessen': mit, 'probleme': probleme, **zahlen, 'reisen_wie_erkennung':
                                    welt is not None and welten.mengen(welt['core_trips']) ==
                                    welten.mengen(json.loads(kern)['core_trips'])}
        k = kontext(zeile, commit, datei.read_bytes(), eingabe, aktionen, app, bau_ok, mit)
        (a.out / 'kontexte' / (zeile['case'] + '.json')).write_bytes(kanonisch(k) + b'\n')
    pfad = os.pathsep.join([str(a.referenz), str(a.vergleich)])
    vergleich = subprocess.run(
        [sys.executable, str(a.vergleich / 'boundary_compare.py'), str(a.panel), str(a.out / 'beobachtungen'),
         str(a.out / 'kontexte'), str(a.out / 'bericht.json'), '--manifest-sha256', a.manifest_sha256,
         '--comparison-commit', a.comparison_commit],
        cwd=a.vergleich, env=dict(os.environ, PYTHONPATH=pfad), capture_output=True, text=True, timeout=1800)
    lauf = {'schema': 'a148-grenzfall-lauf/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app': app,
            'manifest_sha256': a.manifest_sha256, 'comparison_commit': a.comparison_commit, 'swift': laeufe,
            'alben': alben if a.vorschlaege else None,
            'vergleich_rc': vergleich.returncode, 'vergleich_fehler': vergleich.stderr[-2000:]}
    (a.out / 'lauf.json').write_bytes(kanonisch(lauf) + b'\n')
    print(vergleich.stdout.strip() or vergleich.stderr[-2000:])
    return 0 if vergleich.returncode == 0 and bau_ok else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Abbruch as fehler:
        print('A148-Grenzfälle: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

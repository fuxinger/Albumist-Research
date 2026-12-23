"""A148 F6/F8: Anlegen, erneutes Analysieren und Rückgängig in Zufalls-Mediatheken der App, verglichen mit ChatGPTs
`lifecycle_compare.py` (Vertrag `kampagnen/referenz-v2/LIFECYCLE-COMPARE.md`).

Unabhängiger Harness zu `LifecycleExportTests` im App-Repo. Er baut, lässt Swift je Seed die Eingabe (`fixture/`) und
die Wahl der App (`picks/`: „Dein Startpaket“ ohne seine Grenze von 10) schreiben, hasht die Eingabe, schreibt daraus
den Plan (`a148-lifecycle-plan/1`) und pinnt beide, bevor etwas angewendet wird. Dann führt Swift genau diesen Plan
aus (Swift bricht ab, wenn Eingabe oder Plan nicht mehr stimmen) und beobachtet fünf Stufen. Der Harness prüft die
Pins erneut, belegt je Seed den Kontext (`a148-lifecycle-context/1`) aus `evidence/` und dem Plan, und lässt ChatGPTs
Vergleich laufen. Kein Tor, keine Kosten, nur synthetische Daten. Aufruf und Flag-Regeln: README.md.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SHA_RE = re.compile(r'^[0-9a-f]{40}$')
EXPORT_TEST = 'Tests/AlbumistEngineTests/LifecycleExportTests.swift'
STUFEN = ('before', 'applied', 'reanalyzed', 'undone', 'final')
BERICHT_STATUS = ('PASS', 'FINDING', 'UNMEASURED')
# lifecycle_compare.py mit der Regel E30-116 (REGELN-A178.md, A178, 23.12.2026); ein anderer Stand wird nicht verwendet.
VERGLEICH_BLOB = '06756130bea33534f92ba06ee1538dbf60e3eaf3'


class Abbruch(Exception):
    """Ein Pin oder eine Voraussetzung stimmt nicht: kein Seed wird gemessen."""


def sha256(daten: bytes) -> str:
    return hashlib.sha256(daten).hexdigest()


def kanonisch(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def git(ordner: Path, *args) -> str:
    return subprocess.run(['git', '-C', str(ordner), *args], check=True, capture_output=True, text=True).stdout.strip()


def app_pruefen(app: Path) -> dict:
    """Kopf und sauberer Baum; der Export-Test muss am Kopf liegen."""
    return {'kopf': git(app, 'rev-parse', 'HEAD'), 'sauber': git(app, 'status', '--porcelain') == '',
            'export_test': (app / EXPORT_TEST).is_file()}


def vorpruefen(app: dict, pin: str) -> None:
    """Vor jedem Swift-Schritt: Export-Test da, Kopf gleich dem Pin, Baum sauber; sonst wird nichts gemessen."""
    if not app['export_test']:
        raise Abbruch('EXPORT_TEST_FEHLT')
    if app['kopf'] != pin:
        raise Abbruch('APP_PIN:%s' % app['kopf'])
    if not app['sauber']:
        raise Abbruch('APP_NICHT_SAUBER')


def rc_null(schritt) -> bool:
    """Ein Swift-Schritt zählt nur mit rc als ganzer Zahl 0 (nicht fehlend, kein Text, kein Wahrheitswert)."""
    return isinstance(schritt, dict) and type(schritt.get('rc')) is int and schritt['rc'] == 0


def swift_ok(laeufe: dict, app: dict, app_nachher: dict) -> bool:
    """Bau, Phase plan und Phase run mit rc 0, und die App ist nach dem Lauf derselbe saubere Stand wie vorher."""
    return all(rc_null(laeufe.get(k)) for k in ('bau', 'plan', 'run')) and app_nachher == app and app['sauber']


def bericht_vollstaendig(bericht: dict, pins: dict, plan: dict, spur_roh: bytes, kontext_roh: bytes, commit: str) -> bool:
    """Der Bericht gehört genau zu diesem Seed (Pins, Spur, Kontext, Vergleichsstand) und sein Status folgt aus seinen
    Prüfungen, Funden und Ungemessenen; sonst zählt der Seed als FEHLER."""
    try:
        gebunden = (bericht['schema'] == 'a148-lifecycle-report/1' and bericht['comparison_commit'] == commit
                    and bericht['app_commit'] == plan['app_commit'] and bericht['fixture_sha256'] == pins['fixture_sha256']
                    and bericht['plan_sha256'] == pins['plan_sha256'] and bericht['trace_sha256'] == sha256(spur_roh)
                    and bericht['context_sha256'] == sha256(kontext_roh))
        pruefungen, funde, ungemessen = bericht['checks'], bericht['findings'], bericht['unknown']
        form = type(pruefungen) is int and isinstance(funde, list) and isinstance(ungemessen, list)
        erwartet = 'FINDING' if funde else 'UNMEASURED' if ungemessen or not pruefungen else 'PASS'
        return gebunden and form and bericht['status'] in BERICHT_STATUS and bericht['status'] == erwartet
    except (KeyError, TypeError):
        return False


def plan_aus_wahl(wahl: dict, fixture_sha: str) -> bytes:
    """Der Plan nach dem Vertrag, nur aus der Wahl der App vor dem Anwenden, nie aus einem Ergebnis."""
    plan = {'schema': 'a148-lifecycle-plan/1', 'data_class': 'synthetic', 'app_commit': wahl['app_commit'],
            'fixture_sha256': fixture_sha, 'asset_ids': wahl['asset_ids'], 'actions': wahl['actions']}
    return kanonisch(plan) + b'\n'


def ausgefuehrt(plan: dict) -> bool:
    """Ein Plan der App lief ganz: abgeschlossen, festgeschrieben, kein Schritt fehlgeschlagen oder offen."""
    z = plan['states']
    return plan['status'] == 'completed' and plan['finalized'] and z['failed'] == 0 and z['unfinished'] == 0


def inventar_vollstaendig(vorher: dict, fixture: dict) -> bool:
    """Die erste Beobachtung enthält genau die Alben und Ordner der Eingabe (Kennung, Name, Fotos), nichts fehlt."""
    alben = {(a['id'], a['title'], tuple(a['members'])) for a in fixture['albums']}
    gesehen = {(a['id'], a['title'], tuple(a['members'])) for a in vorher['albums']}
    return alben == gesehen and all(a['folder'] == [] for a in vorher['albums']) and vorher['folders'] == []


def ungestoert(beleg: dict) -> bool:
    """Nichts außer den beiden Plänen hat etwas geändert: keine Vorgabe des Nutzers, kein Fund der Albenprüfung, genau
    Anwenden und sein Rückgängig in der Geschichte, kein unterbrochener Plan, kein Foto angelegt oder entfernt."""
    stufen = beleg['stages']
    if set(stufen) != set(STUFEN) or any(s['overrides'] or s['album_check_found_changes'] for s in stufen.values()):
        return False
    anwenden, zurueck = beleg['apply'], beleg['undo']
    ids = sorted(p['id'] for p in beleg['history'])
    return (ids == sorted([anwenden['id'], zurueck['id']]) and anwenden['reverts'] is None and zurueck['reverts'] == anwenden['id']
            and ausgefuehrt(zurueck) and not beleg['interrupted_plan_open'] and beleg['photos_unchanged'])


def flaggen(app: dict, swift_gut: bool, pins: dict, plan: dict, fixture: dict, spur: dict, beleg: dict, unveraendert: bool) -> dict:
    """Nur was der Harness selbst belegt; was er nicht belegen kann, ist falsch. `swift_gut` aus `swift_ok`."""
    s = spur['snapshots']
    gemessen = all(s.get(k) is not None for k in STUFEN)
    gebunden = unveraendert and spur['fixture_sha256'] == pins['fixture_sha256'] and spur['plan_sha256'] == pins['plan_sha256']
    return {
        'build_verified': swift_gut and app['sauber'] and app['kopf'] == plan['app_commit'] == spur['app_commit'] == beleg['app_commit'],
        'synthetic_input_replayed': gebunden,
        'action_plan_executed': gebunden and ausgefuehrt(beleg['apply']),
        'inventory_complete': gemessen and inventar_vollstaendig(s['before'], fixture),
        'ring_complete': gemessen and all(s[k]['ring'] is not None and s[k]['ring']['fully_ids'] is not None for k in STUFEN),
        'quiescent': beleg['analyses_complete'] == [True, True, True],
        'history_controlled': ungestoert(beleg),
        'all_safe_selected': gemessen and sorted(a['proposal_id'] for a in plan['actions']) == sorted(s['before']['pending_safe_ids']),
    }


def kontext(pins: dict, plan: dict, spur_roh: bytes, flags: dict) -> dict:
    return {'schema': 'a148-lifecycle-context/1', 'data_class': 'synthetic', 'app_commit': plan['app_commit'],
            'fixture_sha256': pins['fixture_sha256'], 'plan_sha256': pins['plan_sha256'], 'trace_sha256': sha256(spur_roh),
            'evidence_kind': 'native_reported', 'flags': flags}


def swift(app: Path, logs: Path, name: str, befehl: list, umgebung: dict) -> dict:
    start = time.monotonic()
    with (logs / (name + '.log')).open('wb') as log:
        rc = subprocess.run(befehl, cwd=app, env=umgebung, stdout=log, stderr=subprocess.STDOUT, timeout=7200).returncode
    return {'rc': rc, 'sekunden': round(time.monotonic() - start, 1)}


def pinnen(export: Path, seeds: list) -> dict:
    """Je Seed: Wahl lesen; ohne Grund dagegen Eingabe hashen, Plan schreiben, beide Pins ablegen (vor dem Anwenden)."""
    ergebnis = {}
    for ordner in ('plan', 'pins'):
        (export / ordner).mkdir(parents=True)
    for seed in seeds:
        datei = export / 'picks' / ('%d.json' % seed)
        if not datei.is_file():
            ergebnis[seed] = {'status': 'FEHLER', 'grund': ['keine Wahl geschrieben']}
            continue
        wahl = json.loads(datei.read_bytes())
        aktionen = {'create': 0, 'extend': 0}
        for a in wahl['actions']:
            aktionen[a['op']] = aktionen.get(a['op'], 0) + 1
        eintrag = {'aktionen': aktionen, 'safe_open': wahl['safe_open'], 'ueber_startpaket': wahl['safe_open'] > wahl['starter_limit'],
                   'mediathek': wahl['library']}
        if wahl['unsupported']:
            eintrag.update(status='NICHT_IM_VERTRAG', grund=wahl['unsupported'])
        else:
            fixture_sha = sha256((export / 'fixture' / ('%d.json' % seed)).read_bytes())
            plan = plan_aus_wahl(wahl, fixture_sha)
            (export / 'plan' / ('%d.json' % seed)).write_bytes(plan)
            pins = {'fixture_sha256': fixture_sha, 'plan_sha256': sha256(plan)}
            (export / 'pins' / ('%d.json' % seed)).write_bytes(kanonisch(pins) + b'\n')
            eintrag.update(status='GEPINNT', pins=pins)
        ergebnis[seed] = eintrag
    return ergebnis


def vergleichen(export: Path, seed: int, eintrag: dict, app: dict, swift_gut: bool, vergleich: Path, commit: str) -> dict:
    """Pins erneut prüfen, Kontext belegen, ChatGPTs Vergleich laufen lassen, seinen Bericht gegen die Pins prüfen."""
    name = '%d.json' % seed
    pins = eintrag['pins']
    spur_datei, beleg_datei = export / 'trace' / name, export / 'evidence' / name
    if not spur_datei.is_file() or not beleg_datei.is_file():
        return dict(eintrag, status='FEHLER', grund=['keine Spur geschrieben (Swift-Log export-run.log)'])
    fixture_roh, plan_roh = (export / 'fixture' / name).read_bytes(), (export / 'plan' / name).read_bytes()
    unveraendert = sha256(fixture_roh) == pins['fixture_sha256'] and sha256(plan_roh) == pins['plan_sha256']
    spur_roh = spur_datei.read_bytes()
    spur, beleg, plan = json.loads(spur_roh), json.loads(beleg_datei.read_bytes()), json.loads(plan_roh)
    flags = flaggen(app, swift_gut, pins, plan, json.loads(fixture_roh), spur, beleg, unveraendert)
    for ordner in ('context', 'report'):
        (export / ordner).mkdir(exist_ok=True)
    kontext_roh = kanonisch(kontext(pins, plan, spur_roh, flags)) + b'\n'
    (export / 'context' / name).write_bytes(kontext_roh)
    lauf = subprocess.run(
        [sys.executable, str(vergleich / 'lifecycle_compare.py'), str(export / 'plan' / name), str(spur_datei),
         str(export / 'context' / name), str(export / 'report' / name), '--plan-sha256', pins['plan_sha256'],
         '--comparison-commit', commit], cwd=vergleich, capture_output=True, text=True, timeout=600)
    if lauf.returncode != 0:
        return dict(eintrag, status='FEHLER', flags=flags, grund=[lauf.stderr.strip()[-600:]])
    bericht = json.loads((export / 'report' / name).read_bytes())
    if not bericht_vollstaendig(bericht, pins, plan, spur_roh, kontext_roh, commit):
        return dict(eintrag, status='FEHLER', flags=flags, grund=['Bericht unvollständig oder nicht an Pins, Spur und Kontext gebunden'])
    return dict(eintrag, status=bericht['status'], flags=flags, pruefungen=bericht['checks'], funde=bericht['findings'],
                ungemessen=bericht['unknown'])


def bestanden(gut: bool, zaehlung: dict) -> bool:
    """Ein Lauf besteht nur, wenn er etwas gemessen hat: Passt keine Mediathek in den Vertrag, ist das kein Bestehen."""
    return gut and bool(zaehlung.get('PASS')) and set(zaehlung) <= {'PASS', 'NICHT_IM_VERTRAG'}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--app-commit', required=True, help='40 Zeichen; der Kopf muss genau dieser Stand sein')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seeds', required=True, help='z. B. 1-40,230')
    p.add_argument('--vergleich', type=Path, required=True, help='kampagnen/referenz-v2 mit lifecycle_compare.py (Blob gepinnt)')
    p.add_argument('--comparison-commit', required=True)
    a = p.parse_args(argv)
    a.app, a.out, a.vergleich = a.app.resolve(), a.out.resolve(), a.vergleich.resolve()
    seeds = sorted({s for teil in a.seeds.split(',') for s in (range(int(teil.split('-')[0]), int(teil.split('-')[-1]) + 1))})
    if not SHA_RE.match(a.comparison_commit):
        raise Abbruch('VERGLEICH_COMMIT_FORM')
    if not SHA_RE.match(a.app_commit):
        raise Abbruch('APP_COMMIT_FORM')
    blob = git(a.vergleich, 'hash-object', 'lifecycle_compare.py')
    if blob != VERGLEICH_BLOB:
        raise Abbruch('VERGLEICH_BLOB:%s' % blob)
    app = app_pruefen(a.app)
    vorpruefen(app, a.app_commit)
    a.out.mkdir(parents=True)  # neu, nie überschreiben
    export, logs = a.out / 'export', a.out / 'logs'
    logs.mkdir()
    basis = dict(os.environ, ALBUMIST_LIFECYCLE_OUT=str(export), ALBUMIST_LIFECYCLE_SEEDS=','.join(map(str, seeds)),
                 ALBUMIST_LIFECYCLE_APP_COMMIT=a.app_commit)
    test = ['swift', 'test', '--skip-build', '--filter', 'LifecycleExportTests']
    laeufe = {'bau': swift(a.app, logs, 'bau', ['swift', 'build', '--build-tests'], basis)}
    seeds_ergebnis = {}
    if rc_null(laeufe['bau']):
        laeufe['plan'] = swift(a.app, logs, 'export-plan', test, dict(basis, ALBUMIST_LIFECYCLE_PHASE='plan'))
        seeds_ergebnis = pinnen(export, seeds)
        laeufe['run'] = swift(a.app, logs, 'export-run', test, dict(basis, ALBUMIST_LIFECYCLE_PHASE='run'))
    app_nachher = app_pruefen(a.app)
    gut = swift_ok(laeufe, app, app_nachher)
    for seed, eintrag in seeds_ergebnis.items():
        if eintrag['status'] == 'GEPINNT':
            seeds_ergebnis[seed] = vergleichen(export, seed, eintrag, app, gut, a.vergleich, a.comparison_commit)
    zaehlung = {}
    for eintrag in seeds_ergebnis.values():
        zaehlung[eintrag['status']] = zaehlung.get(eintrag['status'], 0) + 1
    lauf = {'schema': 'a148-lebenszyklus-lauf/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app_pin': a.app_commit,
            'app': app, 'app_nachher': app_nachher, 'swift_ok': gut, 'swift': laeufe,
            'comparison_commit': a.comparison_commit, 'vergleich_blob': blob, 'seeds': {str(k): v for k, v in seeds_ergebnis.items()},
            'zaehlung': zaehlung}
    (a.out / 'lauf.json').write_bytes(kanonisch(lauf) + b'\n')
    print(json.dumps({'zaehlung': zaehlung, 'swift': laeufe}, ensure_ascii=False))
    return 0 if bestanden(gut, zaehlung) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Abbruch as fehler:
        print('A148-Lebenszyklus: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

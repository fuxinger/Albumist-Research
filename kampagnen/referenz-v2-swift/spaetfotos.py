"""A148 F11: späte Fotos zu einer Reise, deren Album schon angelegt ist, in Zufalls-Mediatheken der App, verglichen mit
ChatGPTs `late_photos_compare.py` (Vertrag `kampagnen/referenz-v2/OUTCOME-COMPARE.md`, Abschnitt F11).

Unabhängiger Harness zu `LatePhotosExportTests` im App-Repo. Swift schreibt je Seed die Fotos (`fixture/`) und
`picks/`: die Reisen des Generators, die gewählte saubere Reise und das Album, das „Übernehmen“ für sie angelegt hat.
Der Harness prüft die Wahl mit derselben Regel selbst nach, plant drei neue Fotos (vor dem ersten, zwischen erstem und
letztem, nach dem letzten Foto der Reise, am Ort ihres ersten Fotos), schreibt die Fotos danach (`after/`) und den
Plan (`a148-late-photo-plan/1`) und pinnt alle drei, bevor ein Foto ankommt. Dann legt Swift das Album erneut an,
lässt genau diese Fotos ankommen, analysiert neu und führt die Entscheidung aus, die „Übernehmen“ gibt. Der Harness
prüft die Pins erneut, belegt den Kontext aus `evidence/` und lässt ChatGPTs Vergleich laufen. Kein Tor, keine Kosten,
nur synthetische Daten. Aufruf und Flag-Regeln: README.md, Teil 8.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import lebenszyklus as lz

EXPORT_TEST = 'Tests/AlbumistEngineTests/LatePhotosExportTests.swift'
EINSTELLUNGEN = 'Sources/AlbumistCore/Proposals/OrganizationSettings.swift'
# late_photos_compare.py @0b3a544 und der gemeinsame lifecycle_compare.py, den er lädt (OUTCOME-COMPARE.md).
VERGLEICH_BLOBS = {'late_photos_compare.py': '80e1ba0ac819f301f3e7746bd22613fe11bbcac0',
                   'lifecycle_compare.py': '79c1bcf8a076a75fb7a93bfa945fe54686fc025b'}
FENSTER = 43_200          # kein anderes Foto 12 Stunden vor dem ersten bis 12 Stunden nach dem letzten Foto
REISE_ABSTAND = 604_800   # kein Foto einer anderen Reise des Generators innerhalb von 7 Tagen
MONATSRAND = 54_000       # erstes und letztes Foto mindestens 15 Stunden von jedem Monatsanfang (UTC) entfernt
STUNDE = 3_600
SPAET = ('late-1', 'late-2', 'late-3')
FLAGS = ('build_verified', 'clean_independent_trip', 'only_planned_import', 'complete_proposals', 'inventory_complete',
         'quiescent', 'extend_applied')


def app_pruefen(app: Path) -> dict:
    return {'kopf': lz.git(app, 'rev-parse', 'HEAD'), 'sauber': lz.git(app, 'status', '--porcelain') == '',
            'export_test': (app / EXPORT_TEST).is_file()}


def mindestfotos(app: Path) -> int:
    """Die Schwelle für Reisevorschläge am Pin, aus dem Quelltext (`TripSettings.minPhotos`)."""
    text = (app / EINSTELLUNGEN).read_text(encoding='utf-8')
    treffer = re.search(r'public struct TripSettings\b[^}]*?public var minPhotos = (\d+)', text, re.S)
    if not treffer:
        raise lz.Abbruch('TRIP_SCHWELLE_NICHT_GEFUNDEN')
    return int(treffer.group(1))


def mikro(sekunden) -> int:
    return int(round(sekunden * 1_000_000))


def saubere_reise(fixture: dict, reisen: list, mindest: int):
    """Die Regel des Exports, unabhängig nachgerechnet: die erste Reise des Generators (nach ihrem ersten Foto), mit
    mindestens `mindest` Fotos, alle mit Zeit und Ort, in keinem Album des Nutzers, ohne anderes Foto 12 Stunden davor
    und danach, ohne Foto einer anderen Reise 7 Tage davor und danach, erstes und letztes Foto mindestens 15 Stunden von
    jedem Monatsanfang (UTC). Index oder None."""
    fotos = {a['id']: a for a in fixture['assets']}

    def beginn(i):
        zeiten = [fotos[x]['creation_date'] for x in reisen[i] if x in fotos and 'creation_date' in fotos[x]]
        return min(zeiten) if zeiten else float('inf')

    for i in sorted(range(len(reisen)), key=lambda i: (beginn(i), i)):
        if sauber(fotos, fixture['albums'], reisen, i, mindest):
            return i
    return None


def sauber(fotos: dict, alben: list, reisen: list, i: int, mindest: int) -> bool:
    mitglieder = set(reisen[i])
    eigene = [fotos.get(x) for x in reisen[i]]
    if len(mitglieder) < mindest or any(a is None or 'creation_date' not in a or not a.get('location') for a in eigene):
        return False
    zeiten = [a['creation_date'] for a in eigene]
    erstes, letztes = min(zeiten), max(zeiten)
    if not (fern_vom_monatsanfang(erstes) and fern_vom_monatsanfang(letztes)):
        return False
    andere_reisen = {x for j, r in enumerate(reisen) if j != i for x in r}
    for a in fotos.values():
        if a['id'] in mitglieder or 'creation_date' not in a:
            continue
        abstand = REISE_ABSTAND if a['id'] in andere_reisen else FENSTER
        if erstes - abstand <= a['creation_date'] <= letztes + abstand:
            return False
    return all(mitglieder.isdisjoint(album['members']) for album in alben)


def fern_vom_monatsanfang(sekunden) -> bool:
    """Mindestens MONATSRAND vom Anfang des eigenen und des nächsten Monats (UTC). Die neuen Fotos eine Stunde vor dem
    ersten und nach dem letzten Foto liegen dann in jeder Zeitzone (UTC−12 bis UTC+14) in den Monaten der Reise, ihr
    Titel hat also keinen Grund, sich zu ändern (Seed 136: ein Foto um 00:20 in Prag machte aus „März 2025“
    „März–April 2025“, richtig für die App, aber außerhalb der Annahme „gleicher Titel“)."""
    t = datetime.fromtimestamp(sekunden, timezone.utc)
    anfang = datetime(t.year, t.month, 1, tzinfo=timezone.utc)
    naechster = datetime(t.year + t.month // 12, t.month % 12 + 1, 1, tzinfo=timezone.utc)
    return (t - anfang).total_seconds() >= MONATSRAND and (naechster - t).total_seconds() >= MONATSRAND


def spaete_fotos(fixture: dict, reise: list) -> list:
    """Drei neue Fotos am Ort des ersten Fotos der Reise: eine Stunde vor dem ersten, genau zwischen erstem und letztem,
    eine Stunde nach dem letzten. Gleiche Form wie die Fotos der Eingabe."""
    fotos = {a['id']: a for a in fixture['assets']}
    eigene = sorted((fotos[x] for x in reise), key=lambda a: (a['creation_date'], a['id']))
    erstes, letztes = eigene[0]['creation_date'], eigene[-1]['creation_date']
    zeiten = (erstes - STUNDE, erstes + (letztes - erstes) // 2, letztes + STUNDE)
    if not erstes < zeiten[1] < letztes or set(SPAET) & set(fotos):
        raise ValueError('keine drei getrennten neuen Fotos möglich')
    vorlage = {k: v for k, v in eigene[0].items() if k not in ('id', 'creation_date', 'modification_date')}
    return [dict(vorlage, id=kennung, creation_date=zeit) for kennung, zeit in zip(SPAET, zeiten)]


def danach(fixture: dict, neu: list) -> bytes:
    """Die Fotos danach: alle Fotos vorher unverändert und genau die neuen, nach Kennung sortiert."""
    nachher = dict(fixture, assets=sorted(fixture['assets'] + neu, key=lambda a: a['id']),
                   arrived=sorted(a['id'] for a in neu))
    return lz.kanonisch(nachher) + b'\n'


def plan_schreiben(wahl: dict, fixture: dict, vorher_sha: str, nachher_sha: str, neu: list) -> bytes:
    """Der Plan nach dem Vertrag, nur aus Eingabe, Generator-Reise, dem angelegten Album und den geplanten Fotos."""
    fotos = {a['id']: a for a in fixture['assets']}
    reise = wahl['trips'][wahl['chosen']]
    plan = {'schema': 'a148-late-photo-plan/1', 'data_class': 'synthetic', 'app_commit': wahl['app_commit'],
            'before_fixture_sha256': vorher_sha, 'after_fixture_sha256': nachher_sha,
            'baseline_asset_ids': sorted(fotos), 'original_times': {x: mikro(fotos[x]['creation_date']) for x in reise},
            'late_times': {a['id']: mikro(a['creation_date']) for a in neu}, 'album_id': wahl['made']['album_id']}
    return lz.kanonisch(plan) + b'\n'


def pinnen(export: Path, seeds: list, mindest: int) -> dict:
    """Je Seed: Wahl nachrechnen; ist sie gut und ein Album angelegt, die Fotos danach und den Plan schreiben und alle
    drei Hashes ablegen, bevor ein Foto ankommt."""
    for ordner in ('after', 'plan', 'pins'):
        (export / ordner).mkdir(parents=True)
    return {seed: pinne_seed(export, seed, mindest) for seed in seeds}


def pinne_seed(export: Path, seed: int, mindest: int) -> dict:
    name = '%d.json' % seed
    if not (export / 'picks' / name).is_file() or not (export / 'fixture' / name).is_file():
        return {'status': 'FEHLER', 'grund': ['keine Wahl oder keine Eingabe geschrieben']}
    wahl, roh = json.loads((export / 'picks' / name).read_bytes()), (export / 'fixture' / name).read_bytes()
    fixture = json.loads(roh)
    unabhaengig = saubere_reise(fixture, wahl['trips'], mindest)
    eintrag = {'mediathek': wahl['library'], 'gewaehlt': wahl['chosen'], 'unabhaengig': unabhaengig}
    regel = {'window_seconds': FENSTER, 'trip_gap_seconds': REISE_ABSTAND, 'month_margin_seconds': MONATSRAND,
             'min_photos': mindest}
    if wahl['rule'] != regel or unabhaengig != wahl['chosen']:
        return dict(eintrag, status='FEHLER', grund=['Wahl oder Regel weicht von der unabhängigen Rechnung ab'])
    if wahl['unsupported']:
        return dict(eintrag, status='NICHT_IM_VERTRAG', grund=wahl['unsupported'])
    if wahl['made']['album_id'] is None:
        return dict(eintrag, status='OHNE_ANLAGE', grund=wahl['made']['why'], entscheidung=wahl['made']['decision'])
    neu = spaete_fotos(fixture, wahl['trips'][wahl['chosen']])
    nachher = danach(fixture, neu)
    plan = plan_schreiben(wahl, fixture, lz.sha256(roh), lz.sha256(nachher), neu)
    (export / 'after' / name).write_bytes(nachher)
    (export / 'plan' / name).write_bytes(plan)
    pins = {'before_fixture_sha256': lz.sha256(roh), 'after_fixture_sha256': lz.sha256(nachher), 'plan_sha256': lz.sha256(plan)}
    (export / 'pins' / name).write_bytes(lz.kanonisch(pins) + b'\n')
    return dict(eintrag, status='GEPINNT', pins=pins, reisefotos=len(wahl['trips'][wahl['chosen']]))


def nur_geplant(fixture: dict, nachher: dict, plan: dict) -> bool:
    """Die Fotos danach sind die Fotos vorher und genau die drei geplanten zu ihren Zeiten."""
    vorher = {a['id']: a for a in fixture['assets']}
    alle = {a['id']: a for a in nachher['assets']}
    neu = set(alle) - set(vorher)
    return (all(alle.get(k) == v for k, v in vorher.items()) and neu == set(plan['late_times'])
            and all(mikro(alle[k]['creation_date']) == t for k, t in plan['late_times'].items()))


def ausgefuehrt(schritt: dict) -> bool:
    return isinstance(schritt.get('plan'), dict) and lz.ausgefuehrt(schritt['plan'])


def flaggen(app: dict, gut: bool, mindest: int, fixture: dict, nachher: dict, wahl: dict, plan: dict, spur: dict,
            beleg: dict, unveraendert: bool) -> dict:
    """Nur was der Harness selbst belegt; was er nicht belegen kann, ist falsch."""
    reise = wahl['trips'][wahl['chosen']]
    fotos = {a['id']: a for a in fixture['assets']}
    gemacht, genommen = beleg['made'], beleg['taken']
    plaene = [gemacht['plan']['id']] + ([genommen['plan']['id']] if isinstance(genommen.get('plan'), dict) else [])
    geschichte = sorted(p['id'] for p in beleg['history']) == sorted(plaene) and all(p['reverts'] is None for p in beleg['history'])
    nutzer = {a['id']: (a['title'], a['members']) for a in fixture['albums']}
    vorher_alben = {a['id']: (a['title'], a['members'], a['folder']) for a in spur['before_inventory']['albums']}
    vorschlaege = beleg['trip_suggestions']
    einstellungen = beleg['settings'] == {'title_language': 'german', 'root_folder_title': fixture['settings']['root_folder_title'],
                                          'trip_min_photos': mindest}
    return {
        'build_verified': gut and app['sauber'] and app['kopf'] == plan['app_commit'] == spur['app_commit'] == beleg['app_commit'],
        'clean_independent_trip': (saubere_reise(fixture, wahl['trips'], mindest) == wahl['chosen']
                                   and plan['original_times'] == {x: mikro(fotos[x]['creation_date']) for x in reise}),
        'only_planned_import': (unveraendert and nur_geplant(fixture, nachher, plan) and beleg['arrived'] == sorted(plan['late_times'])
                                and beleg['photos_known'] == len(fixture['assets']) + len(plan['late_times']) and einstellungen
                                and beleg['overrides'] == 0 and not gemacht['album_check_found_changes']
                                and not genommen['album_check_found_changes'] and geschichte and not beleg['interrupted_plan_open']
                                and ausgefuehrt(gemacht) and gemacht['proposal_id'] is not None),
        'complete_proposals': (spur['baseline_proposals'] is not None and spur['reanalyzed_proposals'] is not None
                               and vorschlaege['first'] == len(spur['baseline_proposals'])
                               and vorschlaege['second'] == len(spur['reanalyzed_proposals'])
                               and beleg['optional_in_trip'] == {'first': [], 'second': []}),
        'inventory_complete': all(vorher_alben.get(k) == (t, m, []) for k, (t, m) in nutzer.items()),
        'quiescent': beleg['analyses_complete'] == [True, True],
        'extend_applied': (ausgefuehrt(genommen) and genommen['decision'] == 'extendExisting'
                           and beleg['taken_sources'] == [genommen['proposal_id']]),
    }


def kontext(pins: dict, spur_roh: bytes, flags: dict) -> dict:
    return {'schema': 'a148-late-photo-context/1', 'data_class': 'synthetic', 'plan_sha256': pins['plan_sha256'],
            'trace_sha256': lz.sha256(spur_roh), 'evidence_kind': 'native_reported', 'flags': flags}


def bericht_vollstaendig(bericht: dict, pins: dict, plan: dict, spur_roh: bytes, kontext_roh: bytes, commit: str) -> bool:
    """Der Bericht gehört genau zu diesem Seed und sein Status folgt aus Prüfungen, Funden und Ungemessenen."""
    try:
        gebunden = (bericht['schema'] == 'a148-late-photo-report/1' and bericht['comparison_commit'] == commit
                    and bericht['app_commit'] == plan['app_commit'] and bericht['plan_sha256'] == pins['plan_sha256']
                    and bericht['trace_sha256'] == lz.sha256(spur_roh) and bericht['context_sha256'] == lz.sha256(kontext_roh))
        pruefungen, funde, ungemessen = bericht['checks'], bericht['findings'], bericht['unknown']
        form = type(pruefungen) is int and isinstance(funde, list) and isinstance(ungemessen, list)
        erwartet = 'FINDING' if funde else 'UNMEASURED' if ungemessen or not pruefungen else 'PASS'
        return gebunden and form and bericht['status'] in lz.BERICHT_STATUS and bericht['status'] == erwartet
    except (KeyError, TypeError):
        return False


def vergleichen(export: Path, seed: int, eintrag: dict, app: dict, gut: bool, mindest: int, vergleich: Path, commit: str) -> dict:
    """Pins erneut prüfen, Kontext belegen, ChatGPTs Vergleich laufen lassen, seinen Bericht gegen die Pins prüfen."""
    name, pins = '%d.json' % seed, eintrag['pins']
    if not (export / 'trace' / name).is_file() or not (export / 'evidence' / name).is_file():
        return dict(eintrag, status='FEHLER', grund=['keine Spur geschrieben (Swift-Log export-run.log)'])
    roh = {k: (export / k / name).read_bytes() for k in ('fixture', 'after', 'plan', 'picks', 'trace', 'evidence')}
    unveraendert = (lz.sha256(roh['fixture']) == pins['before_fixture_sha256'] and lz.sha256(roh['after']) == pins['after_fixture_sha256']
                    and lz.sha256(roh['plan']) == pins['plan_sha256'])
    d = {k: json.loads(v) for k, v in roh.items()}
    flags = flaggen(app, gut, mindest, d['fixture'], d['after'], d['picks'], d['plan'], d['trace'], d['evidence'], unveraendert)
    for ordner in ('context', 'report'):
        (export / ordner).mkdir(exist_ok=True)
    kontext_roh = lz.kanonisch(kontext(pins, roh['trace'], flags)) + b'\n'
    (export / 'context' / name).write_bytes(kontext_roh)
    lauf = subprocess.run(
        [sys.executable, str(vergleich / 'late_photos_compare.py'), str(export / 'plan' / name), str(export / 'trace' / name),
         str(export / 'context' / name), str(export / 'report' / name), '--plan-sha256', pins['plan_sha256'],
         '--comparison-commit', commit], cwd=vergleich, capture_output=True, text=True, timeout=600)
    if lauf.returncode != 0:
        return dict(eintrag, status='FEHLER', flags=flags, grund=[lauf.stderr.strip()[-600:]])
    bericht = json.loads((export / 'report' / name).read_bytes())
    if not bericht_vollstaendig(bericht, pins, d['plan'], roh['trace'], kontext_roh, commit):
        return dict(eintrag, status='FEHLER', flags=flags, grund=['Bericht unvollständig oder nicht an Pins, Spur und Kontext gebunden'])
    return dict(eintrag, status=bericht['status'], flags=flags, pruefungen=bericht['checks'], funde=bericht['findings'],
                ungemessen=bericht['unknown'], empfehlung=d['trace']['recommendation'])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--app-commit', required=True, help='40 Zeichen; der Kopf muss genau dieser Stand sein')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seeds', required=True, help='z. B. 1-400')
    p.add_argument('--vergleich', type=Path, required=True, help='kampagnen/referenz-v2 mit late_photos_compare.py (Blob gepinnt)')
    p.add_argument('--comparison-commit', required=True)
    a = p.parse_args(argv)
    a.app, a.out, a.vergleich = a.app.resolve(), a.out.resolve(), a.vergleich.resolve()
    seeds = sorted({s for teil in a.seeds.split(',') for s in range(int(teil.split('-')[0]), int(teil.split('-')[-1]) + 1)})
    if not lz.SHA_RE.match(a.comparison_commit) or not lz.SHA_RE.match(a.app_commit):
        raise lz.Abbruch('COMMIT_FORM')
    for datei, blob in VERGLEICH_BLOBS.items():
        if lz.git(a.vergleich, 'hash-object', datei) != blob:
            raise lz.Abbruch('VERGLEICH_BLOB:%s' % datei)
    app = app_pruefen(a.app)
    lz.vorpruefen(app, a.app_commit)
    mindest = mindestfotos(a.app)
    a.out.mkdir(parents=True)  # neu, nie überschreiben
    export, logs = a.out / 'export', a.out / 'logs'
    logs.mkdir()
    basis = dict(os.environ, ALBUMIST_LATE_OUT=str(export), ALBUMIST_LATE_SEEDS=','.join(map(str, seeds)),
                 ALBUMIST_LATE_APP_COMMIT=a.app_commit)
    test = ['swift', 'test', '--skip-build', '--filter', 'LatePhotosExportTests']
    laeufe = {'bau': lz.swift(a.app, logs, 'bau', ['swift', 'build', '--build-tests'], basis)}
    ergebnis = {}
    if lz.rc_null(laeufe['bau']):
        laeufe['plan'] = lz.swift(a.app, logs, 'export-plan', test, dict(basis, ALBUMIST_LATE_PHASE='plan'))
        ergebnis = pinnen(export, seeds, mindest)
        laeufe['run'] = lz.swift(a.app, logs, 'export-run', test, dict(basis, ALBUMIST_LATE_PHASE='run'))
    app_nachher = app_pruefen(a.app)
    gut = lz.swift_ok(laeufe, app, app_nachher)
    for seed, eintrag in ergebnis.items():
        if eintrag['status'] == 'GEPINNT':
            ergebnis[seed] = vergleichen(export, seed, eintrag, app, gut, mindest, a.vergleich, a.comparison_commit)
    zaehlung = {}
    for eintrag in ergebnis.values():
        zaehlung[eintrag['status']] = zaehlung.get(eintrag['status'], 0) + 1
    lauf = {'schema': 'a148-spaetfotos-lauf/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app_pin': a.app_commit,
            'app': app, 'app_nachher': app_nachher, 'swift_ok': gut, 'swift': laeufe, 'mindestfotos': mindest,
            'regel': {'fenster_sekunden': FENSTER, 'reise_abstand_sekunden': REISE_ABSTAND,
                      'monatsrand_sekunden': MONATSRAND}, 'comparison_commit': a.comparison_commit,
            'vergleich_blobs': VERGLEICH_BLOBS, 'seeds': {str(k): v for k, v in ergebnis.items()}, 'zaehlung': zaehlung}
    (a.out / 'lauf.json').write_bytes(lz.kanonisch(lauf) + b'\n')
    print(json.dumps({'zaehlung': zaehlung, 'swift': laeufe}, ensure_ascii=False))
    return 0 if gut and zaehlung and set(zaehlung) <= {'PASS', 'NICHT_IM_VERTRAG'} else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except lz.Abbruch as fehler:
        print('A148-Spätfotos: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

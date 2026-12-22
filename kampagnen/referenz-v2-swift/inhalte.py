"""A148 F5/F7/F9/F10: was die App nach zwei Wegen zur selben Mediathek vorschlägt, verglichen mit ChatGPTs
`outcome_compare.py` (Vertrag `kampagnen/referenz-v2/OUTCOME-COMPARE.md`, Abschnitt F5/F7/F9/F10).

Unabhängiger Harness zu `OutcomeExportTests` im App-Repo. Swift schreibt je Seed die Mediathek (`fixture/`) und je Modus
den konkreten Weg (`ways/`: Reihenfolge, Zeitzone, Tag, Kopien, Pausen). Der Harness prüft jeden Weg selbst gegen die
Mediathek, schreibt den Plan (`a148-outcome-plan/1`, Endhash aus den Bytes der Mediathek) und pinnt Mediathek, Weg und
Plan, bevor Swift einen Weg geht. Swift geht nur gepinnte Wege und schreibt beide Seiten ganz (`left/`, `right/`) und
was es sah (`evidence/`). Der Harness prüft die Pins erneut, belegt den Kontext und lässt ChatGPTs Vergleich laufen.
Kein Tor, keine Kosten, nur synthetische Daten. Aufruf und Flag-Regeln: README.md, Teil 9.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import lebenszyklus as lz

EXPORT_TEST = 'Tests/AlbumistEngineTests/OutcomeExportTests.swift'
ANALYSE = 'Tests/AlbumistEngineTests/LibraryPropertyTests.swift'
PIPELINE = 'Sources/AlbumistEngine/AnalysisPipeline.swift'
# outcome_compare.py @7938096 und der gemeinsame lifecycle_compare.py, den er lädt (OUTCOME-COMPARE.md).
VERGLEICH_BLOBS = {'outcome_compare.py': '22ccdbfdca1704f27f48ff3f9a5cbc991ba70bca',
                   'lifecycle_compare.py': '79c1bcf8a076a75fb7a93bfa945fe54686fc025b'}
MODI = ('repeat', 'permutation', 'timezone', 'append', 'delete', 'resume')
ZONEN = ('Asia/Tokyo', 'America/Los_Angeles', 'Pacific/Kiritimati', 'Pacific/Pago_Pago')
PAUSEN = 60  # LibraryPropertyTests.maximumRuns
FLAGS = ('build_verified', 'same_final_input', 'same_settings_and_decisions', 'complete_analysis', 'cooldown_complete',
         'same_controlled_geocoder')
WEG_FELDER = {'repeat': {'later_seconds'}, 'permutation': {'asset_order', 'album_order'}, 'timezone': {'zone'},
              'append': {'cut', 'early', 'later_seconds'}, 'delete': {'extra', 'later_seconds'},
              'resume': {'checks', 'pauses', 'later_seconds'}}
UHR_FELDER = ('clock_start', 'clock_end', 'time_start', 'time_end')
SPRACHE = {'german': 'de'}  # OrganizationSettings.TitleLanguage, wie die App sie speichert
GEOCODER = 'geocoder: FakeGeocoder()'
GEOCODER_VORGABE = 'geocoder: any ReverseGeocoding = FakeGeocoder()'
WELT = 'typealias Analysis = LibraryPropertyTests.Analysis'


def mikro(sekunden) -> int:
    return int(round(sekunden * 1_000_000))


def app_pruefen(app: Path) -> dict:
    return {'kopf': lz.git(app, 'rev-parse', 'HEAD'), 'sauber': lz.git(app, 'status', '--porcelain') == '',
            'export_test': (app / EXPORT_TEST).is_file()}


def pause_stunde(app: Path) -> int:
    """`AnalysisPipeline.foregroundOnlineCooldown` am Pin, aus dem Quelltext gelesen."""
    treffer = re.findall(r'static let foregroundOnlineCooldown: TimeInterval = (\d+) \* (\d+)', (app / PIPELINE).read_text())
    if len(treffer) != 1:
        raise lz.Abbruch('PAUSE_STUNDE')
    return int(treffer[0][0]) * int(treffer[0][1])


def welt_belegt(app: Path) -> bool:
    """Beide Seiten laufen in der Welt der Eigenschaftstests, und die fragt nur den Test-Geocoder: fest eingetragen wie
    bis 17.12.2026 oder seither als Vorgabe, die kein Teil dieses Exports überschreibt."""
    quelle, export = (app / ANALYSE).read_text(), app / EXPORT_TEST
    teile = [d.read_text() for d in sorted(export.parent.glob(export.stem + '*.swift'))]
    vorgabe = (quelle.count(GEOCODER_VORGABE) == 1 and quelle.count('geocoder: geocoder,') == 1
               and not any('geocoder:' in t for t in teile))
    return (quelle.count(GEOCODER) == 1 or vorgabe) and WELT in export.read_text()


def weg_pruefen(fixture: dict, weg: dict, modus: str, commit: str, stunde: int):
    """Den Weg selbst gegen die Mediathek prüfen. Gibt (Status, Gründe): GEPRUEFT, NICHT_IM_VERTRAG oder FEHLER."""
    kopf = {'schema': 'a148-outcome-way/1', 'data_class': 'synthetic', 'app_commit': commit, 'seed': fixture['seed'], 'mode': modus}
    if any(weg.get(k) != v for k, v in kopf.items()):
        return 'FEHLER', ['Kopf des Wegs passt nicht']
    if 'unsupported' in weg:
        return ('NICHT_IM_VERTRAG', [weg['unsupported']]) if set(weg) == set(kopf) | {'unsupported'} else ('FEHLER', ['Weg mit Grund und Daten'])
    if set(weg) != set(kopf) | WEG_FELDER[modus]:
        return 'FEHLER', ['Felder des Wegs passen nicht zum Modus']
    if 'later_seconds' in weg and (type(weg['later_seconds']) is not int or weg['later_seconds'] != stunde + 60):
        return 'FEHLER', ['Zeit vor dem letzten Lauf ist nicht die Stunde plus eine Minute']
    fotos = {a['id']: a for a in fixture['assets']}
    gruende = {'permutation': permutation_pruefen, 'timezone': zone_pruefen, 'append': etappen_pruefen,
               'delete': kopien_pruefen, 'resume': pausen_pruefen}.get(modus, lambda *_: [])(fixture, fotos, weg, stunde)
    return ('FEHLER', gruende) if gruende else ('GEPRUEFT', [])


def permutation_pruefen(fixture, fotos, weg, _):
    alben = [a['id'] for a in fixture['albums']]
    gruende = []
    if sorted(weg['asset_order']) != sorted(fotos) or len(set(weg['asset_order'])) != len(fotos) or weg['asset_order'] == sorted(fotos):
        gruende.append('Reihenfolge der Fotos ist keine echte Umstellung')
    if sorted(weg['album_order']) != sorted(alben) or len(set(weg['album_order'])) != len(alben):
        gruende.append('Reihenfolge der Alben ist keine Umstellung')
    return gruende


def zone_pruefen(_, __, weg, ___):
    return [] if weg['zone'] in ZONEN else ['Zeitzone nicht in der Liste']


def etappen_pruefen(_, fotos, weg, __):
    frueh = sorted(k for k, a in fotos.items() if 'creation_date' not in a or mikro(a['creation_date']) < weg['cut'])
    if type(weg['cut']) is not int or weg['early'] != frueh:
        return ['erste Etappe sind nicht genau die Fotos vor dem Tag']
    return [] if 0 < len(frueh) < len(fotos) else ['eine Etappe ist leer']


def kopien_pruefen(_, fotos, weg, __):
    kopien = weg['extra']
    ids = [k['id'] for k in kopien]
    if not kopien or len(set(ids)) != len(ids) or set(ids) & set(fotos):
        return ['Kopien fehlen, doppelt oder schon in der Mediathek']
    for k in kopien:
        original = fotos.get(k['copy_of'])
        if set(k) != {'id', 'copy_of', 'creation_date'} or original is None or 'creation_date' not in original \
                or k['creation_date'] != mikro(original['creation_date']) + 1_000_000:
            return ['Kopie %s ist nicht ihr Original eine Sekunde später' % k['id']]
    return []


def pausen_pruefen(_, __, weg, ___):
    zahl, pausen = weg['checks'], weg['pauses']
    if type(zahl) is not int or zahl < 1 or not isinstance(pausen, list) or len(pausen) != PAUSEN \
            or any(type(p) is not int for p in pausen):
        return ['Pausen haben nicht die Form']
    unten, oben = max(1, zahl // 8), max(1, zahl // 2)
    if not 0 <= pausen[0] < zahl or any(not unten <= p <= oben for p in pausen[1:]):
        return ['Pausen außerhalb ihrer Spannen']
    return []


def plan_schreiben(fixture: dict, fixture_sha: str, modus: str, commit: str) -> bytes:
    plan = {'schema': 'a148-outcome-plan/1', 'data_class': 'synthetic', 'app_commit': commit, 'final_input_sha256': fixture_sha,
            'asset_ids': sorted(a['id'] for a in fixture['assets']), 'mode': modus}
    return lz.kanonisch(plan) + b'\n'


def pinnen(export: Path, seeds: list, commit: str, stunde: int, modi=MODI) -> dict:
    """Je Seed und Modus: Weg prüfen, Plan schreiben, Mediathek, Weg und Plan pinnen, bevor Swift einen Weg geht."""
    ergebnis = {}
    for ordner in ('plan', 'pins'):
        (export / ordner).mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        datei = export / 'fixture' / ('%d.json' % seed)
        roh = datei.read_bytes() if datei.is_file() else None
        fixture = json.loads(roh) if roh else None
        for modus in modi:
            name = '%d-%s' % (seed, modus)
            weg_datei = export / 'ways' / (name + '.json')
            if fixture is None or not weg_datei.is_file():
                ergebnis[name] = {'status': 'FEHLER', 'grund': ['Mediathek oder Weg fehlt (Swift-Log export-plan.log)']}
                continue
            weg_roh = weg_datei.read_bytes()
            status, gruende = weg_pruefen(fixture, json.loads(weg_roh), modus, commit, stunde)
            eintrag = {'mediathek': fixture['description'], 'status': status, 'grund': gruende}
            if status == 'GEPRUEFT':
                plan_roh = plan_schreiben(fixture, lz.sha256(roh), modus, commit)
                (export / 'plan' / (name + '.json')).write_bytes(plan_roh)
                pins = {'plan_sha256': lz.sha256(plan_roh), 'final_input_sha256': lz.sha256(roh), 'way_sha256': lz.sha256(weg_roh)}
                (export / 'pins' / (name + '.json')).write_bytes(lz.kanonisch(pins) + b'\n')
                eintrag.update(status='GEPINNT', pins=pins)
            ergebnis[name] = eintrag
    return ergebnis


def endstand_gleich(seite: dict, fixture: dict) -> bool:
    alben = sorted(({'id': a['id'], 'members': sorted(a['members'])} for a in fixture['albums']), key=lambda a: a['id'])
    return seite['final_photos'] == sorted(a['id'] for a in fixture['assets']) and seite['final_albums'] == alben


def ordnen(wert):
    """Listen ohne Reihenfolge: Swift schreibt ein `Set` in der Reihenfolge seines Speichers, und die ist bei zwei
    Einstellungen mit denselben Werten verschieden (Probelauf p2: `enabledAreas`, `mediaTypes.categories`). Die
    Reihenfolge echter Listen prüft `settings_equal` (das `==` der App über beide Seiten)."""
    if isinstance(wert, dict):
        return {k: ordnen(v) for k, v in wert.items()}
    if isinstance(wert, list):
        return sorted((ordnen(v) for v in wert), key=lambda v: json.dumps(v, sort_keys=True))
    return wert


def einstellungen_wie_fixture(einstellungen: dict, fixture: dict) -> bool:
    """Die Einstellungen der App, wie sie sie speichert, sind die, die die Mediathek nennt."""
    soll = fixture['settings']
    return (SPRACHE.get(soll.get('title_language')) is not None
            and einstellungen.get('titleLanguage') == SPRACHE[soll['title_language']]
            and einstellungen.get('rootFolderTitle') == soll.get('root_folder_title'))


def zonen_wie_geplant(beleg: dict, weg: dict) -> bool:
    rechts = weg['zone'] if weg['mode'] == 'timezone' else 'UTC'
    return beleg['left']['zone'] == 'UTC' and beleg['right']['zone'] == rechts


def thermische_pausen(rechts: list) -> int:
    """Nur abgebrochene Läufe mit belegter thermischer Pause vor dem letzten Lauf."""
    return sum(r.get('complete') is False and r.get('paused') == 'thermal' for r in rechts[:-1])


def laeufe_vollstaendig(beleg: dict, modus: str) -> bool:
    """Jeder Lauf ging zu Ende; nur bei `resume` durften die Läufe vor dem letzten pausieren (`thermal`, gezählt)."""
    links, rechts = beleg['left']['runs'], beleg['right']['runs']
    erwartet = {'repeat': 2, 'permutation': 1, 'timezone': 1, 'append': 2, 'delete': 2}
    if not links or not rechts or len(links) != 1 or not links[0]['complete'] or not rechts[-1]['complete']:
        return False
    if modus == 'resume':
        return (len(rechts) <= PAUSEN + 1 and thermische_pausen(rechts) > 0
                and all(r['paused'] in (None, 'thermal') for r in rechts[:-1]))
    return len(rechts) == erwartet[modus] and all(r['complete'] for r in rechts)


def pause_abgelaufen(laeufe: list, stunde: int) -> bool:
    """Am Ende wartet keine Online-Abfrage mehr auf die Stunde: Apples Drosselung hat den letzten Lauf nicht gestoppt,
    und jeder frühere Lauf endete auf beiden Uhren (`now:` der Pipeline und `ManualTime`) mindestens die Stunde vor dem
    Start des letzten (`AnalysisPipeline.foregroundOnlineCooldown`; die App fragt wieder ab `now - letzte >= Stunde`).
    Orte, die nach einer Antwort offen bleiben, zählen nicht: Sie starten die Stunde nicht und warten auf keine."""
    if not laeufe or any(type(r.get(k)) not in (int, float) for r in laeufe for k in UHR_FELDER) \
            or any(type(r.get('places_throttled')) is not bool for r in laeufe):
        return False
    zuletzt = laeufe[-1]
    return not zuletzt['places_throttled'] and all(
        zuletzt['clock_start'] - r['clock_end'] >= stunde * 1_000_000 and zuletzt['time_start'] - r['time_end'] >= stunde
        for r in laeufe[:-1])


def flaggen(app: dict, gut: bool, fixture: dict, weg: dict, plan: dict, beleg: dict, seiten: tuple, unveraendert: bool,
            welt: bool, stunde: int) -> dict:
    """Nur was der Harness selbst belegt; was er nicht belegen kann, ist falsch."""
    links, rechts = beleg['left'], beleg['right']
    nutzer_leer = all(v == 0 for seite in (links, rechts) for v in seite['user'].values())
    return {
        'build_verified': (gut and app['sauber'] and app['kopf'] == plan['app_commit'] == beleg['app_commit']
                           and all(s['app_commit'] == plan['app_commit'] for s in seiten)),
        'same_final_input': unveraendert and endstand_gleich(links, fixture) and endstand_gleich(rechts, fixture),
        'same_settings_and_decisions': (beleg.get('settings_equal') is True and ordnen(links['settings']) == ordnen(rechts['settings'])
                                        and einstellungen_wie_fixture(links['settings'], fixture) and nutzer_leer
                                        and zonen_wie_geplant(beleg, weg)),
        'complete_analysis': laeufe_vollstaendig(beleg, weg['mode']) and all(s['snapshot'] is not None for s in seiten),
        'cooldown_complete': pause_abgelaufen(links['runs'], stunde) and pause_abgelaufen(rechts['runs'], stunde),
        'same_controlled_geocoder': welt and links['geocoder'] == rechts['geocoder'] == 'FakeGeocoder',
    }


def kontext(pins: dict, links_roh: bytes, rechts_roh: bytes, flags: dict) -> dict:
    return {'schema': 'a148-outcome-context/1', 'data_class': 'synthetic', 'plan_sha256': pins['plan_sha256'],
            'left_sha256': lz.sha256(links_roh), 'right_sha256': lz.sha256(rechts_roh), 'evidence_kind': 'native_reported',
            'flags': flags}


def bericht_vollstaendig(bericht: dict, pins: dict, plan: dict, roh: dict, kontext_roh: bytes, commit: str) -> bool:
    """Der Bericht gehört genau zu diesem Weg und sein Status folgt aus Prüfungen, Funden und Ungemessenen."""
    try:
        gebunden = (bericht['schema'] == 'a148-outcome-report/1' and bericht['comparison_commit'] == commit
                    and bericht['app_commit'] == plan['app_commit'] and bericht['plan_sha256'] == pins['plan_sha256']
                    and bericht['left_sha256'] == lz.sha256(roh['left']) and bericht['right_sha256'] == lz.sha256(roh['right'])
                    and bericht['context_sha256'] == lz.sha256(kontext_roh) and bericht['mode'] == plan['mode']
                    and bericht['not_a_gate'] is True)
        pruefungen, funde, ungemessen = bericht['checks'], bericht['findings'], bericht['unknown']
        form = type(pruefungen) is int and isinstance(funde, dict) and isinstance(ungemessen, list)
        erwartet = 'FINDING' if funde else 'UNMEASURED' if ungemessen or not pruefungen else 'PASS'
        return gebunden and form and bericht['status'] in lz.BERICHT_STATUS and bericht['status'] == erwartet
    except (KeyError, TypeError):
        return False


def vergleichen(export: Path, name: str, eintrag: dict, app: dict, gut: bool, welt: bool, stunde: int, vergleich: Path,
                commit: str) -> dict:
    """Pins erneut prüfen, Kontext belegen, ChatGPTs Vergleich laufen lassen, seinen Bericht gegen die Pins prüfen."""
    datei, pins = name + '.json', eintrag['pins']
    seed = name.split('-')[0]
    if not all((export / k / datei).is_file() for k in ('left', 'right', 'evidence')):
        return dict(eintrag, status='FEHLER', grund=['keine Beobachtung geschrieben (Swift-Log export-run.log)'])
    roh = {k: (export / k / datei).read_bytes() for k in ('plan', 'ways', 'left', 'right', 'evidence')}
    roh['fixture'] = (export / 'fixture' / (seed + '.json')).read_bytes()
    unveraendert = (lz.sha256(roh['fixture']) == pins['final_input_sha256'] and lz.sha256(roh['ways']) == pins['way_sha256']
                    and lz.sha256(roh['plan']) == pins['plan_sha256'])
    d = {k: json.loads(v) for k, v in roh.items()}
    flags = flaggen(app, gut, d['fixture'], d['ways'], d['plan'], d['evidence'], (d['left'], d['right']), unveraendert, welt, stunde)
    for ordner in ('context', 'report'):
        (export / ordner).mkdir(exist_ok=True)
    kontext_roh = lz.kanonisch(kontext(pins, roh['left'], roh['right'], flags)) + b'\n'
    (export / 'context' / datei).write_bytes(kontext_roh)
    lauf = lz.subprocess.run(
        [sys.executable, str(vergleich / 'outcome_compare.py'), *(str(export / k / datei) for k in ('plan', 'left', 'right', 'context')),
         str(export / 'report' / datei), '--plan-sha256', pins['plan_sha256'], '--comparison-commit', commit],
        cwd=vergleich, capture_output=True, text=True, timeout=600)
    if lauf.returncode != 0:
        return dict(eintrag, status='FEHLER', flags=flags, grund=[lauf.stderr.strip()[-600:]])
    bericht = json.loads((export / 'report' / datei).read_bytes())
    if not bericht_vollstaendig(bericht, pins, d['plan'], roh, kontext_roh, commit):
        return dict(eintrag, status='FEHLER', flags=flags, grund=['Bericht unvollständig oder nicht an Pins, Seiten und Kontext gebunden'])
    pausiert = thermische_pausen(d['evidence']['right']['runs'])
    return dict(eintrag, status=bericht['status'], flags=flags, pruefungen=bericht['checks'], funde=bericht['findings'],
                ungemessen=bericht['unknown'], pausierte_laeufe=pausiert, umfang=umfang(d['left']['snapshot']))


def umfang(snapshot) -> dict:
    """Wie viel der Vergleich links sah: Vorschläge je Fach, Stellvertreter, Zuordnungen mit einem Album des Nutzers.
    Ein PASS ohne Vorschlag sagt wenig; der Bericht zählt solche Wege getrennt."""
    if not isinstance(snapshot, dict):
        return {}
    zahl = {fach: len(snapshot.get(fach) or []) for fach in ('open', 'dismissed', 'withheld', 'standins')}
    zahl['matches_with_album'] = sum(1 for m in snapshot.get('matches') or []
                                     if m['content']['best'] is not None or m['content']['alternatives'] or m['content']['same_name_albums'])
    return zahl


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', type=Path, required=True)
    p.add_argument('--app-commit', required=True, help='40 Zeichen; der Kopf muss genau dieser Stand sein')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seeds', required=True, help='z. B. 1-100')
    p.add_argument('--vergleich', type=Path, required=True, help='kampagnen/referenz-v2 mit outcome_compare.py (Blob gepinnt)')
    p.add_argument('--comparison-commit', required=True)
    p.add_argument('--modes', default=','.join(MODI), help='Auswahl, z. B. für eingepflanzte Fehler: repeat,resume')
    a = p.parse_args(argv)
    a.app, a.out, a.vergleich = a.app.resolve(), a.out.resolve(), a.vergleich.resolve()
    seeds = sorted({s for teil in a.seeds.split(',') for s in range(int(teil.split('-')[0]), int(teil.split('-')[-1]) + 1)})
    if not lz.SHA_RE.match(a.comparison_commit) or not lz.SHA_RE.match(a.app_commit):
        raise lz.Abbruch('COMMIT_FORM')
    modi = tuple(m for m in MODI if m in a.modes.split(','))
    if not modi or len(modi) != len(a.modes.split(',')):
        raise lz.Abbruch('MODI')
    for datei, blob in VERGLEICH_BLOBS.items():
        if lz.git(a.vergleich, 'hash-object', datei) != blob:
            raise lz.Abbruch('VERGLEICH_BLOB:%s' % datei)
    app = app_pruefen(a.app)
    lz.vorpruefen(app, a.app_commit)
    stunde, welt = pause_stunde(a.app), welt_belegt(a.app)
    a.out.mkdir(parents=True)  # neu, nie überschreiben
    export, logs = a.out / 'export', a.out / 'logs'
    logs.mkdir()
    basis = dict(os.environ, ALBUMIST_OUTCOME_OUT=str(export), ALBUMIST_OUTCOME_SEEDS=','.join(map(str, seeds)),
                 ALBUMIST_OUTCOME_APP_COMMIT=a.app_commit, ALBUMIST_OUTCOME_MODES=','.join(modi))
    test = ['swift', 'test', '--skip-build', '--filter', 'OutcomeExportTests']
    laeufe = {'bau': lz.swift(a.app, logs, 'bau', ['swift', 'build', '--build-tests'], basis)}
    ergebnis = {}
    if lz.rc_null(laeufe['bau']):
        laeufe['plan'] = lz.swift(a.app, logs, 'export-plan', test, dict(basis, ALBUMIST_OUTCOME_PHASE='plan'))
        ergebnis = pinnen(export, seeds, a.app_commit, stunde, modi)
        laeufe['run'] = lz.swift(a.app, logs, 'export-run', test, dict(basis, ALBUMIST_OUTCOME_PHASE='run'))
    app_nachher = app_pruefen(a.app)
    gut = lz.swift_ok(laeufe, app, app_nachher)
    for name, eintrag in ergebnis.items():
        if eintrag['status'] == 'GEPINNT':
            ergebnis[name] = vergleichen(export, name, eintrag, app, gut, welt, stunde, a.vergleich, a.comparison_commit)
    zaehlung = {}
    for eintrag in ergebnis.values():
        zaehlung[eintrag['status']] = zaehlung.get(eintrag['status'], 0) + 1
    lauf = {'schema': 'a148-inhalte-lauf/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app_pin': a.app_commit,
            'app': app, 'app_nachher': app_nachher, 'swift_ok': gut, 'swift': laeufe, 'pause_stunde': stunde, 'welt_belegt': welt,
            'comparison_commit': a.comparison_commit, 'vergleich_blobs': VERGLEICH_BLOBS, 'modi': list(modi), 'wege': ergebnis,
            'zaehlung': zaehlung}
    (a.out / 'lauf.json').write_bytes(lz.kanonisch(lauf) + b'\n')
    print(json.dumps({'zaehlung': zaehlung, 'swift': laeufe}, ensure_ascii=False))
    return 0 if lz.bestanden(gut, zaehlung) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except lz.Abbruch as fehler:
        print('A148-Inhalte: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

#!/usr/bin/env python3
"""A148 B3: ChatGPTs Testwelten G1, G2, G4, G7 und G10 durch die ganze App (`WorldExportTests` im App-Repo).

Unabhängiger Harness. Er prüft die Pins von ChatGPTs Generatoren (dieselben wie `run_witness_bundle.py`, Profil full),
baut jede Welt mit ChatGPTs eigenem Code, gibt Swift nur eine Kopie ohne `truth` und `provenance`, lässt die App
rechnen und vergleicht mit ChatGPTs Sollwerten: `contract_v2.compare` für jede Welt, dazu je Familie ChatGPTs eigener
Vergleich (G1 `compare`, G2 `expected_grouping`, G4 `expected`, G7 `compare`, G10 `verify_pair` für beide
Reihenfolgen). Jede Welt läuft zweimal: die App findet das Zuhause selbst (`auto`) und der Nutzer hat es bestätigt
(`zuhause`, der Ort des ersten Heimfotos; seit A154 fragt die App danach). Kein Tor, keine Kosten, nur synthetische
Daten. Ergebnis: `bericht.json` und `bericht.md` im neuen Ausgabeordner. Aufruf und Lauf 1: WELTEN.md.
"""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

UHR = '2026-12-17T00:00:00Z'
EXPORT_TEST = 'Tests/AlbumistEngineTests/WorldExportTests.swift'
MODULE = ('generator_g1_unnamed', 'test_generator_g2_travel', 'generator_g4_years', 'generator_g4_residence',
          'generator_g10_dst', 'generator_g10_sparse_home', 'generator_g10_boundary', 'test_generator_g7_metadata',
          'rm5_eligibility_witness', 'contract_v2', 'properties')


class Abbruch(Exception):
    pass


def sha256(daten: bytes) -> str:
    return hashlib.sha256(daten).hexdigest()


def blob(daten: bytes) -> str:
    return hashlib.sha1(b'blob ' + str(len(daten)).encode() + b'\0' + daten).hexdigest()


def kanonisch(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()


def pins_pruefen(chatgpt: Path, referenz: Path, module=MODULE) -> dict:
    """Jede Datei, die der Harness lädt, gegen ChatGPTs eigene Pins (run_witness_bundle.py, Profil full)."""
    bundle = (chatgpt / 'run_witness_bundle.py').read_bytes()
    namen = {}
    exec(compile(bundle, 'run_witness_bundle.py', 'exec'), namen)  # nur Konstanten; main() läuft nicht
    soll = dict(namen['V2'], **namen['FULL_V2'])
    erg = {'run_witness_bundle.py': blob(bundle)}
    for name in module:
        datei = name + '.py'
        ist = blob((chatgpt / datei).read_bytes())
        if soll.get(datei) != ist:
            raise Abbruch(f'PIN {datei}: {ist} statt {soll.get(datei)}')
        erg[datei] = ist
    for datei, pin in namen['FULL_V1'].items():
        ist = blob((referenz / datei).read_bytes())
        if ist != pin:
            raise Abbruch(f'PIN {datei}: {ist} statt {pin}')
        erg[datei] = ist
    return erg


def module_laden(chatgpt: Path, referenz: Path, module=MODULE) -> dict:
    wurzeln = [chatgpt.resolve(), referenz.resolve()]
    # Ein Modul gleichen Namens aus einem anderen Ordner (ein früheres Auspacken, etwa ein anderer Test im selben Lauf)
    # gilt nicht: ChatGPTs Module lesen ihre eigene Datei, und die aus einem gelöschten Ordner gibt es nicht mehr.
    eigene = {p.stem for w in wurzeln for p in w.glob('*.py')}
    for name in [n for n in sys.modules if n in eigene]:
        datei = getattr(sys.modules[name], '__file__', None)
        if datei is None or not any(Path(datei).resolve().is_relative_to(w) for w in wurzeln):
            del sys.modules[name]
    sys.path[:0] = [str(chatgpt), str(referenz)]
    importlib.invalidate_caches()
    return {name: importlib.import_module(name) for name in tuple(module) + ('reference',)}


def git(app: Path, *args) -> str:
    return subprocess.run(['git', '-C', str(app), *args], check=True, capture_output=True, text=True).stdout.strip()


def app_pruefen(app: Path) -> dict:
    kopf = git(app, 'rev-parse', 'HEAD')
    return {'kopf': kopf, 'sauber': git(app, 'status', '--porcelain') == '', 'export_test': (app / EXPORT_TEST).is_file()}


def welten(m: dict, app: str) -> list:
    """Jede Welt mit ChatGPTs eigenem Code: (Name, Familie, Rohbytes, Beiwerk)."""
    w = []
    for v in ('unnamed', 'distinct-named'):
        w.append(('g1-' + v, 'G1', *m['generator_g1_unnamed'].build(app, v)))
    for gap in range(5):
        for heim in ('none', 'possible', 'impossible', 'shared'):
            if heim == 'possible' and gap < 1:
                continue
            w.append((f'g2-luecke{gap}-{heim}', 'G2', *m['test_generator_g2_travel'].build(app, gap, heim)))
    for v in ('within', 'outside', 'eight-years'):
        w.append(('g4-jahre-' + v, 'G4-jahre', *m['generator_g4_years'].build(app, v)))
    for v in ('temporary-364', 'temporary-366', 'move'):
        w.append(('g4-wohnort-' + v, 'G4-wohnort', *m['generator_g4_residence'].build(app, v)))
    for v in ('spring', 'fall'):
        w.append(('g10-uhr-' + v, 'G10-uhr', *m['generator_g10_dst'].build(app, v)))
    for abstand in (14, 30):
        for bloecke in (2, 3):
            w.append((f'g10-selten-{abstand}-{bloecke}', 'G10-selten',
                      *m['generator_g10_sparse_home'].build(app, abstand, bloecke)))
    for v in ('resolved', 'unknown'):
        for reihe in ('forward', 'reverse'):
            w.append((f'g10-grenze-{v}-{reihe}', 'G10-grenze', *m['generator_g10_boundary'].build(app, v, reihe)))
    for mode in m['test_generator_g7_metadata'].MODES:
        basis, roh, plan = m['test_generator_g7_metadata'].build(app, mode)
        w.append(('g7-' + mode, 'G7', roh, {'plan': plan, 'basis': basis}))
    # G7 vergleicht mit der App auf der Ausgangswelt ohne die Abweichung: jede noch nicht vorhandene wird ein eigener Fall.
    vorhanden = {sha256(roh) for _, _, roh, _ in w}
    for _, familie, _, beiwerk in list(w):
        if familie == 'G7' and sha256(beiwerk['basis']) not in vorhanden:
            vorhanden.add(sha256(beiwerk['basis']))
            w.append(('g7-basis-' + sha256(beiwerk['basis'])[:8], 'G7-basis', beiwerk['basis'], {}))
    return w


def nur_eingabe(roh: bytes) -> bytes:
    """Was Swift sehen darf: die Mediathek ohne `truth` und `provenance`."""
    d = json.loads(roh)
    return kanonisch({k: v for k, v in d.items() if k not in ('truth', 'provenance')})


def zuhause(roh: bytes, ersatz=None):
    """Der Ort, den der Nutzer als Zuhause bestätigt hat: der des ersten bestätigten Heimfotos der Welt, sonst des ersten
    Heimfotos, sonst `ersatz` (G2 ohne Heimfoto: ChatGPTs eigener Heimort `s-home`)."""
    d = json.loads(roh)
    orte = {a['id']: a['location'] for a in d['assets']}
    for k in d['truth']['confirmed_home_assets'] + d['truth']['home_assets']:
        if orte.get(k):
            return orte[k]
    return ersatz


def eingabe_schreiben(ziel: Path, liste: list, ersatz: dict) -> list:
    (ziel / 'fixtures').mkdir(parents=True)
    faelle, gesehen = [], {}
    for name, familie, roh, beiwerk in liste:
        stamm = sha256(roh)[:16]
        if stamm not in gesehen:
            daten = nur_eingabe(roh)
            (ziel / 'fixtures' / (stamm + '.json')).write_bytes(daten)
            gesehen[stamm] = sha256(daten)
        for modus, heim in (('auto', None), ('zuhause', zuhause(roh, ersatz.get(familie)))):
            if modus == 'zuhause' and heim is None:
                continue
            faelle.append({'case': f'{name}-{modus}', 'fixture': stamm, 'fixture_sha256': sha256(roh), 'confirmed_home': heim,
                           'welt': name, 'familie': familie, 'modus': modus, 'eingabe_sha256': gesehen[stamm]})
    manifest = {'schema': 'a148-world-manifest/1', 'clock': UHR,
                'cases': [{k: f[k] for k in ('case', 'fixture', 'fixture_sha256', 'confirmed_home')} for f in faelle]}
    (ziel / 'manifest.json').write_bytes(kanonisch(manifest))
    return faelle


def swift(app: Path, logs: Path, umgebung: dict, bauen: bool, test: str = 'WorldExportTests/exportWorlds') -> dict:
    erg = {}
    schritte = ([('bau', ['swift', 'build', '--build-tests'])] if bauen else []) + [
        ('export', ['swift', 'test', '--skip-build', '--filter', test])]
    for name, befehl in schritte:
        start = time.monotonic()
        with (logs / (name + '.log')).open('wb') as log:
            rc = subprocess.run(befehl, cwd=app, env=umgebung, stdout=log, stderr=subprocess.STDOUT, timeout=7200).returncode
        erg[name] = {'rc': rc, 'sekunden': round(time.monotonic() - start, 1)}
        if rc != 0 and name == 'bau':
            break
    return erg


def lesen(ordner: Path, faelle: list) -> dict:
    return {f['case']: (json.loads((ordner / (f['case'] + '.json')).read_bytes())
                        if (ordner / (f['case'] + '.json')).is_file() else None) for f in faelle}


def km(a: dict, b: dict) -> float:
    from math import asin, cos, radians, sin, sqrt
    p1, p2, dl = radians(a['lat']), radians(b['lat']), radians(b['lon'] - a['lon'])
    h = sin((p2 - p1) / 2) ** 2 + cos(p1) * cos(p2) * sin(dl / 2) ** 2
    return 2 * 6371.0088 * asin(min(1.0, sqrt(h)))


def kontext(ref, fall: dict, beob, roh: bytes, kopf: str, uhr: str = UHR):
    """Was stimmen muss, damit ein Vergleich etwas misst. Jede verletzte Bedingung steht im Bericht."""
    if beob is None:
        return ['KEINE_BEOBACHTUNG'], {}
    d = json.loads(roh)
    probleme = [('FALSCH_' + k.upper()) for k, soll in (('schema', 'a148-world-observation/1'), ('app_commit', kopf),
                                                        ('case', fall['case']), ('fixture_sha256', fall['fixture_sha256']),
                                                        ('evaluation_clock', uhr)) if beob.get(k) != soll]
    lauf = beob['run']
    if lauf['paused_because'] is not None:
        probleme.append('PAUSIERT')
    if lauf['places_pending_online']:
        probleme.append('ORTE_OFFEN')
    if set(beob['all_ids']) != {a['id'] for a in d['assets']}:
        probleme.append('INVENTAR')
    orte = [a['location'] for a in d['assets'] if a['location']]
    falsch = 0
    for frage in beob['lookups']:
        naechster = min(orte, key=lambda o: km(o, frage)) if orte else None
        nah = naechster is not None and km(naechster, frage) <= 1.0
        if frage['known'] != nah or (nah and frage['city'] != naechster.get('city')):
            falsch += 1
    if falsch:
        probleme.append('ORTSNAMEN')
    tage = beob['local_days']
    anders = sorted(a['id'] for a in d['assets'] if a['id'] in tage and ref.local_day(a) is not None
                    and tage[a['id']] != ref.local_day(a).isoformat())
    if anders:
        probleme.append('TAGE')
    return probleme, {'tage_anders': len(anders), 'tage_beispiele': anders[:10], 'ortsnamen_falsch': falsch,
                      'abfragen': len(beob['lookups'])}


def mengen(zeilen) -> list:
    return sorted(tuple(sorted(z)) for z in zeilen if z)


def reise_vorschlaege(beob: dict) -> list:
    return [p['members'] for p in beob['proposals'] if p['kind'] == 'trip']


def stadt_vorschlaege(beob: dict) -> list:
    return [p['members'] for p in beob['proposals'] if p['kind'].startswith('placeCollection(') and 'locality' in p['kind']]


def fragen_mitglieder(beob: dict) -> set:
    return set().union(*[set(q['members']) for q in beob['questions']] or [set()])


def vertrag(m: dict, roh: bytes, fall: dict, beob: dict, kopf: str) -> dict:
    """ChatGPTs Vertrag v2 (`contract_v2.compare`, darin Referenz v1). Die Referenz nimmt `confirmed_home_assets` als vom
    Nutzer bestätigtes Zuhause: Sie passt zu `zuhause`, wenn die Welt solche Fotos hat, und zu `auto`, wenn nicht."""
    bestaetigt = bool(json.loads(roh)['truth']['confirmed_home_assets'])
    if beob is None or bestaetigt != (fall['modus'] == 'zuhause'):
        return {'status': 'NICHT_ANWENDBAR'}
    obs = {'schema': 'a148-observation/2', 'data_class': 'synthetic', 'app_commit': kopf, 'base': beob['base'],
           'trip_details': None, 'question_details': None, 'country_folders': None, 'ring_ids': None}
    diff = m['contract_v2'].compare(roh, obs, expected_app_commit=kopf)
    return {'status': diff['status'], 'findings': diff['findings'], 'unknown': sorted(diff['unknown'])}


def g1(m, roh, bei, beob, sauber):
    erg = m['generator_g1_unnamed'].compare(roh, bei, reise_vorschlaege(beob), stadt_vorschlaege(beob),
                                            context_verified=sauber, complete=sauber)
    return erg, {'reisen': mengen(reise_vorschlaege(beob)), 'staedte': mengen(stadt_vorschlaege(beob))}


def g2(m, roh, bei, beob, sauber):
    m['test_generator_g2_travel'].verify(roh, bei)
    weg = {k for k, v in bei['assignment'].items() if v['place'] != 's-home'}
    kern = mengen(set(r) & weg for r in beob['core_trips'])
    vorschlag = mengen(set(r) & weg for r in reise_vorschlaege(beob))
    eins = [tuple(sorted(weg))]
    ist = {'kernreisen': len(kern), 'kern_eine_reise': kern == eins, 'vorschlaege': len(vorschlag),
           'vorschlag_eine_reise': vorschlag == eins, 'reisefotos': sum(map(len, kern)), 'weg': len(weg)}
    if bei['expected_grouping'] != 'one-trip' or not sauber:
        return 'UNMEASURED', ist
    return ('PASS' if kern == eins and vorschlag == eins else 'FINDING'), ist


def g4_jahre(m, roh, bei, beob, sauber):
    soll = m['generator_g4_years'].verify(roh, bei)
    folgen = mengen(e['members'] for e in json.loads(roh)['truth']['episodes'])
    kern = mengen(beob['core_trips'])
    heim, fragen = set(beob['home_ids']), fragen_mitglieder(beob)
    ist = {'travel_episodes': len(kern), 'routine_episodes': sum(1 for f in folgen if set(f) <= heim),
           'question_required': bool(fragen & set().union(*map(set, folgen))), 'trip_photos': sum(map(len, kern))}
    if not sauber:
        return 'UNMEASURED', {'soll': soll, 'ist': ist}
    return ('PASS' if ist == soll and kern == folgen else 'FINDING'), {'soll': soll, 'ist': ist, 'reisen_gleich': kern == folgen}


def g4_wohnort(m, roh, bei, beob, sauber):
    m['generator_g4_residence'].verify(roh, bei)
    return 'UNMEASURED', {'grund': bei['reason'], 'kernreisen': len(beob['core_trips']),
                          'reisefotos': sum(map(len, beob['core_trips'])), 'heimfotos': len(beob['home_ids'])}


def g10_uhr(m, roh, bei, beob, sauber):
    m['generator_g10_dst'].verify(roh, bei)
    tage = beob['local_days']
    falsch = [e['id'] for e in bei['events'] if tage.get(e['id']) != e['wall'][:10]]
    folge = tuple(sorted(json.loads(roh)['truth']['episodes'][0]['members']))
    kern = mengen(beob['core_trips'])
    ist = {'tage_falsch': falsch, 'kernreisen': len(kern), 'reise_gleich': folge in kern}
    if beob['run']['paused_because'] is not None:
        return 'UNMEASURED', ist
    return ('PASS' if not falsch and folge in kern else 'FINDING'), ist


def g10_selten(m, roh, bei, beob, sauber):
    m['generator_g10_sparse_home'].verify(roh, bei)
    d = json.loads(roh)
    folgen = mengen(e['members'] for e in d['truth']['episodes'])
    kern = mengen(beob['core_trips'])
    heim_soll, heim_ist = set(d['truth']['home_assets']), set(beob['home_ids'])
    ist = {'reisen_gleich': kern == folgen, 'kernreisen': len(kern), 'soll_reisen': len(folgen),
           'heim_als_reise': len(heim_soll - heim_ist), 'reise_als_heim': len(heim_ist - heim_soll)}
    if not sauber:
        return 'UNMEASURED', ist
    return ('PASS' if kern == folgen and heim_ist == heim_soll else 'FINDING'), ist


def bild(beob: dict):
    """Alles, was die App aus der Mediathek gemacht hat, ohne Reihenfolge der Eingabe."""
    return (mengen(beob['core_trips']), sorted(beob['home_ids']), sorted(
        (p['kind'], p['title'], p['folder_path'], p['members'], p['optional_members']) for p in beob['proposals']),
            mengen(q['members'] for q in beob['questions']), beob['local_days'])


def g7(m, roh, bei, beob, basis_beob, sauber):
    plan, basis = bei['plan'], bei['basis']
    if beob is None or basis_beob is None:
        return 'UNMEASURED', {'grund': 'keine Beobachtung'}
    optional = sorted(set().union(*[set(p['optional_members']) for p in beob['proposals'] if p['kind'] == 'trip'] or [set()]))
    obs = {'baseline_sha': sha256(basis), 'fixture_sha': sha256(roh), 'evaluation_clock': beob['evaluation_clock'],
           'baseline_trips': basis_beob['core_trips'], 'trips': beob['core_trips'], 'all_ids': beob['all_ids'],
           'optional_ids': optional}
    erg = m['test_generator_g7_metadata'].compare(basis, roh, plan, obs, context_verified=sauber, complete=sauber)
    soll = mengen(set(g) & set(plan['clean']) for g in plan['groups'])
    return erg, {'basis_wie_plan': mengen(set(g) & set(plan['clean']) for g in basis_beob['core_trips']) == soll,
                 'kernreisen': len(beob['core_trips']), 'optional_in_reisen': optional}


FAMILIEN = {'G1': g1, 'G2': g2, 'G4-jahre': g4_jahre, 'G4-wohnort': g4_wohnort, 'G10-uhr': g10_uhr,
            'G10-selten': g10_selten}
# Probleme, die den jeweiligen Vergleich nicht stören: G10-uhr misst die Tage selbst.
ERLAUBT = {'G10-uhr': {'TAGE'}}


def auswerten(m: dict, liste: list, faelle: list, beob: dict, kopf: str) -> list:
    welt = {name: (familie, roh, bei) for name, familie, roh, bei in liste}
    nach_sha = {(f['fixture_sha256'], f['modus']): f['case'] for f in faelle}
    zeilen = []
    for f in faelle:
        familie, roh, bei = welt[f['welt']]
        b = beob[f['case']]
        probleme, info = kontext(m['reference'], f, b, roh, kopf)
        sauber = not (set(probleme) - ERLAUBT.get(familie, set()))
        zeile = {k: f[k] for k in ('case', 'welt', 'familie', 'modus')}
        zeile.update(kontext=probleme, kontext_info=info, vertrag=vertrag(m, roh, f, b, kopf))
        if b is None:
            zeile.update(urteil='UNMEASURED', details={'grund': 'keine Beobachtung'})
        elif familie in FAMILIEN:
            zeile['urteil'], zeile['details'] = FAMILIEN[familie](m, roh, bei, b, sauber)
        elif familie == 'G7':
            basis = beob.get(nach_sha.get((sha256(bei['basis']), f['modus'])))
            ok = sauber and basis is not None and not kontext(m['reference'], {**f, 'case': basis['case'],
                                                                               'fixture_sha256': sha256(bei['basis'])},
                                                                basis, bei['basis'], kopf)[0]
            zeile['urteil'], zeile['details'] = g7(m, roh, bei, b, basis, ok)
        elif familie == 'G10-grenze':
            zeile['urteil'], zeile['details'] = 'PAAR', {}
        else:
            zeile['urteil'], zeile['details'] = 'BASIS', {}
        zeilen.append(zeile)
    # G10-grenze: beide Reihenfolgen derselben Welt müssen dasselbe Ergebnis geben.
    for v in ('resolved', 'unknown'):
        hin, her = welt[f'g10-grenze-{v}-forward'], welt[f'g10-grenze-{v}-reverse']
        m['generator_g10_boundary'].verify_pair((hin[1], hin[2]), (her[1], her[2]))
        for modus in ('auto', 'zuhause'):
            a, b = beob.get(f'g10-grenze-{v}-forward-{modus}'), beob.get(f'g10-grenze-{v}-reverse-{modus}')
            if f'g10-grenze-{v}-forward-{modus}' not in beob:
                continue
            urteil = 'UNMEASURED' if a is None or b is None else 'PASS' if bild(a) == bild(b) else 'FINDING'
            zeilen.append({'case': f'g10-grenze-{v}-{modus}', 'welt': f'g10-grenze-{v}', 'familie': 'G10-grenze',
                           'modus': modus, 'kontext': [], 'kontext_info': {}, 'vertrag': {'status': 'NICHT_ANWENDBAR'},
                           'urteil': urteil, 'details': {'hin_reisen': None if a is None else len(a['core_trips']),
                                                         'her_reisen': None if b is None else len(b['core_trips'])}})
    return zeilen


def zusammenfassen(zeilen: list) -> dict:
    from collections import Counter
    return {
        'urteile': dict(sorted(Counter(f"{z['familie']} {z['modus']} {z['urteil']}" for z in zeilen
                                       if z['urteil'] not in ('PAAR', 'BASIS')).items())),
        'vertrag': dict(sorted(Counter(f"{z['modus']} {z['vertrag']['status']}" for z in zeilen).items())),
        'vertrag_funde': dict(sorted(Counter(k for z in zeilen for k in z['vertrag'].get('findings', {})).items())),
        'kontext': dict(sorted(Counter(p for z in zeilen for p in z['kontext']).items())),
    }


def markdown(bericht: dict) -> str:
    z = [f"# A148 B3: ChatGPTs Testwelten durch die App ({bericht['app_commit'][:8]})", '',
         f"Erzeugt {bericht['erzeugt']}, Uhr der Auswertung {UHR}, {bericht['faelle']} Fälle, "
         f"Swift {bericht['swift']}.", '', '| Fall | Urteil | Vertrag v2 | Kontext | Einzelheiten |', '|---|---|---|---|---|']
    for r in bericht['zeilen']:
        if r['urteil'] in ('PAAR', 'BASIS') and r['vertrag']['status'] == 'NICHT_ANWENDBAR':
            continue
        funde = ', '.join(r['vertrag'].get('findings', {})) or '–'
        z.append(f"| {r['case']} | {r['urteil']} | {r['vertrag']['status']}: {funde} | {', '.join(r['kontext']) or 'ok'} | "
                 f"{json.dumps(r['details'], ensure_ascii=False, sort_keys=True)[:300]} |")
    z += ['', '## Zusammenfassung', '', '```', json.dumps(bericht['zusammenfassung'], ensure_ascii=False, indent=1,
                                                       sort_keys=True), '```', '']
    return '\n'.join(z)


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument('--app', type=Path, required=True, help='sauberer Checkout der App mit WorldExportTests')
    a.add_argument('--chatgpt', type=Path, required=True, help='kampagnen/referenz-v2 auf ChatGPTs Zweig')
    a.add_argument('--referenz', type=Path, required=True, help='kampagnen/linux/referenz-v1')
    a.add_argument('--chatgpt-commit', default=None, help='Commit von ChatGPTs Zweig, nur für den Bericht')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    a.add_argument('--ohne-bau', action='store_true', help='Tests sind schon gebaut')
    a.add_argument('--teile', type=int, default=1, help='Fälle in so vielen Teilen parallel rechnen')
    args = a.parse_args(argv)
    args.out = args.out.resolve()   # die App liest die Pfade in ihrem eigenen Ordner (Lauf 2026-12-17-zuhause)
    args.out.mkdir(parents=True)
    pins = pins_pruefen(args.chatgpt, args.referenz)
    m = module_laden(args.chatgpt, args.referenz)
    app = app_pruefen(args.app)
    if not app['sauber'] or not app['export_test']:
        raise Abbruch(f'App nicht sauber oder ohne {EXPORT_TEST}: {app}')
    liste = welten(m, app['kopf'])
    faelle = eingabe_schreiben(args.out / 'eingabe', liste, {'G2': m['test_generator_g2_travel'].PLACES['s-home']})
    umgebung = dict(os.environ, ALBUMIST_WORLDS_IN=str(args.out / 'eingabe'),
                    ALBUMIST_WORLDS_OUT=str(args.out / 'beobachtung'), ALBUMIST_WORLDS_APP_COMMIT=app['kopf'],
                    ALBUMIST_WORLDS_SHARDS=str(args.teile), SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=str(args.teile))
    (args.out / 'logs').mkdir()
    lauf = swift(args.app, args.out / 'logs', umgebung, not args.ohne_bau)
    unveraendert = all(sha256((args.out / 'eingabe' / 'fixtures' / (f['fixture'] + '.json')).read_bytes())
                       == f['eingabe_sha256'] for f in faelle)
    if not unveraendert or app_pruefen(args.app)['kopf'] != app['kopf']:
        raise Abbruch('Eingabe oder App während des Laufs verändert')
    beob = lesen(args.out / 'beobachtung', faelle) if (args.out / 'beobachtung').is_dir() else {f['case']: None for f in faelle}
    zeilen = auswerten(m, liste, faelle, beob, app['kopf'])
    bericht = {'schema': 'a148-welten-bericht/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app_commit': app['kopf'],
               'chatgpt_commit': args.chatgpt_commit, 'pins': pins, 'swift': lauf, 'uhr': UHR,
               'erzeugt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'faelle': len(faelle),
               'zeilen': zeilen, 'zusammenfassung': zusammenfassen(zeilen)}
    (args.out / 'bericht.json').write_bytes(kanonisch(bericht))
    (args.out / 'bericht.md').write_text(markdown(bericht))
    print(json.dumps(bericht['zusammenfassung'], ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Abbruch as e:
        print('ABBRUCH:', e, file=sys.stderr)
        sys.exit(2)

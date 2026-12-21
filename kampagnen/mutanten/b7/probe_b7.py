#!/usr/bin/env python3
"""A148 B7 (Fable-Testplan 16.12.2026): Mutationsprobe für Anlegen, Rückgängig, Kauf, Ortszeit und Album-Abgleich.

Je Mutant aus `mutanten.py` (gewählt von einem frischen Agenten, der die Tests nicht kannte): die Stelle muss genau einmal
vorkommen; einbauen, `swift build --build-tests`, alle Linux-Kerntests (`swift test --skip-build --parallel`, wie
`probe2.py`), zurücksetzen, prüfen, dass die App wieder sauber am Pin ist. Vorher ein Kontrolllauf ohne Fehler: ein Test,
der dort schon rot ist, fängt keinen Mutanten. Nur ausgedachte Daten.

  probe_b7.py --app <App am Pin> --pin <SHA> --mutanten mutanten.py --out <Ordner> [--teil i --teile n] [--kontrolle]
  probe_b7.py --zusammenfassen <Ordner mit ergebnis-*.json>
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ZUFALL = ('RandomLibraryTests', 'LibraryPropertyTests', 'LibraryRuleTests')
BAU_S, TEST_S = 3600, 1500


def mutanten_laden(pfad: Path):
    """Die Datei ist reine Daten: nur `dict` ist erlaubt."""
    ns = {}
    exec(compile(Path(pfad).read_text(), str(pfad), 'exec'), {'__builtins__': {'dict': dict}}, ns)
    return [dict(m, reserve=False) for m in ns['MUTANTS']] + [dict(m, reserve=True) for m in ns.get('RESERVE', [])]


def sh(args, cwd: Path, log: Path, timeout: int):
    start = time.monotonic()
    with open(log, 'w') as f:
        try:
            rc = subprocess.run(args, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            rc = 'ZEITLIMIT'
    return rc, round(time.monotonic() - start, 1)


def fehler(text: str) -> dict:
    """Rote Tests im Log von `swift test` (Swift Testing und XCTest), wie `probe2.failures`."""
    tests = sorted(set(re.findall(r'✘ Test (?!run with )(.+?) (?:failed|recorded)', text)))
    dateien = sorted(set(re.findall(r'recorded an issue.*? at ([A-Za-z0-9_+]+\.swift):\d+', text)))
    xctest = sorted(set(re.findall(r"Test Case '(.+?)' failed", text)))
    stellen = [z[:300] for z in text.splitlines() if 'recorded an issue' in z or ': error: ' in z][:12]
    summe = [z[:300] for z in text.splitlines() if re.search(r'Test run with|Executed \d+ tests', z)][-4:]
    return dict(tests=tests, dateien=dateien, xctest=xctest, stellen=stellen, summe=summe)


def zufallstest(datei: str) -> bool:
    return re.split(r'[+.]', datei, maxsplit=1)[0] in ZUFALL


def sauber(app: Path, pin: str) -> bool:
    kopf = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=app, capture_output=True, text=True).stdout.strip()
    rest = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=app, capture_output=True, text=True).stdout
    return kopf == pin and not rest.strip()


def kontrolle_gruen(kontrolle: dict) -> bool:
    return (type(kontrolle.get('rc')) is int and kontrolle['rc'] == 0
            and not (kontrolle.get('tests') or kontrolle.get('xctest')))


def messurteil(rc, neu_tests, neu_xc, kontrolle: dict) -> str:
    if not kontrolle_gruen(kontrolle) or type(rc) is not int:
        return 'NICHT_MESSBAR'
    if neu_tests or neu_xc:
        return 'GEFANGEN' if rc == 1 else 'NICHT_MESSBAR'
    return 'ÜBERLEBT' if rc == 0 else 'NICHT_MESSBAR'


def einordnen(rc, f: dict, kontrolle: dict) -> dict:
    """Ein Treffer braucht einen neuen benannten Testfehler und eine grüne Kontrolle."""
    neu_tests = [t for t in f['tests'] if t not in kontrolle.get('tests', [])]
    neu_xc = [t for t in f['xctest'] if t not in kontrolle.get('xctest', [])]
    neu_dateien = [d for d in f['dateien'] if d not in kontrolle.get('dateien', [])]
    urteil = messurteil(rc, neu_tests, neu_xc, kontrolle)
    zufall = urteil == 'GEFANGEN' and any(zufallstest(d) for d in neu_dateien)
    return dict(neu_tests=neu_tests, neu_xctest=neu_xc, neu_dateien=neu_dateien,
                zufallstests='GEFANGEN' if zufall else ('NICHT_MESSBAR' if urteil == 'NICHT_MESSBAR' else 'ÜBERLEBT'),
                alle=urteil)


def messen(app: Path, m: dict, out: Path, kontrolle: dict) -> dict:
    pfad = app / m['file']
    quelle = pfad.read_text()
    r = {k: m[k] for k in ('id', 'area', 'file', 'what', 'reserve')}
    r['stellen'] = quelle.count(m['old'])
    if r['stellen'] != 1 or m['old'] == m['new']:
        return dict(r, status='UNGÜLTIG', grund=f"Stelle kommt {r['stellen']}-mal vor")
    try:
        pfad.write_text(quelle.replace(m['old'], m['new']))
        rc, s = sh(['swift', 'build', '--build-tests'], app, out / f"{m['id']}-bau.log", BAU_S)
        r['bauen'] = dict(rc=rc, s=s)
        if rc != 0:
            return dict(r, status='UNGÜLTIG', grund='baut nicht', fehler=fehler((out / f"{m['id']}-bau.log").read_text(errors='replace'))['stellen'])
        rc, s = sh(['swift', 'test', '--skip-build', '--parallel'], app, out / f"{m['id']}-test.log", TEST_S)
        r['testen'] = dict(rc=rc, s=s)
        if rc == 'ZEITLIMIT':
            return dict(r, status='ZEITLIMIT', alle='NICHT_MESSBAR', zufallstests='NICHT_MESSBAR')
        f = fehler((out / f"{m['id']}-test.log").read_text(errors='replace'))
        einordnung = einordnen(rc, f, kontrolle)
        status = 'NICHT_MESSBAR' if einordnung['alle'] == 'NICHT_MESSBAR' else 'GEMESSEN'
        return dict(r, status=status, **f, **einordnung)
    finally:
        pfad.write_text(quelle)
        if not sauber(app, kontrolle['pin']):
            raise SystemExit(f"Rücksetzen nach {m['id']} fehlgeschlagen")


def lauf(a) -> int:
    app, out = Path(a.app).resolve(), Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not sauber(app, a.pin):
        raise SystemExit('App nicht sauber am Pin')
    alle = mutanten_laden(Path(a.mutanten))
    if a.nur:
        alle = [m for m in alle if m['id'] in a.nur.split(',')]
    teil = alle[a.teil::a.teile]
    ergebnis = dict(schema='a148-b7-mutanten/1', data_class='synthetic', pin=a.pin, teil=a.teil, teile=a.teile,
                    start=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                    erwartete_mutanten=[m['id'] for m in teil], mutanten=[])
    kontrolle = dict(pin=a.pin, rc=None, tests=[], xctest=[], dateien=[])
    rc, s = sh(['swift', 'build', '--build-tests'], app, out / 'kontrolle-bau.log', BAU_S)
    ergebnis['kontrolle_bau'] = dict(rc=rc, s=s)
    if rc != 0:
        raise SystemExit('Pin baut nicht')
    if a.kontrolle:
        rc, s = sh(['swift', 'test', '--skip-build', '--parallel'], app, out / 'kontrolle-test.log', TEST_S)
        f = fehler((out / 'kontrolle-test.log').read_text(errors='replace'))
        kontrolle.update(rc=rc, tests=f['tests'], xctest=f['xctest'], dateien=f['dateien'])
        ergebnis['kontrolle'] = dict(kontrolle, s=s, summe=f['summe'])
        print('Kontrolle', rc, s, f['tests'][:5], flush=True)
    datei = out / f'ergebnis-{a.teil}.json'
    for m in teil:
        r = messen(app, m, out, kontrolle)
        ergebnis['mutanten'].append(r)
        datei.write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1) + '\n')
        print(r['id'], r['status'], r.get('alle'), r.get('zufallstests'), r.get('bauen'), r.get('testen'),
              ', '.join(r.get('neu_tests', [])[:4]), flush=True)
    datei.write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1) + '\n')
    return 0


def archivurteil(m: dict, kontrolle: dict) -> dict:
    """Alte Ergebnisdateien erneut einordnen, auch wenn sie einen Abbruch als Treffer führten."""
    status = m['status']
    if status == 'UNGÜLTIG':
        return m
    urteil = messurteil((m.get('testen') or {}).get('rc'), m.get('neu_tests'), m.get('neu_xctest'), kontrolle)
    if status != 'GEMESSEN' or urteil == 'NICHT_MESSBAR':
        return dict(m, status='ZEITLIMIT' if status == 'ZEITLIMIT' else 'NICHT_MESSBAR',
                    alle='NICHT_MESSBAR', zufallstests='NICHT_MESSBAR')
    return dict(m, alle=urteil,
                zufallstests='GEFANGEN' if urteil == 'GEFANGEN' and m.get('zufallstests') == 'GEFANGEN' else 'ÜBERLEBT')


def zusammenfassen(ordner: Path) -> str:
    teile = [json.loads(p.read_text()) for p in sorted(Path(ordner).rglob('ergebnis-*.json'))]
    ms = sorted((archivurteil(m, t.get('kontrolle', {})) for t in teile for m in t['mutanten']),
                key=lambda m: m['id'])
    gesamt = teile[0].get('teile') if teile else None
    vollstaendig = (type(gesamt) is int and gesamt > 0
                    and all(t.get('teile') == gesamt and t['pin'] == teile[0]['pin'] for t in teile)
                    and sorted(t['teil'] for t in teile) == list(range(gesamt))
                    and len({m['id'] for m in ms}) == len(ms)
                    and all(t['mutanten'] and kontrolle_gruen(t.get('kontrolle', {})) for t in teile)
                    and all('erwartete_mutanten' not in t
                            or t['erwartete_mutanten'] == [m['id'] for m in t['mutanten']] for t in teile))
    regulaer = [m for m in ms if not m['reserve']]
    gemessen = [m for m in regulaer if m.get('alle') in ('GEFANGEN', 'ÜBERLEBT')]
    offen = len(regulaer) - len(gemessen)
    if vollstaendig and gemessen:
        ergebnis = (f"**Gefangen von allen Linux-Tests: {sum(m['alle'] == 'GEFANGEN' for m in gemessen)} "
                    f"von {len(gemessen)} messbaren regulären Mutanten**; "
                    f"Zufallstests: {sum(m['zufallstests'] == 'GEFANGEN' for m in gemessen)}; "
                    f"regulär ohne Messurteil: {offen} von {len(regulaer)}.")
    else:
        ergebnis = ("**Keine Gesamtquote.** Keine messbaren regulären Mutanten oder kein vollständiger Satz "
                    "eindeutiger Teile am selben Pin mit grünen Kontrollen.")
    zeilen = ['# A148 B7: Mutationsprobe', '',
              f"Pin `{teile[0]['pin'] if teile else '?'}`, {len(teile)} Teile; Kontrolle: "
              + '; '.join(f"Teil {t['teil']} rc {t.get('kontrolle', {}).get('rc')}, rot {t.get('kontrolle', {}).get('tests', [])}"
                          for t in teile), '',
              ergebnis, '',
              f"Ungültig: {sum(m['status'] == 'UNGÜLTIG' for m in ms)}; "
              f"Zeitlimit: {sum(m['status'] == 'ZEITLIMIT' for m in ms)}; "
              f"sonst nicht messbar: {sum(m['status'] == 'NICHT_MESSBAR' for m in ms)}.", '',
              '| ID | Bereich | Reserve | Status | Alle | Zufall | neue rote Tests | Bau / Test (s) |', '|---|---|---|---|---|---|---|---|']
    for m in ms:
        rot = ', '.join(m.get('neu_tests', []) + m.get('neu_xctest', []))[:160]
        zeilen.append(f"| {m['id']} | {m['area']} | {'ja' if m['reserve'] else ''} | {m['status']} | {m.get('alle', '')} | "
                      f"{m.get('zufallstests', '')} | {rot} | {(m.get('bauen') or {}).get('s', '')} / {(m.get('testen') or {}).get('s', '')} |")
    return '\n'.join(zeilen) + '\n'


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--app')
    p.add_argument('--pin')
    p.add_argument('--mutanten')
    p.add_argument('--out')
    p.add_argument('--teil', type=int, default=0)
    p.add_argument('--teile', type=int, default=1)
    p.add_argument('--kontrolle', action='store_true')
    p.add_argument('--nur', default='')
    p.add_argument('--zusammenfassen')
    a = p.parse_args(argv)
    if a.zusammenfassen:
        text = zusammenfassen(Path(a.zusammenfassen))
        print(text)
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
                f.write(text)
        return 0
    return lauf(a)


if __name__ == '__main__':
    sys.exit(main())

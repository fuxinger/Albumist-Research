#!/usr/bin/env python3
"""A148 Mutationsprobe (Wegwerf-Skript): je ein absichtlicher Fehler in der App-Analyse, bauen, Linux-Kerntests wie CI.

Aufruf: probe.py [--check] [M01 M02 ...]
--check zählt nur, ob jede Stelle genau einmal vorkommt. Jede Datei wird danach immer zurückgesetzt.
"""
import json, os, pathlib, re, signal, subprocess, sys, time

REPO = pathlib.Path('/home/user/albumist-ios')
OUT = pathlib.Path('/tmp/mut/out2')
PIN = '2f8abda0814fd35c013f017fda12798362fc4b9c'
SWIFT = '/home/user/toolchain/swift-6.4.3-RELEASE-ubuntu24.04/usr/bin'
ENV = dict(os.environ, PATH=SWIFT + ':' + os.environ['PATH'])
TD = 'Sources/AlbumistCore/Trips/TripDetector.swift'
RP = 'Sources/AlbumistCore/Trips/RecurringPlaces.swift'

MUTANTS = [
    dict(id='M01', file=TD, what='R2: eine Reise schon ab 4 statt 5 GPS-Fotos (TripDetector.Configuration.minPhotos)',
         old='        public var minPhotos: Int = 5\n', new='        public var minPhotos: Int = 4\n'),
    dict(id='M02', file=TD, what='R2: eine Reise erst ab 6 statt 5 GPS-Fotos (TripDetector.Configuration.minPhotos)',
         old='        public var minPhotos: Int = 5\n', new='        public var minPhotos: Int = 6\n'),
    dict(id='M03', file=RP, what='R1: Frage erst ab 5 statt 4 getrennten Aufenthalten (RecurringPlaces.minimumStays)',
         old='    public static let minimumStays = 4\n', new='    public static let minimumStays = 5\n'),
    dict(id='M05', file='Sources/AlbumistCore/Proposals/ProposalEngine.swift',
         what='Reiserand: Datumsbereich eines Reise-Vorschlags endet einen Tag zu spät (ProposalEngine, Reise-Vorschlag)',
         old='                dateRange: DateInterval(start: d.trip.start, end: d.trip.end),\n',
         new='                dateRange: DateInterval(start: d.trip.start, end: d.trip.end.addingTimeInterval(86_400)),\n'),
    dict(id='M06', file=TD, what='Bestätigte Heimat: das vom Nutzer gewählte Zuhause wird übergangen (HomeReference.referenceCenters)',
         old='        if case .chosen(let place) = settings.home(at: date) { return [place.center] }\n',
         new='        // M06: gewähltes Zuhause übergangen\n'),
    dict(id='M07', file=TD, what='Reihenfolge: GPS-Fotos werden vor dem Gruppieren nicht nach Zeit sortiert (TripDetector.located)',
         old='            .sorted { ($0.creationDate!, $0.id) < ($1.creationDate!, $1.id) }\n    }\n\n    /// Where the user lived when.',
         new='    }\n\n    /// Where the user lived when.'),
    dict(id='M08', file='Sources/AlbumistCore/Trips/TripIdentity.swift',
         what='Etappe: eine weitergeführte Reise behält nur ihre alten Fotos, neue werden nicht nachgetragen (TripIdentity.carryOver)',
         old='            result[pair.current].id = previous[pair.previous].id\n',
         new='            result[pair.current].id = previous[pair.previous].id\n'
             '            result[pair.current].geotaggedAssetIDs = result[pair.current].geotaggedAssetIDs'
             '.filter(Set(previous[pair.previous].members).contains)\n'),
    dict(id='M09', file=RP, what='Kalender statt Dauer: R1 zählt Aufenthalte je Kalenderjahr statt in 365 Tagen (RecurringPlaces.isRecurring)',
         old='            while sorted[hi].timeIntervalSince(sorted[lo]) > window { lo += 1 }\n',
         new='            while Calendar(identifier: .gregorian).component(.year, from: sorted[hi])'
             ' != Calendar(identifier: .gregorian).component(.year, from: sorted[lo]) { lo += 1 }\n'),
    dict(id='M10', file='Sources/AlbumistCore/Status/OrganizationStatusResolver.swift',
         what='Zählung: ein Foto gilt als sortiert, sobald irgendein Hauptbereich sortiert ist, statt alle (OrganizationStatusResolver.overall)',
         old='        if r.done == r.relevant { return .fullyOrganized }\n', new='        if r.done > 0 { return .fullyOrganized }\n'),
]
RANDOM_FILES = ('RandomLibraryTests.swift', 'LibraryPropertyTests.swift', 'LibraryPropertyTests+Outcome.swift',
                'LibraryPropertyTests+Shrinking.swift', 'LibraryRuleTests.swift', 'LibraryRuleTests+Suggestions.swift',
                'LibraryRuleTests+Detector.swift')


def sh(args, log=None, timeout=None):
    start = time.monotonic()
    with open(log, 'w') if log else open(os.devnull, 'w') as f:
        try:
            rc = subprocess.run(args, cwd=REPO, env=ENV, stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            rc = 'ZEITLIMIT'
    return rc, round(time.monotonic() - start, 1)


def clean():
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=REPO, capture_output=True, text=True).stdout
    return head == PIN and not dirty.strip()


def failures(log):
    text = pathlib.Path(log).read_text(errors='replace')
    tests = sorted(set(re.findall(r'✘ Test (.+?) (?:failed|recorded)', text)))
    files = sorted(set(re.findall(r'recorded an issue.*? at ([A-Za-z0-9_+]+\.swift):\d+', text)))
    xc = sorted(set(re.findall(r"Test Case '(.+?)' failed", text)))
    issues = [l[:300] for l in text.splitlines() if 'recorded an issue' in l or ': error: ' in l][:12]
    summary = [l[:300] for l in text.splitlines() if re.search(r'Test run with|Executed \d+ tests', l)][-4:]
    return dict(tests=tests, files=files, xctest=xc, issues=issues, summary=summary)


def main():
    check = '--check' in sys.argv
    wanted = [a for a in sys.argv[1:] if a.startswith('M')]
    todo = [m for m in MUTANTS if not wanted or m['id'] in wanted]
    assert clean(), 'Arbeitskopie nicht sauber oder nicht am Pin'
    results = []
    current = {}

    def stop(*_):
        raise SystemExit('abgebrochen')
    signal.signal(signal.SIGTERM, stop)
    for m in todo:
        path = REPO / m['file']
        source = path.read_text()
        count = source.count(m['old'])
        r = dict(id=m['id'], what=m['what'], file=m['file'], stellen=count)
        if count != 1:
            r['status'] = 'UNGÜLTIG'
            r['grund'] = f'Stelle kommt {count}-mal vor'
            results.append(r)
            continue
        if check:
            r['status'] = 'OK'
            results.append(r)
            continue
        try:
            path.write_text(source.replace(m['old'], m['new']))
            (OUT / 'current').write_text(m['file'])
            rc, secs = sh(['swift', 'build', '--build-tests'], OUT / f"{m['id']}-build.log", timeout=3600)
            r['bauen'] = dict(rc=rc, s=secs)
            if rc != 0:
                r['status'] = 'UNGÜLTIG'
                r['grund'] = 'baut nicht'
            else:
                rc, secs = sh(['swift', 'test', '--skip-build', '--parallel'], OUT / f"{m['id']}-test.log", timeout=1500)
                r['testen'] = dict(rc=rc, s=secs)
                if rc == 'ZEITLIMIT':
                    r['status'] = 'ZEITLIMIT'
                else:
                    f = failures(OUT / f"{m['id']}-test.log")
                    r.update(f)
                    random_hit = any(x in RANDOM_FILES for x in f['files'])
                    other_hit = any(x not in RANDOM_FILES for x in f['files']) or bool(f['xctest'])
                    r['zufallstests'] = 'GEFANGEN' if random_hit else 'ÜBERLEBT'
                    r['alle_schnellen_tests'] = 'GEFANGEN' if (random_hit or other_hit or rc != 0) else 'ÜBERLEBT'
                    r['status'] = 'GEMESSEN'
        finally:
            path.write_text(source)
            (OUT / 'current').write_text('')
            assert clean(), f"Rücksetzen nach {m['id']} fehlgeschlagen"
        results.append(r)
        (OUT / 'results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1))
        print(m['id'], r.get('status'), r.get('zufallstests'), r.get('alle_schnellen_tests'), r.get('bauen'), r.get('testen'), flush=True)
    if check:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    else:
        rc, secs = sh(['swift', 'build', '--build-tests'], OUT / 'rebuild-pin.log', timeout=3600)
        print('Pin neu gebaut', rc, secs, flush=True)


if __name__ == '__main__':
    main()

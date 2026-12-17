#!/usr/bin/env python3
"""A148 G5 (Teil 13): ChatGPTs Welt „Umzug, bestätigt“ (Wohnort-Geschichte) durch die echte App.

Die App (`HomeWorldExportTests`, App-Repo) rechnet die erste Analyse, die Frage „Dein Zuhause?“ mit ihrem Vorschlag
(Ort und Monat), die Antwort des Nutzers (ChatGPTs Welt legt sie fest: s-new seit Juni 2022), den Stand danach, eine
weitere Analyse und einen Neustart der App; ChatGPTs `compare` (`test_generator_g5_move.py` @b61339ea) urteilt. Dazu
nennt der Bericht, welcher Teil abweicht. Nur ausgedachte Daten.

Aufruf: python3 -I zuhause.py --app <App-Checkout> --chatgpt <referenz-v2 @b61339ea> --referenz <referenz-v1 @8c688aa0>
--out <neuer Ordner>
"""
import argparse
import json
import os
from pathlib import Path
import sys

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import welten as w  # noqa: E402

EXPORT_TEST = 'Tests/AlbumistEngineTests/HomeWorldExportTests.swift'
TEST = 'HomeWorldExportTests/exportHomeWorlds'
MODULE = ('generator_g4_residence', 'test_generator_g5_move', 'rm5_eligibility_witness')
# Die Antwort, die ChatGPTs Welt festlegt (`compare` verlangt confirmed == ['s-new', '2022-06']): der neue Ort seit dem
# 1. Juni 2022, auf der Karte gewählt wie unter „Ändern“.
ANTWORT = ('s-new', '2022-06-01')


def pins(chatgpt: Path, referenz: Path) -> dict:
    return w.pins_pruefen(chatgpt, referenz, MODULE)


def module(chatgpt: Path, referenz: Path) -> dict:
    m = w.module_laden(chatgpt, referenz, MODULE)
    m['umzug'] = m['test_generator_g5_move']
    return m


def schritte(m: dict) -> list:
    """ChatGPTs Schrittnamen mit der Handlung der App."""
    handlung = {'offer': {'action': 'offer'}, 'confirm': {'action': 'confirm', 'city': ANTWORT[0], 'from': ANTWORT[1]},
                'settled': {'action': 'settle'}, 'reanalyze': {'action': 'reanalyze'}, 'restart': {'action': 'restart'}}
    return [dict(handlung[s], step=s) for s in m['umzug'].STEPS]


def welten(m: dict, app: str) -> list:
    return [('g5-umzug', m['umzug'].build(app))]


def eingaben(ziel: Path, m: dict, liste: list) -> Path:
    o = ziel / 'eingabe'
    (o / 'fixtures').mkdir(parents=True)
    faelle = []
    for name, roh in liste:
        fixture = w.sha256(roh)[:16]
        (o / 'fixtures' / (fixture + '.json')).write_bytes(w.nur_eingabe(roh))
        faelle.append({'case': name, 'fixture': fixture, 'fixture_sha256': w.sha256(roh), 'steps': schritte(m)})
    (o / 'manifest.json').write_bytes(w.kanonisch({'schema': 'a148-home-manifest/1', 'clock': w.UHR, 'cases': faelle}))
    return o


def gruende(m: dict, roh: bytes, spur: list) -> list:
    """Welcher Teil abweicht (ChatGPTs `compare` sagt nur PASS/FINDING/UNMEASURED)."""
    welt = json.loads(roh)
    soll_reisen = sorted(sorted(m['umzug'].member_ids(label)) for label, _, _ in m['umzug'].VISITS)
    heim = set(welt['truth']['home_assets'])
    erg = []
    if spur[0].get('offer') != [ANTWORT[0], ANTWORT[1][:7]]:
        erg.append('VORSCHLAG_ANDERS:' + json.dumps(spur[0].get('offer')))
    for i, o in enumerate(spur):
        if o.get('action') != 'settle':
            continue
        reisen = sorted(sorted(r) for r in o.get('trips', []))
        if reisen != soll_reisen:
            erg.append(f'{o["step"]}#{i}:REISEN {len(reisen)} statt 2')
        ist = set(o.get('home_ids', []))
        if ist != heim:
            erg.append(f'{o["step"]}#{i}:ZUHAUSE {len(ist - heim)} zu viel, {len(heim - ist)} fehlen')
        if o.get('effective_from') != [ANTWORT[0], ANTWORT[1][:7]]:
            erg.append(f'{o["step"]}#{i}:GILT_AB ' + json.dumps(o.get('effective_from')))
    return erg


def bewerten(m: dict, liste: list, beob: dict, kopf: str) -> list:
    erg = []
    for name, roh in liste:
        b = beob.get(name)
        if b is None or 'error' in b:
            erg.append({'case': name, 'status': 'UNMEASURED',
                        'unknown': ['KEINE_BEOBACHTUNG' if b is None else 'APP_' + b['error']]})
            continue
        if b.get('fixture_sha256') != w.sha256(roh) or b.get('app_commit') != kopf or b.get('schema') != 'a148-home-trace/1':
            erg.append({'case': name, 'status': 'UNMEASURED', 'unknown': ['BEOBACHTUNG_FALSCH_GEBUNDEN']})
            continue
        spur = b['trace']
        status = m['umzug'].compare(roh, spur, complete=True, context_verified=True)
        erg.append({'case': name, 'status': status, 'gruende': gruende(m, roh, spur), 'vorschlag': spur[0].get('offer'),
                    'reisen': [len(o.get('trips', [])) for o in spur if o.get('action') == 'settle']})
    return erg


def markdown(bericht: dict) -> str:
    z = ['# A148 G5: Umzug, bestätigt, durch die App\n',
         f"App `{bericht['app']['kopf']}` (sauber: {bericht['app']['sauber']}), Swift {bericht['lauf']}.\n"]
    for e in bericht['ergebnisse']:
        z.append(f"- {e['case']}: {e['status']}; Vorschlag {e.get('vorschlag')}; Reisen je Stand {e.get('reisen')}; "
                 f"Abweichungen: {', '.join(e.get('gruende', e.get('unknown', []))) or 'keine'}")
    return '\n'.join(z) + '\n'


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--app', type=Path, required=True)
    a.add_argument('--chatgpt', type=Path, required=True, help='ausgepackt: kampagnen/referenz-v2 @b61339ea')
    a.add_argument('--referenz', type=Path, required=True, help='ausgepackt: kampagnen/linux/referenz-v1 @8c688aa0')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    a.add_argument('--ohne-bau', action='store_true')
    args = a.parse_args(argv)
    args.out = args.out.resolve()   # die App liest die Pfade in ihrem eigenen Ordner (Lauf 2026-12-17-zuhause)
    args.out.mkdir(parents=True)
    pin = pins(args.chatgpt, args.referenz)
    app = w.app_pruefen(args.app)
    if not (args.app / EXPORT_TEST).is_file():
        raise w.Abbruch('App ohne HomeWorldExportTests')
    m = module(args.chatgpt, args.referenz)
    liste = welten(m, app['kopf'])
    ein = eingaben(args.out, m, liste)
    aus, logs = args.out / 'beobachtung', args.out / 'logs'
    logs.mkdir()
    umgebung = dict(os.environ, ALBUMIST_HOMEWORLDS_IN=str(ein), ALBUMIST_HOMEWORLDS_OUT=str(aus),
                    ALBUMIST_HOMEWORLDS_APP_COMMIT=app['kopf'])
    lauf = w.swift(args.app, logs, umgebung, not args.ohne_bau, TEST)
    beob = {name: (json.loads((aus / (name + '.json')).read_bytes()) if (aus / (name + '.json')).is_file() else None)
            for name, _ in liste}
    bericht = {'schema': 'a148-zuhause-app/1', 'data_class': 'synthetic', 'app': app, 'pins': pin, 'uhr': w.UHR, 'lauf': lauf,
               'ergebnisse': bewerten(m, liste, beob, app['kopf'])}
    (args.out / 'bericht.json').write_text(json.dumps(bericht, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    (args.out / 'bericht.md').write_text(markdown(bericht))
    print(markdown(bericht))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except w.Abbruch as fehler:
        print(f'ABBRUCH: {fehler}', file=sys.stderr)
        sys.exit(2)

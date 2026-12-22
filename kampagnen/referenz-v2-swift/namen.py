"""A177: Was bietet die App von sich aus an, wenn ein Album des Nutzers schon so heißt wie ihr Vorschlag?

E30-90 (16) mit E30-92 T3-F1, T3-F2 und T3-F4: Das gleichnamige Album wird nur ergänzt, wenn es schon ein Foto dieser
Reise hält, egal in welchem Ordner; sonst entsteht ein neues Album mit den Tagen im Namen. Den Sollwert rechnet die
unabhängige Referenz (`recommendation`, `compare_recommendation` in `test_generator_g6_user_albums.py`).

`alben.py` kann das nicht zeigen: Dort trifft der Satz die Wahl, und das Album der Welt heißt „Travel“, der Vorschlag der
App nicht. Der Export `AlbumNameOfferTests` liest darum zuerst den Namen, den die App der Reise gibt, tauft das Album der
Welt genau so und fragt die App dann nach ihrer eigenen Empfehlung. Dieser Export liegt nicht im App-Repo, sondern als
`namen-export.patch` hier; er kommt nur in einen Wegwerf-Checkout. Kein Tor, nur ausgedachte Daten.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import alben
import welten as w

EXPORT_TEST = 'Tests/AlbumistEngineTests/AlbumNameOfferTests.swift'
MODI = ('complete', 'partial', 'collision', 'nested', 'empty')   # „large“ hat kein Album mit dem Namen
ENTSCHEIDUNG = re.compile(r'(createNew|extendExisting|keepExisting)\(')


def angebot(beob: dict, titel: str):
    """Die Empfehlung der App in den Worten der Referenz. Der Name der Reise vor ihrem Zeitraum („Rom“ in „Rom, Mai
    2024“) wird zum Namen der Welt. Trägt das neue Album genau den schon vergebenen Namen, bleibt es beim bloßen Namen:
    Der Zeitraum, der im vergebenen Namen steht, unterscheidet nichts."""
    treffer = ENTSCHEIDUNG.match(beob.get('decision', ''))
    vergeben = beob.get('proposal_title')
    if not treffer or not vergeben:
        return None
    if treffer[1] == 'createNew':
        if len(beob['created']) != 1 or beob['filled']:
            return None
        neu, stamm = beob['created'][0], vergeben.split(',')[0]
        if neu.strip().casefold() == vergeben.strip().casefold():
            name = titel
        elif neu.startswith(stamm):
            name = titel + neu[len(stamm):]
        else:
            name = neu
        return {'kind': 'create', 'album': None, 'title': name, 'proposal_title': titel}
    if beob['created'] or any(k != 's-existing' for k in beob['filled']):
        return None
    ziel = re.search(r's-[a-z-]+', beob['decision'][treffer.end():])
    return {'kind': 'extend', 'album': ziel and ziel[0], 'title': titel, 'proposal_title': titel}


def bewerten(m: dict, liste: list, beob: dict, kopf: str) -> list:
    erg = []
    for name, roh, plan in liste:
        b = beob.get(name)
        e = {'case': name, 'soll': m['g6'].recommendation(plan)}
        if b is None or 'error' in b:
            erg.append(dict(e, status='UNMEASURED', grund='KEINE_BEOBACHTUNG' if b is None else 'APP_' + b['error']))
            continue
        if (b.get('schema'), b.get('app_commit'), b.get('fixture_sha256')) != ('a177-name-offer/1', kopf, w.sha256(roh)):
            erg.append(dict(e, status='UNMEASURED', grund='BEOBACHTUNG_FALSCH_GEBUNDEN'))
            continue
        a = angebot(b, m['g6'].TITLE)
        status = m['g6'].compare_recommendation(roh, plan, a, complete=True, context_verified=True)
        erg.append(dict(e, status=status, ist=a, app={k: b[k] for k in ('proposal_title', 'decision', 'match_status', 'created',
                                                                        'filled', 'safe_unseen')}))
    return erg


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--app', type=Path, required=True, help='Wegwerf-Checkout mit namen-export.patch, gebaut')
    a.add_argument('--chatgpt', type=Path, required=True, help='kampagnen/referenz-v2')
    a.add_argument('--referenz', type=Path, required=True, help='kampagnen/referenz-v2/v1')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    args = a.parse_args(argv)
    args.out = args.out.resolve()
    args.out.mkdir(parents=True)
    pin = alben.pins(args.chatgpt, args.referenz)
    app = w.app_pruefen(args.app)
    if not app['sauber'] or not (args.app / EXPORT_TEST).is_file():
        raise w.Abbruch(f'App nicht sauber oder ohne {EXPORT_TEST}: {app}')
    m = alben.module(args.chatgpt, args.referenz)
    liste = [x for x in alben.welten(m, app['kopf']) if x[2]['mode'] in MODI]
    eingabe = alben.eingaben(args.out, m, liste)
    (args.out / 'beobachtung').mkdir()
    umgebung = dict(os.environ, ALBUMIST_NAMEOFFER_IN=str(eingabe), ALBUMIST_NAMEOFFER_OUT=str(args.out / 'beobachtung'),
                    ALBUMIST_NAMEOFFER_APP_COMMIT=app['kopf'])
    start = time.monotonic()
    with (args.out / 'export.log').open('wb') as log:
        rc = subprocess.run(['swift', 'test', '--skip-build', '--filter', 'AlbumNameOfferTests/exportOffers'], cwd=args.app,
                            env=umgebung, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
    beob = w.lesen(args.out / 'beobachtung', [{'case': n} for n, _, _ in liste])
    erg = bewerten(m, liste, beob, app['kopf'])
    bericht = {'schema': 'a177-namen-bericht/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app': app, 'pins': pin,
               'swift': {'rc': rc, 'sekunden': round(time.monotonic() - start, 1)}, 'ergebnisse': erg}
    (args.out / 'bericht.json').write_text(json.dumps(bericht, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    for e in erg:
        print(e['case'], e['status'], e.get('grund') or json.dumps({'soll': e['soll'], 'ist': e['ist'], 'app': e['app']}, ensure_ascii=False))
    return 0 if rc == 0 and all(e['status'] == 'PASS' for e in erg) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except w.Abbruch as fehler:
        print('A177-Namen: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)

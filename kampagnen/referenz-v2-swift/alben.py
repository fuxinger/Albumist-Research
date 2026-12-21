#!/usr/bin/env python3
"""A148 G6 (Teil 12): ChatGPTs Welten mit eigenen Alben und Ordnern des Nutzers durch die echte App.

Für jede der sechs Welten (`test_generator_g6_user_albums.py` @3258ccca: Reise schon von Hand sortiert, Album teilweise
gefüllt, gleicher Name im selben Ordner, gleicher Name in anderem Ordner, leeres Album, Album mit 6.001 Fotos) rechnet die
App über `AlbumWorldExportTests` (App-Repo) die Analyse, die Vorschau mit der Wahl des Nutzers, das Anlegen, eine zweite
Analyse und das Rückgängigmachen; ChatGPTs `compare` urteilt. Dazu nennt der Bericht je Welt, welcher Teil abweicht.
Nur ausgedachte Daten.

Aufruf: python3 -I alben.py --app <App-Checkout> --chatgpt <referenz-v2 @3258ccca> --referenz <referenz-v1 @8c688aa0>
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

EXPORT_TEST = 'Tests/AlbumistEngineTests/AlbumWorldExportTests.swift'
TEST = 'AlbumWorldExportTests/exportAlbumWorlds'
MODULE = ('generator_g4_years', 'test_generator_g6_user_albums', 'rm5_eligibility_witness')
SCHRITTE = ('before', 'preview', 'approved', 'applied', 'reanalyzed', 'undone')


def pins(chatgpt: Path, referenz: Path) -> dict:
    geprueft = w.pins_pruefen(chatgpt, referenz, MODULE)
    if geprueft['test_generator_g6_user_albums.py'] != '9968efb7038a3d155430e31af7a9800345c8f9c7':
        raise w.Abbruch('G6 braucht die Referenz mit E30-91 R8 @3258ccca')
    return geprueft


def module(chatgpt: Path, referenz: Path) -> dict:
    m = w.module_laden(chatgpt, referenz, MODULE)
    m['g6'] = m['test_generator_g6_user_albums']
    return m


def welten(m: dict, app: str) -> list:
    """(Fall, Rohbytes, Plan) je Modus, mit ChatGPTs eigenem Code."""
    return [('g6-' + modus, *m['g6'].build(app, modus)) for modus in m['g6'].MODES]


def auswahl(m: dict, plan: dict) -> dict:
    """Die Wahl des Nutzers, die ChatGPTs Plan festlegt: ins eigene Album (`target_album`) oder ein neues Album mit dem
    Namen der Welt im Zielordner."""
    eigenes = plan['target_album']
    return {'target': sorted(plan['target']), 'kind': 'extend' if eigenes else 'create', 'album': eigenes,
            'title': None if eigenes else m['g6'].TITLE, 'folder': plan['target_folder']}


def eingaben(ziel: Path, m: dict, liste: list) -> Path:
    o = ziel / 'eingabe'
    (o / 'fixtures').mkdir(parents=True)
    faelle = []
    for name, roh, plan in liste:
        ids = list(plan['folders']) + list(plan['albums'])
        if any('_' in k for k in ids):
            raise w.Abbruch(f'{name}: Sammlungs-Kennung mit „_“ (Swift liest Schlüssel in snake_case)')
        fixture = w.sha256(roh)[:16]
        (o / 'fixtures' / (fixture + '.json')).write_bytes(w.nur_eingabe(roh))
        faelle.append({'case': name, 'fixture': fixture, 'fixture_sha256': w.sha256(roh), 'confirmed_home': w.zuhause(roh),
                       'collections': {'folders': plan['folders'], 'albums': plan['albums']},
                       'selection': auswahl(m, plan)})
    (o / 'manifest.json').write_bytes(w.kanonisch({'schema': 'a148-album-manifest/1', 'clock': w.UHR, 'cases': faelle}))
    return o


def inventar(o: dict) -> tuple:
    alben = {k: (v['title'], v['folder'], frozenset(v['members'])) for k, v in o['albums'].items()}
    return alben, {k: tuple(v) for k, v in o['folders'].items()}, frozenset(o['all_ids'])


def gruende(roh: bytes, plan: dict, spur: list) -> list:
    """Welcher Teil abweicht, in Worten des Berichts (ChatGPTs `compare` sagt nur PASS/FINDING/UNMEASURED)."""
    vor, vorschau, ok, angewandt, wieder, zurueck = spur
    basis = inventar(vor)
    erg = []
    if inventar(vorschau) != basis:
        erg.append('VORSCHAU_AENDERT_FOTOS')
    op = vorschau.get('operation') or {}
    ziel, eigenes = set(plan['target']), plan['target_album']
    soll = {k: dict(v, members=sorted(v['members'])) for k, v in plan['albums'].items()}
    if eigenes:
        alt = plan['albums'][eigenes]
        delta = ziel - set(alt['members'])
        if (op.get('kind'), op.get('album')) != ('add' if delta else 'none', eigenes):
            erg.append('FALSCHE_OPERATION')
        if set(op.get('members', [])) != delta:
            erg.append('FALSCHE_FOTOS_IN_VORSCHAU')
        soll[eigenes]['members'] = sorted(set(alt['members']) | delta)
    else:
        if op.get('kind') != 'create' or op.get('album') in plan['albums'] or op.get('folder') != plan['target_folder']:
            erg.append('FALSCHE_OPERATION')
        if set(op.get('members', [])) != ziel:
            erg.append('FALSCHE_FOTOS_IN_VORSCHAU')
        # E30-91 R8 erlaubt einen gleichen Namen nach dem konkreten Hinweis in der Vorschau.
        gleich = [k for k, v in plan['albums'].items()
                  if v['title'] == op.get('title') and v['folder'] == op.get('folder')]
        if gleich and not any(f'titleExistsInFolder(title: "{op["title"]}", existing: {k})'
                              in vorschau['conflicts'] for k in gleich):
            erg.append('GLEICHNAMIG_OHNE_PASSENDEN_HINWEIS')
        soll[op.get('album')] = {'title': op.get('title'), 'folder': op.get('folder'), 'members': sorted(ziel)}
    erwartet = inventar({'albums': soll, 'folders': plan['folders'], 'all_ids': vor['all_ids']})
    if inventar(angewandt) != erwartet:
        erg.append('ANGELEGT_ANDERS_ALS_VORSCHAU')
    if inventar(wieder) != erwartet:
        erg.append('ZWEITE_ANALYSE_AENDERT_FOTOS')
    if wieder.get('repeat_operations'):
        erg.append('ZWEITE_ANALYSE_PLANT_WIEDER')
    if inventar(zurueck) != basis:
        erg.append('RUECKGAENGIG_UNVOLLSTAENDIG')
    if ok.get('operation') != op or ok.get('executed') is not True:
        erg.append('BESTAETIGT_ANDERS_ALS_VORSCHAU')
    return erg


def bewerten(m: dict, liste: list, beob: dict, kopf: str) -> list:
    erg = []
    for name, roh, plan in liste:
        b = beob.get(name)
        eintrag = {'case': name, 'modus': plan['mode'], 'auswahl': auswahl(m, plan)}
        if b is None or 'error' in b:
            erg.append(dict(eintrag, status='UNMEASURED', unknown=['KEINE_BEOBACHTUNG' if b is None else 'APP_' + b['error']]))
            continue
        if b.get('fixture_sha256') != w.sha256(roh) or b.get('app_commit') != kopf or b.get('schema') != 'a148-album-trace/1':
            erg.append(dict(eintrag, status='UNMEASURED', unknown=['BEOBACHTUNG_FALSCH_GEBUNDEN']))
            continue
        spur = b.get('trace')
        if (not isinstance(spur, list) or len(spur) != len(SCHRITTE)
                or any(not isinstance(s, dict) or s.get('step') != step for s, step in zip(spur, SCHRITTE))):
            erg.append(dict(eintrag, status='UNMEASURED', unknown=['SPUR_UNVOLLSTAENDIG']))
            continue
        status = m['g6'].compare(roh, plan, spur, complete=True, context_verified=True)
        if status == 'UNMEASURED':
            erg.append(dict(eintrag, status=status, unknown=['SPUR_NICHT_AUSWERTBAR']))
            continue
        grund = gruende(roh, plan, spur)
        vorschau = spur[1]
        eintrag.update(status=status, gruende=grund, operation=vorschau.get('operation'), konflikte=vorschau.get('conflicts', []),
                       zweite_analyse={'plant': spur[4].get('repeat_operations'), 'abgleich': spur[4].get('match_status')},
                       vorschlag={'art': b.get('proposal_kind'), 'titel': b.get('proposal_title'),
                                  'ordner': b.get('proposal_folder_path')})
        erg.append(eintrag)
    return erg


def markdown(bericht: dict) -> str:
    z = ["# A148 G6: eigene Alben und Ordner des Nutzers durch die App\n",
         f"App `{bericht['app']['kopf']}` (sauber: {bericht['app']['sauber']}), Swift {bericht['lauf']}.\n",
         '| Welt | Wahl | Urteil | Abweichung | Vorschau | Zweite Analyse |', '|---|---|---|---|---|---|']
    for e in bericht['ergebnisse']:
        op = e.get('operation') or {}
        z.append(f"| {e['modus']} | {e['auswahl']['kind']} | {e['status']}{' (' + e['einordnung'] + ')' if e.get('einordnung') else ''}"
                 f" | {', '.join(e.get('gruende', e.get('unknown', []))) or '–'} | {op.get('kind', '–')} {len(op.get('members', []))} Fotos"
                 f"{'; ' + '; '.join(e.get('konflikte', [])) if e.get('konflikte') else ''}"
                 f" | {e.get('zweite_analyse', {}).get('abgleich', '–')}, {len(e.get('zweite_analyse', {}).get('plant') or [])} Schritte |")
    return '\n'.join(z) + '\n'


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--app', type=Path, required=True)
    a.add_argument('--chatgpt', type=Path, required=True, help='ausgepackt: kampagnen/referenz-v2 @3258ccca')
    a.add_argument('--referenz', type=Path, required=True, help='ausgepackt: kampagnen/linux/referenz-v1 @8c688aa0')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    a.add_argument('--ohne-bau', action='store_true')
    args = a.parse_args(argv)
    args.out = args.out.resolve()   # die App liest die Pfade in ihrem eigenen Ordner (Lauf 2026-12-17-zuhause)
    args.out.mkdir(parents=True)
    pin = pins(args.chatgpt, args.referenz)
    app = w.app_pruefen(args.app)
    if not (args.app / EXPORT_TEST).is_file():
        raise w.Abbruch('App ohne AlbumWorldExportTests')
    m = module(args.chatgpt, args.referenz)
    liste = welten(m, app['kopf'])
    ein = eingaben(args.out, m, liste)
    aus, logs = args.out / 'beobachtung', args.out / 'logs'
    logs.mkdir()
    umgebung = dict(os.environ, ALBUMIST_ALBUMWORLDS_IN=str(ein), ALBUMIST_ALBUMWORLDS_OUT=str(aus),
                    ALBUMIST_ALBUMWORLDS_APP_COMMIT=app['kopf'])
    lauf = w.swift(args.app, logs, umgebung, not args.ohne_bau, TEST)
    beob = {name: (json.loads((aus / (name + '.json')).read_bytes()) if (aus / (name + '.json')).is_file() else None)
            for name, _, _ in liste}
    bericht = {'schema': 'a148-alben-app/1', 'data_class': 'synthetic', 'app': app, 'pins': pin, 'uhr': w.UHR, 'lauf': lauf,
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

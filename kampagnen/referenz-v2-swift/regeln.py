#!/usr/bin/env python3
"""A148: ChatGPTs vier Regeln aus Fables Runde 1 und die G3-Welten gegen die ganze App (`WorldExportTests`, App-PR #173).

- Regeln: R-M4b, R-M6, R-M7 und R-M8 in ChatGPTs `properties_r2.py` (@b61339ea, Blob wie in ChatGPTs FORMAT.md @f5db59a),
  geschrieben aus Fuchs' Regeln ohne den App-Code (E30-51). ChatGPT hat sie nur mit Testdoppeln geprüft; hier rechnet die
  echte App.
- Welten: ChatGPTs eigene Regelwelten (`test_properties_r2.fixture`: zwei oder drei Ziele, 0 bis 8 fotofreie Tage
  dazwischen, mit und ohne Heimfoto, benannt und namenlos) und die 18 G3-Welten (`g3/generator_g3_spread.py`, frischer
  Agent 17.12.2026, Sollwerte nur aus Fuchs' Regeln, Bericht `g3/BERICHT.md`).

Wie welten.py: ChatGPTs Dateien gegen ihre Pins, jede Welt mit dem Code ihres Autors gebaut, Swift sieht nur die
Mediathek ohne `truth` und `provenance`. Das Zuhause ist bestätigt (R-M6, R-M7 und G3 setzen es voraus; seit A154 fragt
die App danach). Je saubere Welt (`properties_r2.clean`) rechnet die App zusätzlich:
- R-M4b: alle Zeiten und die Uhr 1, 2, 11 und 23 Stunden später (`shifted_hours`), je ein Lauf mit eigener Uhr;
- R-M8: die sieben Abwandlungen von `properties_r2.variant` (an Äquator und Nullmeridian gespiegelt, um 170° und 95°
  gedreht, erste Reise entfernt, jedes Foto doppelt, an fotofreien Tagen ein Heimfoto).
Bewertet wird mit ChatGPTs `rm4b`, `rm6`, `rm7`, `rm8` und mit `g3.compare`. Den Rahmen (`context`), den sie verlangen,
setzt dieser Harness nur, wo er ihn prüft (`rahmen`); sonst bleibt ein Fall UNMEASURED. Kein Tor, keine Kosten, nur
synthetische Daten. Ergebnis: `bericht.json` und `bericht.md` im neuen Ausgabeordner; Aufruf in WELTEN.md.
"""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import importlib.util
import json
import os
from pathlib import Path
import sys

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import welten as w  # noqa: E402

MODULE = w.MODULE + ('properties_r2', 'test_properties_r2', 'generator_r4_checks')
PINS_R = {'properties_r2.py': '40057f43c193b3852140749a97222cf0737d9990',      # ChatGPT FORMAT.md, @f5db59a
          'test_properties_r2.py': '7896669350d3647dcd1a30482cbf38ccda84ef44'}  # @b61339ea
G3 = HIER / 'g3' / 'generator_g3_spread.py'
STUNDEN = (1, 2, 11, 23)
ARTEN = ('mirror_lat', 'mirror_lon', 'rotate_170', 'rotate_95', 'remove_trip', 'duplicate', 'add_home')
APP_TAGESAUSFLUG = ('Sources/AlbumistCore/Proposals/OrganizationSettings.swift', 'public var includeDayTrips = true')


def uhr(stunden: int) -> str:
    t = datetime.fromisoformat(w.UHR.replace('Z', '+00:00')) + timedelta(hours=stunden)
    return t.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')


def pins(chatgpt: Path, referenz: Path) -> dict:
    erg = w.pins_pruefen(chatgpt, referenz)
    for datei, soll in PINS_R.items():
        ist = w.blob((chatgpt / datei).read_bytes())
        if ist != soll:
            raise w.Abbruch(f'PIN {datei}: {ist} statt {soll}')
        erg[datei] = ist
    erg['g3/generator_g3_spread.py'] = w.blob(G3.read_bytes())
    return erg


def module(chatgpt: Path, referenz: Path) -> dict:
    m = w.module_laden(chatgpt, referenz, MODULE)
    m['contract_policy'] = sys.modules['contract_policy']
    spec = importlib.util.spec_from_file_location('generator_g3_spread', G3)
    m['g3'] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m['g3'])
    return m


# ---------------------------------------------------------------- Welten und Fälle

def regelwelten(m: dict, app: str) -> list:
    """(Name, Familie, Rohbytes, Beiwerk). ChatGPTs Regelwelten in allen Kombinationen, die ihr eigener Code baut."""
    liste = []
    for luecke in (0, 1, 2, 3, 4, 8):
        for heim in (False, True):
            for namenlos in (False, True):
                try:
                    roh = m['test_properties_r2'].fixture(gap=luecke, home_between=heim, unnamed=namenlos)
                    m['reference'].load(roh)
                except Exception:  # noqa: BLE001 - eine Kombination, die ChatGPTs Code nicht baut, fehlt einfach
                    continue
                liste.append((f"rm-luecke{luecke}-{'heim' if heim else 'ohne'}-{'namenlos' if namenlos else 'benannt'}",
                              'RM', roh, {}))
    for v in m['g3'].VARIANTS:
        roh, seite = m['g3'].build(app, v)
        liste.append(('g3-' + v, 'G3', roh, {'seite': seite}))
    return liste


def erste_reise(ref, roh: bytes):
    es = sorted(ref.load(roh)['truth']['episodes'], key=lambda e: (e['start'], e['id']))
    return es[0]['id'] if es else None


def faelle_bauen(m: dict, liste: list) -> tuple:
    """Alle Fälle: je Welt `basis`, je saubere Welt dazu R-M4b und R-M8. Nicht baubare Abwandlungen stehen im Bericht."""
    p, ref = m['properties_r2'], m['reference']
    faelle, nicht_gebaut = [], []
    for name, familie, roh, beiwerk in liste:
        faelle.append(dict(case=f'{name}--basis', welt=name, familie=familie, art='basis', stunden=0, roh=roh))
        if not p.clean(ref.load(roh)):
            continue
        for h in STUNDEN:
            faelle.append(dict(case=f'{name}--plus{h}h', welt=name, familie=familie, art='R-M4b', stunden=h, h=h,
                               roh=p.shifted_hours(roh, h)))
        reise = erste_reise(ref, roh)
        for art in ARTEN:
            episode = reise if art == 'remove_trip' else None
            if art == 'remove_trip' and reise is None:
                continue
            try:
                neu, _ = p.variant(roh, art, episode)
            except Exception as e:  # noqa: BLE001
                nicht_gebaut.append({'welt': name, 'art': art, 'grund': f'{type(e).__name__}: {e}'[:200]})
                continue
            faelle.append(dict(case=f'{name}--{art}', welt=name, familie=familie, art='R-M8', stunden=0, kind=art,
                               episode=episode, roh=neu))
    return faelle, nicht_gebaut


def etc_zone(minuten):
    """Die feste Zone zu einem ganzstündigen Versatz (Etc-Zonen zählen mit umgekehrtem Vorzeichen), sonst None."""
    if type(minuten) is not int or minuten % 60 or not -720 <= minuten <= 840:
        return None
    return 'Etc/GMT' if minuten == 0 else f'Etc/GMT{-minuten // 60:+d}'


def zone_dazu(daten: bytes) -> bytes:
    """Swift bekommt zu jedem Ort die Zone, die der Versatz des Fotos in der Welt festlegt, so wie die Ortssuche des
    iPhones zu einem echten Ort seine Zone nennt. Ohne sie liest die App erfundene Orte auf einer eigenen Uhr (Lauf 1:
    179 von 405 Fällen mit anderen Tagen als die Welt), und kein Vergleich misst dann etwas."""
    d = json.loads(daten)
    for a in d['assets']:
        zone = etc_zone(a.get('offset_minutes'))
        if a.get('location') and zone:
            a['location']['timezone'] = zone
    return w.kanonisch(d)


def eingaben_schreiben(ziel: Path, faelle: list) -> dict:
    """Je Uhr ein Eingabeordner mit Manifest; das Zuhause bestätigt am Ort des ersten bestätigten Heimfotos."""
    ordner = {}
    for h in sorted({f['stunden'] for f in faelle}):
        o = ziel / f'eingabe-plus{h}h'
        (o / 'fixtures').mkdir(parents=True)
        auswahl = [f for f in faelle if f['stunden'] == h]
        for f in auswahl:
            daten = zone_dazu(w.nur_eingabe(f['roh']))
            f['fixture'] = w.sha256(f['roh'])[:16]
            f['fixture_sha256'] = w.sha256(f['roh'])
            f['eingabe_sha256'] = w.sha256(daten)
            f['confirmed_home'] = w.zuhause(f['roh'])
            (o / 'fixtures' / (f['fixture'] + '.json')).write_bytes(daten)
        manifest = {'schema': 'a148-world-manifest/1', 'clock': uhr(h),
                    'cases': [{k: f[k] for k in ('case', 'fixture', 'fixture_sha256', 'confirmed_home')} for f in auswahl]}
        (o / 'manifest.json').write_bytes(w.kanonisch(manifest))
        ordner[h] = o
    return ordner


# ---------------------------------------------------------------- Beobachtung und Rahmen

def ort(art: str) -> bool:
    return art == 'frequentPlace' or art.startswith('placeCollection')


def kern(beob: dict, roh: bytes, kopf: str) -> dict:
    """ChatGPTs `a148-core-observation/1` aus der Beobachtung der App; leere Gruppen gibt es dort nicht."""
    props = beob['proposals']
    return {'schema': 'a148-core-observation/1', 'data_class': 'synthetic', 'app_commit': kopf,
            'fixture_sha256': w.sha256(roh), 'core_trips': [t for t in beob['core_trips'] if t],
            'home_ids': beob['home_ids'],
            'place_proposals': [p['members'] for p in props if ort(p['kind']) and p['members']],
            'trip_proposals': [p['members'] for p in props if p['kind'] == 'trip' and p['members']]}


def zuordnung(ref, roh: bytes, beiwerk: dict) -> dict:
    """Wer wo fotografiert hat, für ChatGPTs `verify_travel`: aus dem G3-Beiwerk, sonst eine Person und ein Ort je
    Koordinate (ChatGPTs Regelwelten haben nur den Besitzer)."""
    seite = beiwerk.get('seite')
    if seite is not None:
        return {e['id']: {'actor': e['actor'], 'place': 's-p-' + e['place']} for e in seite['events']}   # wie g3
    orte = {}
    erg = {}
    for a in ref.load(roh)['assets']:
        schluessel = (a['location']['lat'], a['location']['lon']) if a['location'] else None
        orte.setdefault(schluessel, 's-ort%d' % len(orte))
        erg[a['id']] = {'actor': 's-besitzer', 'place': orte[schluessel]}
    return erg


def machbar(m: dict, roh: bytes, beiwerk: dict) -> bool:
    try:
        return m['generator_r4_checks'].verify_travel(roh, zuordnung(m['reference'], roh, beiwerk))['status'] == 'PASS'
    except Exception:  # noqa: BLE001 - nicht prüfbar heißt nicht belegt
        return False


def einzeln(d: dict) -> bool:
    """Jedes Foto eine eigene Aufnahme (E30-58 R2: eine Serie zählt einmal): keine Untertypen, kein Paar mit gleicher
    Zeit und gleichem Ort."""
    schluessel = [(a['captured_at'], json.dumps(a['location'], sort_keys=True)) for a in d['assets']]
    return all(not a['subtypes'] for a in d['assets']) and len(set(schluessel)) == len(schluessel)


def stabil(ref, d: dict, art: str) -> bool:
    """Ob eine R-M8-Abwandlung keine Grenze aus Fuchs' Regeln überschreitet. Doppelt: jede Reise hat schon 5 Fotos
    (E30-58 R2). Heimfoto dazu oder Reise weg: keine zwei Reisen höchstens drei fotofreie Tage auseinander (E30-69) und
    kein Ziel zweimal (E30-50). Spiegeln und Drehen ändern keinen Abstand."""
    es = sorted(d['truth']['episodes'], key=lambda e: (e['start'], e['id']))
    if art == 'duplicate':
        return all(len(e['members']) >= 5 for e in es)
    if art in ('add_home', 'remove_trip'):
        luecken = [(ref.day(b['start']) - ref.day(a['end'])).days - 1 for a, b in zip(es, es[1:])]
        ziele = [(e['destination']['lat'], e['destination']['lon']) for e in es]
        nah = any(ref.km({'lat': a[0], 'lon': a[1]}, {'lat': b[0], 'lon': b[1]}) <= 5.01
                  for i, a in enumerate(ziele) for b in ziele[i + 1:])
        return all(x > 3 for x in luecken) and not nah
    return True


def rahmen(m: dict, fall: dict, probleme: list, beiwerk: dict) -> dict:
    """Alles, was ChatGPTs Funktionen als belegt verlangen, je Fall einzeln geprüft."""
    d = m['reference'].load(fall['roh'])
    sauber = not probleme
    return {'sauber': sauber, 'tage': 'TAGE' not in probleme, 'namen': 'ORTSNAMEN' not in probleme,
            'einzeln': einzeln(d), 'machbar': machbar(m, fall['roh'], beiwerk)}


# ---------------------------------------------------------------- Bewertung

def r_m7_einordnen(ref, roh: bytes, beob: dict) -> dict:
    """Woran ein R-M7-Fund liegt, aus der Welt und der Beobachtung: je Reise der App die Episoden, je Paar folgender
    Episoden die fotofreien Tage, ob das Ziel dasselbe ist (bis 5 km) und ob ein Heimfoto dazwischen liegt. Ein Ziel
    ohne Namen, dem die App einen Namen gibt (Titel nicht „Unbekannter Aufnahmeort“), hat ihn von der Offline-Karte: Dann
    gilt Fuchs' Regel für Orte ohne Namen auf der Offline-Karte (E30-69, Frage 1) dort nicht, und der Fall misst nichts."""
    d = ref.load(roh)
    es = sorted(d['truth']['episodes'], key=lambda e: (e['start'], e['id']))
    zu = {k: e['id'] for e in es for k in e['members']}
    heim = {a['id']: ref.timestamp(a['captured_at']) for a in d['assets'] if a['id'] in set(d['truth']['home_assets'])}
    zeit = {a['id']: ref.timestamp(a['captured_at']) for a in d['assets']}
    paare = []
    for a, b in zip(es, es[1:]):
        lo, hi = max(zeit[k] for k in a['members']), min(zeit[k] for k in b['members'])
        paare.append({'von': a['id'], 'nach': b['id'], 'fotofreie_tage': (ref.day(b['start']) - ref.day(a['end'])).days - 1,
                      'gleiches_ziel': ref.km(a['destination'], b['destination']) <= 5.01,
                      'heimfoto_dazwischen': any(lo < t < hi for t in heim.values())})
    namenlos = {k for e in es if e['destination']['city'] is None for k in e['members']}
    benannt = sorted({p['title'] for p in beob['proposals'] if set(p['members']) & namenlos
                      and not p['title'].startswith('Unbekannt')})
    reisen = [sorted({zu.get(k, 'heim') for k in p['members']}) for p in beob['proposals'] if p['kind'] == 'trip']
    getrennt = [x for x in paare if not any(x['von'] in r and x['nach'] in r for r in reisen)]
    zusammen = [x for x in paare if any(x['von'] in r and x['nach'] in r for r in reisen)]
    if benannt:
        art = 'ORT_AUF_OFFLINE_KARTE_BENANNT'
    elif any(not x['gleiches_ziel'] and not x['heimfoto_dazwischen'] and x['fotofreie_tage'] <= 3 for x in getrennt):
        art = 'E30_69_ZWEI_ZIELE_GETRENNT'
    elif any(x['gleiches_ziel'] and x['fotofreie_tage'] > 3 for x in zusammen):
        art = 'GLEICHES_ZIEL_UEBER_DREI_TAGE_ZUSAMMEN'
    else:
        art = 'ANDERS'
    return {'art': art, 'app_reisen': reisen, 'paare': paare, 'offline_namen': benannt}


def bewerten(m: dict, faelle: list, beob: dict, kopf: str, beiwerke: dict, tagesausflug: bool) -> dict:
    p, ref = m['properties_r2'], m['reference']
    je_fall, rahmen_je = {}, {}
    for f in faelle:
        b = beob.get(f['case'])
        probleme, info = w.kontext(ref, f, b, f['roh'], kopf, uhr(f['stunden']))
        je_fall[f['case']] = {'probleme': probleme, 'info': info}
        if b is not None and not [x for x in probleme if x.startswith('FALSCH_')]:
            f['kern'] = kern(b, f['roh'], kopf)
        rahmen_je[f['case']] = rahmen(m, f, probleme, beiwerke.get(f['welt'], {}))
    basis = {f['welt']: f for f in faelle if f['art'] == 'basis'}
    erg = []

    def eintrag(regel, f, v, extra=None):
        erg.append(dict({'regel': regel, 'welt': f['welt'], 'familie': f['familie'], 'case': f['case'],
                         'status': v['status'], 'findings': v.get('findings', []), 'unknown': v.get('unknown', [])},
                        **(extra or {})))

    for f in faelle:
        r, a = rahmen_je[f['case']], basis[f['welt']]
        ra = rahmen_je[a['case']]
        if 'kern' not in f or 'kern' not in a:
            grund = ['KEINE_BEOBACHTUNG' if beob.get(f['case']) is None else 'BEOBACHTUNG_FALSCH_GEBUNDEN']
            for regel in (('R-M6', 'R-M7') if f['art'] == 'basis' else (f['art'],)):
                eintrag(regel, f, {'status': 'UNMEASURED', 'unknown': grund})
            continue
        if f['art'] == 'basis':
            heim = {'truth_independent': True, 'classification_complete': r['sauber']}
            eintrag('R-M6', f, p.rm6(f['roh'], f['kern'], app=kopf, context=heim))
            genau = {'truth_independent': True, 'independent_shots': r['einzeln'], 'travel_feasible': r['machbar'],
                     'home_evidence_complete': True, 'proposal_scope_complete': r['sauber']}
            v = p.rm7(f['roh'], f['kern'], app=kopf, context=genau)
            extra = None
            if v['status'] == 'FINDING':
                extra = {'einordnung': r_m7_einordnen(ref, f['roh'], beob[f['case']])}
                if extra['einordnung']['art'] == 'ORT_AUF_OFFLINE_KARTE_BENANNT':
                    # ChatGPTs Fund bleibt im Bericht sichtbar, zählt aber nicht: Die Welt prüft „namenlos“, die App kennt den Ort.
                    extra['chatgpt_findings'] = v['findings']
                    v = {'status': 'UNMEASURED', 'findings': [], 'unknown': ['ORT_AUF_OFFLINE_KARTE_BENANNT']}
            eintrag('R-M7', f, v, extra)
        elif f['art'] == 'R-M4b':
            uhrzeit = {'clock_shifted': True, 'offsets_controlled': r['tage'] and ra['tage'] and r['sauber'] and ra['sauber'],
                       'history_free': True}
            eintrag('R-M4b', f, p.rm4b(a['roh'], f['roh'], a['kern'], f['kern'], f['h'], app=kopf, context=uhrzeit),
                    {'stunden': f['h']})
        else:
            wandel = {'history_free': True,
                      'geocoder_and_offsets_controlled': r['sauber'] and ra['sauber'],
                      'thresholds_stable': stabil(ref, ref.load(a['roh']), f['kind']),
                      'travel_feasible': r['machbar'] and ra['machbar']}
            eintrag('R-M8', f, p.rm8(a['roh'], f['roh'], a['kern'], f['kern'], f['kind'], app=kopf, context=wandel,
                                     episode=f['episode']), {'art': f['kind']})
    for welt, a in basis.items():
        if a['familie'] != 'G3':
            continue
        b = beob.get(a['case'])
        seite = beiwerke[welt]['seite']
        if b is None or 'kern' not in a:
            eintrag('G3', a, {'status': 'UNMEASURED', 'unknown': ['KEINE_BEOBACHTUNG']})
            continue
        props = b['proposals']
        reisen = [q['members'] for q in props if q['kind'] == 'trip' and q['members']]
        staedte = [q['members'] for q in props if q['kind'].startswith('placeCollection') and 'locality' in q['kind']
                   and q['members']]
        laender = [{'country': q['folder_path'][1], 'members': q['members']} for q in props
                   if q['kind'] == 'trip' and q['members'] and len(q['folder_path']) == 2 and q['folder_path'][0] == 'Reisen']
        # Den Länderordner benennt die App nach den Koordinaten (offline), nicht nach dem Namen der Ortssuche. Die G3-Länder
        # sind erfunden und liegen auf echten Koordinaten: Ein Ordner wie „Spanien“ lässt sich dann nicht prüfen.
        namen = {x['location']['country'] for x in m['reference'].load(a['roh'])['assets'] if x['location']}
        land_aus_koordinaten = any(x['country'] not in namen for x in laender)
        belegt = rahmen_je[a['case']]['sauber'] and a['confirmed_home'] is not None and tagesausflug
        v = m['g3'].compare(a['roh'], seite, reisen, context_verified=belegt, complete=rahmen_je[a['case']]['sauber'],
                            city_groups=staedte, country_folders=None if land_aus_koordinaten else laender)
        if land_aus_koordinaten:
            v = dict(v, unknown=sorted(set(v['unknown']) | {'LAENDERORDNER_AUS_KOORDINATEN'}))
        eintrag('G3', a, v, {'optional': sum(len(q['optional_members']) for q in props if q['kind'] == 'trip')})
    return {'faelle': je_fall, 'rahmen': rahmen_je, 'ergebnisse': erg}


def zusammenfassen(erg: list) -> dict:
    z = {}
    for e in erg:
        r = z.setdefault(e['regel'], {'status': Counter(), 'findings': Counter(), 'unknown': Counter()})
        r['status'][e['status']] += 1
        r['findings'].update(e['findings'])
        r['unknown'].update(e['unknown'])
    return {k: {kk: dict(vv) for kk, vv in v.items()} for k, v in sorted(z.items())}


def markdown(bericht: dict) -> str:
    z = ["# A148: ChatGPTs Regeln R-M4b, R-M6, R-M7, R-M8 und die G3-Welten gegen die App\n",
         f"App `{bericht['app']['kopf']}` (sauber: {bericht['app']['sauber']}), Swift-Läufe "
         + ', '.join(f"+{h} h: rc {x['export']['rc']}, {x['export']['sekunden']} s" for h, x in sorted(
             bericht['laeufe'].items(), key=lambda kv: int(kv[0]))) + '.',
         f"{bericht['welten']} Welten, {bericht['faelle']} Fälle; Rahmenprobleme in {bericht['faelle_mit_problemen']} "
         f"Fällen ({json.dumps(bericht['probleme'], ensure_ascii=False)}). Tagesausflüge ab Werk an: "
         f"{bericht['tagesausflug_ab_werk']}.\n", '| Regel | Status | Funde | Unbekannt |', '|---|---|---|---|']
    for regel, r in bericht['zusammenfassung'].items():
        z.append(f"| {regel} | {json.dumps(r['status'], ensure_ascii=False)} | "
                 f"{json.dumps(r['findings'], ensure_ascii=False)} | {json.dumps(r['unknown'], ensure_ascii=False)} |")
    z += ['', '## Funde', '']
    for e in bericht['ergebnisse']:
        if e['status'] == 'FINDING':
            extra = ''.join(f", {k} {e[k]}" for k in ('stunden', 'art') if k in e)
            if 'einordnung' in e:
                x = e['einordnung']
                extra += f"; {x['art']}, App-Reisen {x['app_reisen']}, Paare " + '; '.join(
                    f"{p['von']}→{p['nach']} {p['fotofreie_tage']} Tage frei, gleiches Ziel {p['gleiches_ziel']}, "
                    f"Heimfoto dazwischen {p['heimfoto_dazwischen']}" for p in x['paare'])
            z.append(f"- {e['regel']} `{e['case']}`{extra}: {', '.join(e['findings'])}")
    if bericht['nicht_gebaut']:
        z += ['', '## Nicht gebaute Abwandlungen', '']
        z += [f"- `{x['welt']}` {x['art']}: {x['grund']}" for x in bericht['nicht_gebaut']]
    return '\n'.join(z) + '\n'


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    a.add_argument('--app', type=Path, required=True)
    a.add_argument('--chatgpt', type=Path, required=True, help='ausgepackt: kampagnen/referenz-v2 @b61339ea')
    a.add_argument('--referenz', type=Path, required=True, help='ausgepackt: kampagnen/linux/referenz-v1 @8c688aa0')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    a.add_argument('--ohne-bau', action='store_true')
    a.add_argument('--teile', type=int, default=4)
    args = a.parse_args(argv)
    args.out = args.out.resolve()   # die App liest die Pfade in ihrem eigenen Ordner (Lauf 2026-12-17-zuhause)
    args.out.mkdir(parents=True)
    pin = pins(args.chatgpt, args.referenz)
    app = w.app_pruefen(args.app)
    if not app['export_test']:
        raise w.Abbruch('App ohne WorldExportTests')
    pfad, zeile = APP_TAGESAUSFLUG
    tagesausflug = zeile in (args.app / pfad).read_text()
    m = module(args.chatgpt, args.referenz)
    liste = regelwelten(m, app['kopf'])
    beiwerke = {name: beiwerk for name, _, _, beiwerk in liste}
    faelle, nicht_gebaut = faelle_bauen(m, liste)
    ordner = eingaben_schreiben(args.out, faelle)
    laeufe, beob = {}, {}
    (args.out / 'logs').mkdir()
    for i, (h, ein) in enumerate(sorted(ordner.items())):
        aus = args.out / f'beobachtung-plus{h}h'
        umgebung = dict(os.environ, ALBUMIST_WORLDS_IN=str(ein), ALBUMIST_WORLDS_OUT=str(aus),
                        ALBUMIST_WORLDS_APP_COMMIT=app['kopf'], ALBUMIST_WORLDS_SHARDS=str(args.teile),
                        SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=str(args.teile))
        logs = args.out / 'logs' / f'plus{h}h'
        logs.mkdir()
        laeufe[str(h)] = w.swift(args.app, logs, umgebung, i == 0 and not args.ohne_bau)
        beob.update(w.lesen(aus, [f for f in faelle if f['stunden'] == h]))
    bewertung = bewerten(m, faelle, beob, app['kopf'], beiwerke, tagesausflug)
    probleme = Counter(x for v in bewertung['faelle'].values() for x in v['probleme'])
    bericht = {'schema': 'a148-regeln-app/1', 'data_class': 'synthetic', 'app': app, 'pins': pin, 'uhr': w.UHR,
               'tagesausflug_ab_werk': tagesausflug, 'laeufe': laeufe, 'welten': len(liste), 'faelle': len(faelle),
               'faelle_mit_problemen': sum(1 for v in bewertung['faelle'].values() if v['probleme']),
               'probleme': dict(probleme), 'nicht_gebaut': nicht_gebaut,
               'zusammenfassung': zusammenfassen(bewertung['ergebnisse']), 'ergebnisse': bewertung['ergebnisse'],
               'je_fall': bewertung['faelle'], 'rahmen': bewertung['rahmen']}
    (args.out / 'bericht.json').write_text(json.dumps(bericht, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    (args.out / 'bericht.md').write_text(markdown(bericht))
    print(markdown(bericht))
    return 0


if __name__ == '__main__':
    sys.exit(main())

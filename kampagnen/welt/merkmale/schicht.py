#!/usr/bin/env python3
"""A287: check and read the layer „Merkmale“ (form: FORM.md).

    python schicht.py pruefen DATEI.json …        one line per fault, exit code 1 if there is any
    python schicht.py fuer LAENGE BREITE LAND ORDNER    what holds at this place
    schicht.lesen(ordner) -> entries; schicht.fuer(entries, lon, lat, land) -> {art: [entries, best first]}"""
import json
import math
import re
import sys
from pathlib import Path

DATEIEN = ('merkmale-mess.json', 'merkmale-karte.json', 'merkmale-wissen.json')
STUFEN = ('viertel', 'ort', 'region', 'land')
ARTEN = set('''wand.farbe wand.stoff dach.farbe dach.stoff dach.form fenster.laeden fenster.rahmen tuer.farbe balkon dach.aufsatz
bau.windmuehle bau.wassermuehle bau.leuchtturm bau.minarett bau.kirchturm bau.kapelle bau.pagode bau.stupa bau.schrein bau.torii bau.trullo bau.speicher bau.pfahlhaus bau.jurte
bau.strandhuette bau.scheune bau.stadtmauer bau.ruine
strasse.telefonzelle strasse.briefkasten strasse.kiosk strasse.laterne strasse.brunnen strasse.markt strasse.belag strasse.sonnenschirm strasse.wandbild strasse.wegkreuz
verkehr.taxi verkehr.bus verkehr.strassenbahn verkehr.dreirad verkehr.minibus verkehr.roller verkehr.fahrrad verkehr.kutsche verkehr.seilbahn
wasser.boot wasser.hausboot wasser.faehre wasser.gracht wasser.steg wasser.fischernetz
land.pflanze land.allee land.feld land.hecke land.trockenmauer land.terrasse land.boden land.tier licht.farbe licht.laterne licht.schrift'''.split())
JE = {'haeuser', 'km_strasse', 'km_ufer', 'km2', 'haus', 'feldflaeche', 'verkehr', 'gesamt'}
ANTEIL = {'haeuser', 'feldflaeche', 'verkehr'}
WO = {'wand', 'dach', 'gehweg', 'fahrbahn', 'platz', 'wasser', 'steg', 'strand', 'feldrand', 'hang', 'hof', 'feld'}
KLASSEN = {'fast_alle': .9, 'die_meisten': .7, 'viele': .4, 'einige': .15, 'wenige': .05}
FARBE_VON = {'gemessen', 'norm', 'geschaetzt'}
STOFFE = {'wand.stoff': {'putz', 'backstein', 'naturstein', 'lehm', 'holz', 'fachwerk', 'fliesen', 'glas', 'beton', 'wellblech'},
          'dach.stoff': {'ziegel', 'schiefer', 'holz', 'stroh', 'blech', 'stein', 'flach_hell', 'flach_grau', 'gruen'}}
FORMEN = {'dach.form': {'flach', 'sattel', 'steil', 'walm', 'mansarde', 'pagode', 'kuppel', 'zwiebel', 'tonne', 'kegel', 'treppengiebel'}}
UNFREI = re.compile(r'\b(NC|ND|SA|noncommercial|sharealike)\b', re.I)


def fehler(e):
    """Faults of one entry, as sentences."""
    f = []

    def soll(gut, text):
        if not gut:
            f.append(text)
    soll(isinstance(e.get('id'), str) and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)+', e['id'] or ''), 'id: lower case with dashes')
    g = e.get('gebiet') or {}
    soll(g.get('stufe') in STUFEN, f'gebiet.stufe: {g.get("stufe")}')
    soll(re.fullmatch('[A-Z]{2}', g.get('land') or ''), 'gebiet.land: two capital letters')
    k, u = g.get('kreis'), g.get('umriss')
    if g.get('stufe') in ('region', 'ort', 'viertel'):
        soll(g.get('name'), 'gebiet.name missing')
        soll(k or u, 'gebiet: kreis or umriss needed')
    soll(not g.get('wikidata') or re.fullmatch(r'Q\d+', g['wikidata']), 'gebiet.wikidata')
    soll(not k or (len(k) == 3 and -180 <= k[0] <= 180 and -85 <= k[1] <= 85 and 30 <= k[2] <= 800_000), 'gebiet.kreis: [lon, lat, m]')
    soll(not u or (len(u) >= 3 and all(len(p) == 2 and -180 <= p[0] <= 180 and -85 <= p[1] <= 85 for p in u)), 'gebiet.umriss')
    a = e.get('art') or ''
    soll(a in ARTEN or re.fullmatch(r'neu\.[a-z_]+', a), f'art: {a}')
    w = e.get('werte') or []
    soll(w, 'werte missing')
    for x in w:
        soll(any(x.get(q) for q in ('farbe', 'stoff', 'form')), 'werte: farbe, stoff or form needed')
        soll(not x.get('farbe') or re.fullmatch('#[0-9A-Fa-f]{6}', x['farbe']), f'farbe: {x.get("farbe")}')
        soll(not x.get('farbe') or x.get('farbe_von') in FARBE_VON, 'farbe_von: gemessen, norm or geschaetzt')
        soll(isinstance(x.get('anteil'), (int, float)) and 0 < x['anteil'] <= 1, 'anteil: above 0 up to 1')
        soll(not x.get('stoff') or a not in STOFFE or x['stoff'] in STOFFE[a], f'stoff: {x.get("stoff")}')
        soll(not x.get('form') or a not in FORMEN or x['form'] in FORMEN[a], f'form: {x.get("form")}')
    soll(sum(x.get('anteil') or 0 for x in w) <= 1.001, 'werte: anteile above 1')
    m = e.get('menge') or {}
    soll(m.get('je') in JE, f'menge.je: {m.get("je")}')
    soll(not m.get('wo') or m['wo'] in WO, f'menge.wo: {m.get("wo")}')
    z = m.get('zahl')
    soll(z is not None or m.get('klasse') in KLASSEN, 'menge: zahl or klasse needed')
    soll(m.get('klasse') is None or m['klasse'] in KLASSEN, f'menge.klasse: {m.get("klasse")}')
    soll(z is None or (isinstance(z, (int, float)) and z > 0 and (m.get('je') not in ANTEIL or z <= 1)), f'menge.zahl: {z}')
    t = (e.get('wann') or {}).get('monate')
    soll(not t or all(isinstance(q, int) and 1 <= q <= 12 for q in t), 'wann.monate: 1 to 12')
    soll(e.get('sicher') in (1, 2, 3), 'sicher: 1, 2 or 3')
    b = e.get('beleg') or []
    soll(b, 'beleg missing')
    for q in b:
        soll(q.get('quelle') and q.get('gelesen') and q.get('lizenz'), 'beleg: quelle, gelesen, lizenz')
        soll(re.fullmatch(r'\d{4}-\d\d-\d\d', q.get('gelesen') or ''), 'beleg.gelesen: 2026-12-30')
        soll(str(q.get('adresse') or '').startswith('https://') or e.get('sicher') != 3, 'beleg.adresse: https://…')
        soll(not UNFREI.search(q.get('lizenz') or ''), f'licence not free: {q.get("lizenz")}')
        soll('ODbL' not in (q.get('lizenz') or '') or e.get('sicher') == 2, 'ODbL only with sicher 2 (own file)')
    soll(e.get('satz'), 'satz missing')
    return f


def pruefen(datei):
    e = json.loads(Path(datei).read_text())['eintraege']
    f = [(x.get('id'), t) for x in e for t in fehler(x)]
    da = set()
    for x in e:
        if x.get('id') in da:
            f.append((x['id'], 'id twice'))
        da.add(x.get('id'))
    nur = {'merkmale-karte.json': 2, 'merkmale-wissen.json': 3, 'merkmale-mess.json': 1}.get(Path(datei).name)
    f += [(x.get('id'), f'sicher {x.get("sicher")} does not belong into this file') for x in e if nur and x.get('sicher') != nur]
    return len(e), f


def lesen(ordner):
    return [e for n in DATEIEN if (p := Path(ordner) / n).exists() for e in json.loads(p.read_text())['eintraege']]


def meter(a, b, c, d):
    m = math.radians((b + d) / 2)
    return math.hypot((((a - c) + 180) % 360 - 180) * 111_320 * math.cos(m), (b - d) * 110_574)


def drin(g, lon, lat, land):
    """Does this place lie in the area? A country counts by its code, everything else by circle or outline."""
    if g.get('umriss'):
        u, innen = g['umriss'], False
        for (a, b), (c, d) in zip(u, u[1:] + u[:1]):
            if (b > lat) != (d > lat) and lon < (c - a) * (lat - b) / (d - b) + a:
                innen = not innen
        return innen
    if g.get('kreis'):
        return meter(g['kreis'][0], g['kreis'][1], lon, lat) <= g['kreis'][2]
    return g.get('land') == land


def fuer(eintraege, lon, lat, land, monat=None):
    aus = {}
    for e in eintraege:
        m = (e.get('wann') or {}).get('monate')
        if drin(e['gebiet'], lon, lat, land) and not (m and monat and monat not in m):
            aus.setdefault(e['art'], []).append(e)
    return {a: sorted(v, key=lambda e: (STUFEN.index(e['gebiet']['stufe']), e['sicher'], (e['gebiet'].get('kreis') or [0, 0, 0])[2])) for a, v in aus.items()}


if __name__ == '__main__':
    if sys.argv[1] == 'pruefen':
        schlecht = 0
        for d in sys.argv[2:]:
            n, f = pruefen(d)
            schlecht += len(f)
            print(d, n, 'entries,', len(f), 'faults')
            for i, t in f:
                print('  ', i, '|', t)
        sys.exit(1 if schlecht else 0)
    lon, lat, land, o = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
    for a, v in sorted(fuer(lesen(o), lon, lat, land).items()):
        print(a, [(e['id'], e['sicher']) for e in v])

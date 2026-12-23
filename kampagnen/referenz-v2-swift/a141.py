#!/usr/bin/env python3
"""A148 B3 (Fable-Testplan): ChatGPTs realistischer Generator A141 r3 durch die ganze App (`WorldExportTests`).

Unabhängiger Harness. ChatGPTs Generator (`kampagnen/generator-v2`, r3: zehn Nutzertypen, ein Jahr, Serien, Videos,
Live Photos, Bildschirmfotos, fehlende Orte, Zeitzonen bis UTC+14, bis 60.000 Medien) erzeugt jede Mediathek mit
seinem eigenen Code; der Harness prüft vorher dessen Pins und die 20 Beispiel-Prüfsummen von ChatGPT. Swift bekommt
nur, was ein iPhone zeigt: die Mediathek ohne `truth` und `provenance`, die Serien-Kennungen der Fotos
(`a141-burst-observations/1`, wie `PHAsset.burstIdentifier`) und je Ort die Zeitzone, die die Ortsabfrage online nennt.
Verglichen wird mit ChatGPTs Wahrheit (`a141-truth/4`) nach Fuchs' Regeln:

- R2 (E30-58): eine Reise mit mindestens 5 eigenständigen Aufnahmen mit Ort (Serie einmal) ist ein eigener
  Reisevorschlag mit allen ihren Fotos mit Ort, ohne Heimfoto; darunter keiner. Wo es auf Live Photos oder Videos
  ankäme, ist die Regel offen (UNBESTIMMT). Beide Serien-Lesarten von ChatGPT: folgt die App nur der zweiten, ist das
  UNBESTIMMT, kein Fund.
- E30-50: drei kurze Reisen (1–3 Tage) an denselben Ort binnen eines Jahres kommen ins Ortsalbum, ohne eigene Reise.
- E30-58 R1, E30-53: vier getrennte Aufenthalte an einem Ziel mit zusammen mindestens 10 Aufnahmen bekommen die Frage
  „Bist du hier öfter?“, weniger als vier keine.
- E30-69 (2): zwei Reisen ohne Heimfoto dazwischen und höchstens drei Tage ohne Foto dürfen eine sein; mit Heimfoto
  dazwischen nicht; längere Lücken ohne Heimfoto sind offen.
- Kein Heimfoto in einer Reise; kein Reisefoto „zu Hause“; das Zuhause liegt am Wohnort (nur Nutzertypen mit einem
  Wohnort; zwei Wohnorte brauchen Antworten, die dieser Export nicht gibt: dort nur beschrieben).

Jede Mediathek läuft ohne Antwort (`auto`); mit einem Wohnort auch mit bestätigtem Zuhause (`zuhause`, wie nach
„Stimmt“ auf die Zuhause-Frage). Kein Tor, keine Kosten, nur synthetische Daten. Aufruf: A141.md.
"""
import argparse
from collections import Counter, defaultdict
import copy
from datetime import date, datetime, timedelta, timezone
import importlib
import json
import os
from pathlib import Path
import sys
import time
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import welten  # noqa: E402  (Hilfen: Hash, Swift-Lauf, Lesen, Entfernung)
from welten import Abbruch, blob, kanonisch, sha256  # noqa: E402

UHR = '2026-12-17T00:00:00Z'
PINS = {'generator_r3.py': 'cbb121e105af86a01978f18e8d9b037d8c2708c3',
        'plan_r3.py': 'fbc9e80e26c6bb24e11f988255e75dfc741cdafe',
        'example_hashes_r3.json': 'a9c593de144bd079c53a059b9ae7a0f238dcbbc9'}
SPEC = '4f32339ec7d3a34d9cf645af496dc149411125c3'
# Die Zeitzone, die eine Ortsabfrage online für ChatGPTs Orte nennt (Uhr-Regime des Generators, Land).
ZONEN = {('EU', 'de'): 'Europe/Berlin', ('EU', 'it'): 'Europe/Rome', ('EU', 'fr'): 'Europe/Paris',
         ('EU', 'at'): 'Europe/Vienna', ('NY', 'us'): 'America/New_York', ('SYD', 'au'): 'Australia/Sydney',
         ('JST', 'jp'): 'Asia/Tokyo', ('HST', 'us'): 'Pacific/Honolulu', ('KIR', 'ki'): 'Pacific/Kiritimati'}
EINWOHNER = ('semester', 'move')  # zwei Wohnorte im Jahr


def generator_laden(ordner: Path):
    pins = {}
    for datei, pin in PINS.items():
        ist = blob((ordner / datei).read_bytes())
        if ist != pin:
            raise Abbruch(f'PIN {datei}: {ist} statt {pin}')
        pins[datei] = ist
    for name in ('generator_r3', 'plan_r3'):
        alt = sys.modules.get(name)
        if alt is not None and Path(getattr(alt, '__file__', '')).resolve().parent != ordner.resolve():
            del sys.modules[name]
    sys.path.insert(0, str(ordner))
    importlib.invalidate_caches()
    g = importlib.import_module('generator_r3')
    beispiele = json.loads((ordner / 'example_hashes_r3.json').read_bytes())
    if beispiele['spec_pin'] != SPEC:
        raise Abbruch('Spec-Pin der Beispiele')
    return g, pins, {e['seed']: e for e in beispiele['examples']}


def zone(g, ort: dict) -> str:
    p = int(ort['city'][len('s-p'):])
    return ZONEN[(g.PLACES[p][3], g.PLACES[p][2])]


def zonen_pruefen(g) -> int:
    """Jede Zone nennt an jedem Tag 2024 mittags dieselbe Uhr wie der Generator (`clock`)."""
    tage = 0
    for p in range(len(g.PLACES)):
        z = ZoneInfo(zone(g, {'city': f's-p{p}'}))
        for d in range(g.N):
            tag = g.BASE + timedelta(days=d)
            mittag = datetime(tag.year, tag.month, tag.day, 12, tzinfo=timezone.utc)
            if mittag.astimezone(z).utcoffset() != timedelta(minutes=g.clock(p, tag)):
                raise Abbruch(f'Zone {z} weicht am {tag} vom Generator ab')
            tage += 1
    return tage


def erzeugen(g, beispiele: dict, seed: int):
    library, truth = g.generate(seed, SPEC)
    roh, wahr, serien = g.canonical(library), g.canonical(truth), g.canonical(g.observations(library, truth))
    soll = beispiele.get(seed)
    if soll and (sha256(roh), sha256(wahr), sha256(serien)) != (soll['library_sha256'], soll['truth_sha256'],
                                                                 soll['observations_sha256']):
        raise Abbruch(f'Seed {seed} weicht von ChatGPTs Beispiel ab')
    return library, truth, roh, serien


def eingabe(g, library: dict) -> bytes:
    """Was Swift sehen darf: die Mediathek ohne `truth` und `provenance`, jeder Ort mit der Zone der Ortsabfrage."""
    d = copy.deepcopy({k: v for k, v in library.items() if k not in ('truth', 'provenance')})
    for a in d['assets']:
        if a['location'] is not None:
            a['location']['timezone'] = zone(g, a['location'])
    return kanonisch(d)


def wohnort(g, truth: dict):
    orte = {iv['place'] for iv in truth['home_intervals']}
    if len(orte) != 1:
        return None
    ort = g.loc(orte.pop())
    return dict(ort, timezone=zone(g, ort))


def schreiben(g, beispiele: dict, seeds, ziel: Path, modi=('auto', 'zuhause')):
    (ziel / 'fixtures').mkdir(parents=True)
    faelle, welten_ = [], {}
    for seed in seeds:
        library, truth, roh, serien = erzeugen(g, beispiele, seed)
        stamm = sha256(roh)[:16]
        daten = eingabe(g, library)
        (ziel / 'fixtures' / (stamm + '.json')).write_bytes(daten)
        (ziel / 'fixtures' / (stamm + '.bursts.json')).write_bytes(serien)
        welten_[seed] = (library, truth)
        heim = wohnort(g, truth)
        for modus in modi:
            if modus == 'zuhause' and heim is None:
                continue
            faelle.append({'case': f'a141-{seed}-{modus}', 'fixture': stamm, 'fixture_sha256': sha256(roh),
                           'confirmed_home': heim if modus == 'zuhause' else None, 'bursts': stamm + '.bursts',
                           'bursts_sha256': sha256(serien), 'seed': seed, 'modus': modus, 'persona': truth['persona'],
                           'eingabe_sha256': sha256(daten), 'medien': len(library['assets'])})
    manifest = {'schema': 'a148-world-manifest/1', 'clock': UHR,
                'cases': [{k: f[k] for k in ('case', 'fixture', 'fixture_sha256', 'confirmed_home', 'bursts',
                                             'bursts_sha256')} for f in faelle]}
    (ziel / 'manifest.json').write_bytes(kanonisch(manifest))
    return faelle, welten_


def zeitpunkt(text: str) -> datetime:
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def tag_vor_ort(g, a: dict):
    """Der Tag auf der Uhr des Ortes, wie ein iPhone mit Ortsabfrage ihn zeigt (Zonenregeln, nicht ChatGPTs feste
    Tageswechsel der Sommerzeit um Mitternacht)."""
    if a['captured_at'] is None or a['location'] is None:
        return None
    return zeitpunkt(a['captured_at']).astimezone(ZoneInfo(zone(g, a['location']))).date().isoformat()


def kontext(g, fall: dict, beob, library: dict, kopf: str):
    """Was stimmen muss, damit ein Vergleich etwas misst. Jede verletzte Bedingung steht im Bericht."""
    if beob is None:
        return ['KEINE_BEOBACHTUNG'], {}
    probleme = ['FALSCH_' + k.upper() for k, soll in (
        ('schema', 'a148-world-observation/1'), ('app_commit', kopf), ('case', fall['case']),
        ('fixture_sha256', fall['fixture_sha256']), ('evaluation_clock', UHR), ('bursts_sha256', fall['bursts_sha256']))
        if beob.get(k) != soll]
    lauf = beob['run']
    if lauf['paused_because'] is not None:
        probleme.append('PAUSIERT')
    if lauf['places_pending_online']:
        probleme.append('ORTE_OFFEN')
    if set(beob['all_ids']) != {a['id'] for a in library['assets']}:
        probleme.append('INVENTAR')
    if (fall['modus'] == 'zuhause') != (beob['home']['mode'] == 'confirmed'):
        probleme.append('ZUHAUSE_MODUS')
    zellen = defaultdict(list)
    for a in library['assets']:
        if a['location']:
            zellen[(round(a['location']['lat'], 1), round(a['location']['lon'], 1))].append(a['location'])
    falsch = 0
    for frage in beob['lookups']:
        nah = [o for dl in (-0.1, 0, 0.1) for dn in (-0.1, 0, 0.1)
               for o in zellen.get((round(frage['lat'] + dl, 1), round(frage['lon'] + dn, 1)), [])]
        naechster = min(nah, key=lambda o: welten.km(o, frage)) if nah else None
        bekannt = naechster is not None and welten.km(naechster, frage) <= 1.0
        if frage['known'] != bekannt or (bekannt and frage['city'] != naechster['city']):
            falsch += 1
    if falsch:
        probleme.append('ORTSNAMEN')
    tage = beob['local_days']
    anders = sorted(a['id'] for a in library['assets'] if tag_vor_ort(g, a) is not None
                    and tage.get(a['id']) != tag_vor_ort(g, a))
    if anders:
        probleme.append('TAGE')
    ohne_ort = [a for a in library['assets'] if a['location'] is None and a['captured_at'] is not None]
    ohne_ort_anders = sum(1 for a in ohne_ort if tage.get(a['id']) != (
        zeitpunkt(a['captured_at']) + timedelta(minutes=a['offset_minutes'])).date().isoformat())
    return probleme, {'tage_anders': len(anders), 'tage_beispiele': anders[:5], 'ortsnamen_falsch': falsch,
                      'abfragen': len(beob['lookups']), 'ohne_ort': len(ohne_ort), 'ohne_ort_tag_anders': ohne_ort_anders}


class Welt:
    """ChatGPTs Wahrheit einer Mediathek, so aufbereitet, wie die Regeln sie brauchen."""

    def __init__(self, library: dict, truth: dict):
        self.assets = {a['id']: a for a in library['assets']}
        self.heim = set(library['truth']['home_assets'])
        self.persona = truth['persona']
        self.ein_wohnort = len({iv['place'] for iv in truth['home_intervals']}) == 1
        self.wohnort = truth['home_intervals'][0]['place']
        self.reisen = {e['id']: e for e in truth['episodes']}
        self.reihe = [e['id'] for e in truth['episodes']]
        self.soll = {x['episode']: x for x in truth['expected']}
        self.pendeln = {k for ev in truth['events'] if ev['context'] == 'commute' for k in ev['members']}
        self.tage_mit_foto = {ev['day'] for ev in truth['events']}
        self.mit_ort = {k for k, a in self.assets.items() if a['location'] is not None}
        self.zeit = {k: zeitpunkt(a['captured_at']) for k, a in self.assets.items() if a['captured_at']}
        # Nur mit Ort zeigt ein Foto der App, dass man zu Hause war (E30-69 (2)); ein Bildschirmfoto ohne Ort tut es nicht
        # (Dauertest 23.12.2026, Seed 5459).
        self.heim_zeiten = sorted(self.zeit[k] for k in self.heim & self.mit_ort if k in self.zeit)
        self.ort = {i: e['destination']['city'] for i, e in self.reisen.items()}

    def mitglieder(self, i: str) -> set:
        return set(self.reisen[i]['members'])

    def videos(self, i: str) -> int:
        return sum(1 for k in self.reisen[i]['members'] if self.assets[k]['kind'] == 'video'
                   and self.assets[k]['location'] and self.assets[k]['captured_at']
                   and not self.assets[k]['ignored'] and not self.assets[k]['excluded'])

    def paar(self, i: str, j: str) -> str:
        """Darf die App die Reisen i und j zusammenlegen (E30-69 (2))? ERLAUBT, VERBOTEN oder OFFEN."""
        a, b = sorted((i, j), key=self.reihe.index)
        ende = max(self.zeit[k] for k in self.mitglieder(a) if k in self.zeit)
        start = min(self.zeit[k] for k in self.mitglieder(b) if k in self.zeit)
        if any(ende < t < start for t in self.heim_zeiten):
            return 'VERBOTEN'
        von = date.fromisoformat(self.reisen[a]['end'])
        bis = date.fromisoformat(self.reisen[b]['start'])
        leer = sum(1 for n in range(1, (bis - von).days)
                   if (von + timedelta(days=n)).isoformat() not in self.tage_mit_foto)
        return 'ERLAUBT' if leer <= 3 else 'OFFEN'


def vorschlaege(beob: dict):
    reisen = [set(p['members']) for p in beob['proposals'] if p['kind'] == 'trip']
    orte = [set(p['members']) for p in beob['proposals'] if p['kind'].startswith('placeCollection(')]
    return reisen, orte, [set(p['members']) for p in beob['proposals']], [set(q['members']) for q in beob['questions']]


def eigene(w: Welt, i: str, reisen: list) -> list:
    """Reisevorschläge, deren Fotos mit Ort nur aus der Reise i stammen."""
    m = w.mitglieder(i)
    return [r for r in reisen if r & m and (r & w.mit_ort) <= m]


def reise(w: Welt, i: str, entscheidung: str, reisen: list, folge: bool):
    """Urteil über eine Reise nach einer Lesart: (Status, Art, Einzelheiten)."""
    x, sauber = w.soll[i], set(w.soll[i]['required_clean_members'])
    if entscheidung == 'own_trip':
        treffer = [r for r in reisen if r & sauber]
        if not treffer:
            return 'FINDING', 'REISE_FEHLT', {'fotos': len(sauber)}
        if len(treffer) > 1:
            return 'FINDING', 'REISE_GETEILT', {'teile': len(treffer)}
        fehlen = sauber - treffer[0]
        if fehlen:
            return 'FINDING', 'REISE_UNVOLLSTAENDIG', {'fehlen': len(fehlen), 'von': len(sauber)}
        andere = [j for j in w.reihe if j != i and treffer[0] & w.mitglieder(j)]
        urteile = {j: w.paar(i, j) for j in andere}
        if 'VERBOTEN' in urteile.values():
            return 'FINDING', 'REISEN_VERMISCHT', {'mit': sorted(j for j, u in urteile.items() if u == 'VERBOTEN')}
        if 'OFFEN' in urteile.values():
            return 'UNBESTIMMT', 'LUECKE_OHNE_HEIMFOTO', {'mit': sorted(urteile)}
        return 'PASS', 'REISE', {'zusammen_mit': sorted(urteile)} if urteile else {}
    if entscheidung == 'no_own_trip':
        if x['possible_with_live'] + w.videos(i) >= 5:
            return 'UNBESTIMMT', 'VIDEO_REGEL', {'videos': w.videos(i)}
        if eigene(w, i, reisen):
            return 'FINDING', 'EIGENE_REISE_ZU_KLEIN', {'aufnahmen': x['independent_gps']}
        return 'PASS', 'KEINE_EIGENE_REISE', {}
    if entscheidung == 'live_eligibility_unresolved':
        return 'UNBESTIMMT', 'LIVE_REGEL', {}
    raise ValueError(entscheidung)


# E30-58, R2: ein eigenes Reisealbum ab so vielen Aufnahmen mit Ort.
REISE_AB = 5


def weniger_ankuenfte(w: Welt, i: str, reisen: list):
    """R1 (E30-58) fragt ab vier getrennten Aufenthalten am selben Ort binnen eines Jahres. Legt die App zwei Aufenthalte
    am selben Ort in eine Reise, ohne dass ein Foto zu Hause dazwischen liegt (`Welt.paar` ERLAUBT nach E30-69 (2) oder
    OFFEN bei mehr als drei Tagen ohne Foto), sind es für sie einer: Niemand kann an den Fotos zwei Aufenthalte erkennen.
    Bleiben dann keine vier binnen eines Jahres, ist die fehlende Frage unbestimmt. Gibt den Grund zurück, sonst None
    (die Frage fehlt wirklich, auch wenn ein Foto zu Hause die zwei Aufenthalte trennt)."""
    gleich = am_selben_ort(w, i)
    gruppen = zusammengelegt(w, gleich, reisen)
    if len(gruppen) == len(gleich):
        return None
    starts = sorted(date.fromisoformat(w.reisen[g[0]]['start']) for g in gruppen)
    if any((starts[n + 3] - starts[n]).days <= 365 for n in range(len(starts) - 3)):
        return None
    return (f'{len(gleich)} Aufenthalte, {len(gleich) - len(gruppen)} davon ohne Foto zu Hause mit dem vorigen in einer '
            f'Reise: {len(gruppen)} Ankünfte')



def am_selben_ort(w: Welt, i: str) -> list:
    """Alle Aufenthalte am Ort von i mit eigenen Fotos, eigene Reisen und Routine-Besuche zusammen: Die App kann auch eine
    Reise und einen Routine-Besuch zu einem Aufenthalt machen (Dauertest 22.12.2026, Seed 2355)."""
    return [j for j in w.reihe if w.ort[j] == w.ort[i] and w.soll[j]['required_clean_members']
            and w.soll[j]['decision'].startswith(('own_trip', 'routine_city'))]


def zusammengelegt(w: Welt, gleich: list, reisen: list) -> list:
    """Die Aufenthalte `gleich` (ein Ort, in Reihenfolge) in Gruppen, wie die App sie sieht: Legt sie zwei aufeinander
    folgende in eine Reise, ohne dass ein Foto zu Hause dazwischen liegt (`Welt.paar` nicht VERBOTEN), sind sie eine."""
    gruppen = []
    for j in gleich:
        if gruppen:
            k = gruppen[-1][-1]
            a, b = set(w.soll[k]['required_clean_members']), set(w.soll[j]['required_clean_members'])
            if any(r & a and r & b for r in reisen) and w.paar(k, j) != 'VERBOTEN':
                gruppen[-1].append(j)
                continue
        gruppen.append([j])
    return gruppen


def ganze_reise(w: Welt, gruppe: list, reisen: list) -> list:
    """`gruppe` (Aufenthalte an einem Ort) samt den Aufenthalten davor und danach, die die App mit ihr in eine Reise legt,
    solange kein Foto zu Hause dazwischen liegt (`Welt.paar` nicht VERBOTEN), in Reihenfolge."""
    eigen = lambda j: set(w.soll[j]['required_clean_members'])  # noqa: E731
    mit = [r for r in reisen if any(r & eigen(j) for j in gruppe)]
    kette = [j for j in w.reihe if j in gruppe or any(r & eigen(j) for r in mit)]
    von, bis = kette.index(gruppe[0]), kette.index(gruppe[-1])
    while von > 0 and w.paar(kette[von - 1], kette[von]) != 'VERBOTEN':
        von -= 1
    while bis < len(kette) - 1 and w.paar(kette[bis], kette[bis + 1]) != 'VERBOTEN':
        bis += 1
    return kette[von:bis + 1]


def weniger_kurze_besuche(w: Welt, i: str, reisen: list):
    """E30-50: drei kurze Reisen (bis drei Tage) an einen Ort, die binnen eines Jahres beginnen, sind Routine-Besuche;
    für sie steht das Ortsalbum. Legt die App zwei Routine-Aufenthalte am selben Ort in eine Reise, ohne dass ein Foto
    zu Hause dazwischen liegt, ist das für sie ein Aufenthalt, der länger als drei Tage sein kann. Ein Besuch mit
    weniger als fünf Aufnahmen ist für sie keine Reise (E30-58, R2) und zählt darum nicht als kurzer Besuch (Fuchs
    22.12.2026, E30-110; Befund Z378, Seed 1719). Geht der Besuch ohne ein Foto zu Hause aus einer Reise anderswohin hervor
    oder in eine über (Rom bis 24. Juni, Paris am 26. und 27.), ist er ein Teil von ihr, und die ganze Reise zählt
    (Dauertest-Lauf 51279711610, Seed 4635). Bleiben ohne diese drei keine drei kurzen binnen eines Jahres, sind die
    Besuche dieses Ortes für die App keine Routine, und eine Reise für einen von ihnen ist unbestimmt. Gibt den Grund
    zurück, sonst None."""
    gleich = am_selben_ort(w, i)
    gruppen = zusammengelegt(w, gleich, reisen)
    winzig = [g for g in gruppen if sum(len(w.soll[j]['required_clean_members']) for j in g) < REISE_AB]
    ganz = [ganze_reise(w, g, reisen) for g in gruppen]
    weiter = sum(1 for g, r in zip(gruppen, ganz) if not set(r) <= set(g))
    if len(gruppen) == len(gleich) and not winzig and not weiter:
        return None

    def tage(g):
        return (date.fromisoformat(w.reisen[g[-1]]['end']) - date.fromisoformat(w.reisen[g[0]]['start'])).days + 1
    kurz = sorted(date.fromisoformat(w.reisen[g[0]]['start']) for g, r in zip(gruppen, ganz) if tage(r) <= 3 and g not in winzig)
    if any((kurz[n + 2] - kurz[n]).days <= 366 for n in range(len(kurz) - 2)):
        return None
    return (f'{len(gleich)} Aufenthalte, {len(gleich) - len(gruppen)} davon ohne Foto zu Hause mit dem vorigen in '
            f'einer Reise, {weiter} in einer Reise mit einem anderen Ort, {len(winzig)} mit weniger als {REISE_AB} '
            f'Aufnahmen: {len(kurz)} kurze Besuche')

def pruefen(w: Welt, beob: dict, modus: str) -> list:
    """Alle Prüfungen eines Falls: Liste von (Art, Reise oder Ort, Status, Einzelheiten)."""
    reisen, orte, alle, fragen = vorschlaege(beob)
    heim_app = set(beob['home_ids'])
    erg = []
    folge = False
    if modus == 'auto' and w.ein_wohnort:
        erkannt = beob['home']['detected']
        # Ein Heimfoto mit Ort, fest gewählt (früher irgendeines aus der Menge: ohne Ort blieb der Vergleich aus).
        heimorte = sorted(w.heim & w.mit_ort)
        ziel = {k: w.assets[heimorte[0]]['location'][k] for k in ('lat', 'lon')} if heimorte else None
        if erkannt is None:
            erg.append(('ZUHAUSE', '-', 'FINDING', {'erkannt': None}))
            folge = True
        elif ziel is not None and welten.km(erkannt, ziel) > 5:
            urlaub = sorted({w.ort[i] for i, e in w.reisen.items()
                             if welten.km(erkannt, e['destination']) <= 5})
            erg.append(('ZUHAUSE', '-', 'FINDING', {'erkannt_km': round(welten.km(erkannt, ziel)), 'urlaubsort': urlaub}))
            folge = True
        else:
            erg.append(('ZUHAUSE', '-', 'PASS', {}))
    for i in w.reihe:
        x = w.soll[i]
        sauber = set(x['required_clean_members'])
        if not sauber:
            continue
        d, alt = x['decision'], x['alternative_grouped_capture']['decision']
        if d.startswith('routine_city'):
            if d == 'routine_city_threshold_unresolved':
                erg.append(('ROUTINE', i, 'UNBESTIMMT', {'grund': 'unter 10 Aufnahmen zusammen'}))
                continue
            im_ort = any(o & sauber for o in orte)
            eigen = eigene(w, i, reisen)
            if eigen and not im_ort:
                art = 'ROUTINE_ALS_REISE'
            elif not any(v & sauber for v in alle):
                art = 'ROUTINE_VERLOREN'
            elif not im_ort:
                art = 'ROUTINE_OHNE_ORTSALBUM'
            elif eigen:
                art = 'ROUTINE_AUCH_ALS_REISE'
            else:
                art = None
            # Verlorene Fotos sind immer ein Fund; sonst kann das Zusammenlegen ohne Foto zu Hause die Routine aufheben.
            # Ohne Antworten hält die App den zweiten Wohnort für eine lange Reise; ein Besuch darin ist dann kein eigener
            # (Dauertest 22.12.2026, Seed 2484), wie bei den Reisen unten.
            grund = None
            if art not in (None, 'ROUTINE_VERLOREN'):
                grund = weniger_kurze_besuche(w, i, reisen) if w.ein_wohnort else 'zwei Wohnorte ohne Antworten'
            if art is None:
                erg.append(('ROUTINE', i, 'PASS', {}))
            elif grund:
                erg.append(('ROUTINE', i, 'UNBESTIMMT', {'grund': grund, 'statt': art}))
            else:
                erg.append(('ROUTINE', i, 'FINDING', {'art': art}))
        else:
            status, art, info = reise(w, i, d, reisen, folge)
            if status != 'PASS' and alt != d and not alt.startswith('routine'):
                status2, art2, _ = reise(w, i, alt, reisen, folge)
                if status2 == 'PASS':
                    status, art, info = 'UNBESTIMMT', 'ANDERE_LESART', {'statt': art}
            if status == 'FINDING' and folge:
                info = dict(info, folge='ZUHAUSE')
            if status == 'FINDING' and not w.ein_wohnort:
                status, info = 'UNBESTIMMT', dict(info, grund='zwei Wohnorte ohne Antworten')
            erg.append((art if status != 'PASS' else ('REISE' if d == 'own_trip' else art), i, status, info))
        if d == 'own_trip' and w.ein_wohnort:
            zuhause = sauber & heim_app
            if zuhause:
                erg.append(('REISEFOTO_ZUHAUSE', i, 'FINDING', dict({'fotos': len(zuhause)}, **(
                    {'folge': 'ZUHAUSE'} if folge else {}))))
        q = x['question']
        gefragt = any(f & sauber for f in fragen)
        if not w.ein_wohnort and q != 'unspecified':
            erg.append(('FRAGE', i, 'UNBESTIMMT', {'grund': 'zwei Wohnorte ohne Antworten'}))
        elif q == 'required':
            grund = None if gefragt else weniger_ankuenfte(w, i, reisen)
            if gefragt:
                erg.append(('FRAGE', i, 'PASS', {}))
            elif grund:
                erg.append(('FRAGE', i, 'UNBESTIMMT', {'grund': grund, 'statt': 'FRAGE_FEHLT'}))
            else:
                erg.append(('FRAGE', i, 'FINDING', {'art': 'FRAGE_FEHLT'}))
        elif q == 'not_required':
            andere = [j for j in w.reihe if j != i and w.soll[j]['question'] != 'not_required']
            fremd = any(f & sauber and not any(f & set(w.soll[j]['required_clean_members']) for j in andere)
                        for f in fragen)
            erg.append(('FRAGE', i, 'FINDING' if fremd else 'PASS', {'art': 'FRAGE_UNERWARTET'} if fremd else {}))
    heim_in_reise = sum(len(r & w.heim) for r in reisen)
    status = 'PASS' if not heim_in_reise else ('FINDING' if w.ein_wohnort else 'UNBESTIMMT')
    erg.append(('HEIMFOTO_IN_REISE', '-', status, {'fotos': heim_in_reise} if heim_in_reise else {}))
    pendel = sum(len(r & w.pendeln) for r in reisen)
    if w.pendeln:
        erg.append(('PENDELN', '-', 'UNBESTIMMT' if pendel else 'PASS', {'fotos_in_reisen': pendel} if pendel else {}))
    return erg


def auswerten(g, faelle: list, welten_: dict, beob: dict, kopf: str) -> list:
    zeilen = []
    for f in faelle:
        library, truth = welten_[f['seed']]
        b = beob.get(f['case'])
        probleme, info = kontext(g, f, b, library, kopf)
        zeile = {k: f[k] for k in ('case', 'seed', 'modus', 'persona', 'medien')}
        zeile.update(kontext=probleme, kontext_info=info)
        if probleme:
            zeile.update(urteil='UNMEASURED', pruefungen=[])
        else:
            p = pruefen(Welt(library, truth), b, f['modus'])
            zeile.update(urteil='FINDING' if any(s == 'FINDING' for _, _, s, _ in p) else 'PASS',
                         pruefungen=[list(x) for x in p if x[2] != 'PASS'],
                         gezaehlt=dict(Counter(f'{a} {s}' for a, _, s, _ in p)),
                         vorschlaege=dict(Counter(v['kind'] for v in b['proposals'])), fragen=len(b['questions']))
        zeilen.append(zeile)
    return zeilen


def zusammenfassen(zeilen: list) -> dict:
    gezaehlt = Counter()
    for z in zeilen:
        gezaehlt.update(z.get('gezaehlt', {}))
    funde = Counter((p[0] if p[0] not in ('ROUTINE', 'FRAGE') else p[3].get('art', p[0])) + (
        ' (Folge Zuhause)' if p[3].get('folge') else '') for z in zeilen for p in z['pruefungen'] if p[2] == 'FINDING')
    beispiele = defaultdict(list)
    for z in zeilen:
        for p in z['pruefungen']:
            if p[2] == 'FINDING' and len(beispiele[p[0]]) < 8:
                beispiele[p[0]].append([z['case'], p[1], p[3]])
    return {'faelle': dict(Counter(f"{z['persona']} {z['modus']} {z['urteil']}" for z in zeilen)),
            'urteile': dict(Counter(z['urteil'] for z in zeilen)),
            'pruefungen': dict(sorted(gezaehlt.items())), 'funde': dict(sorted(funde.items())),
            'kontext': dict(Counter(p for z in zeilen for p in z['kontext'])),
            'beispiele': dict(beispiele)}


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument('--app', type=Path, required=True, help='sauberer Checkout der App mit Serien in WorldExportTests')
    a.add_argument('--generator', type=Path, required=True, help='kampagnen/generator-v2 auf ChatGPTs r3-Zweig')
    a.add_argument('--seeds', required=True, help='erster-letzter, etwa 0-99')
    a.add_argument('--out', type=Path, required=True, help='neuer Ausgabeordner')
    a.add_argument('--ohne-bau', action='store_true', help='Tests sind schon gebaut')
    a.add_argument('--teile', type=int, default=1, help='Fälle in so vielen Teilen parallel rechnen')
    a.add_argument('--modi', default='auto,zuhause')
    args = a.parse_args(argv)
    erster, letzter = (int(x) for x in args.seeds.split('-'))
    args.out = args.out.resolve()   # die App liest die Pfade in ihrem eigenen Ordner (Lauf 2026-12-17-zuhause)
    args.out.mkdir(parents=True)
    g, pins, beispiele = generator_laden(args.generator)
    zonentage = zonen_pruefen(g)
    for seed in (0, 10):
        erzeugen(g, beispiele, seed)
    app = welten.app_pruefen(args.app)
    if not app['sauber'] or not app['export_test']:
        raise Abbruch(f'App nicht sauber oder ohne {welten.EXPORT_TEST}: {app}')
    start = time.monotonic()
    faelle, welten_ = schreiben(g, beispiele, range(erster, letzter + 1), args.out / 'eingabe',
                                tuple(args.modi.split(',')))
    erzeugt = round(time.monotonic() - start, 1)
    umgebung = dict(os.environ, ALBUMIST_WORLDS_IN=str(args.out / 'eingabe'),
                    ALBUMIST_WORLDS_OUT=str(args.out / 'beobachtung'), ALBUMIST_WORLDS_APP_COMMIT=app['kopf'],
                    ALBUMIST_WORLDS_SHARDS=str(args.teile), SWT_EXPERIMENTAL_MAXIMUM_PARALLELIZATION_WIDTH=str(args.teile))
    (args.out / 'logs').mkdir()
    lauf = welten.swift(args.app, args.out / 'logs', umgebung, not args.ohne_bau)
    for f in faelle:
        if sha256((args.out / 'eingabe' / 'fixtures' / (f['fixture'] + '.json')).read_bytes()) != f['eingabe_sha256']:
            raise Abbruch('Eingabe während des Laufs verändert')
    if welten.app_pruefen(args.app)['kopf'] != app['kopf']:
        raise Abbruch('App während des Laufs verändert')
    beob = welten.lesen(args.out / 'beobachtung', faelle) if (args.out / 'beobachtung').is_dir() else {}
    zeilen = auswerten(g, faelle, welten_, beob, app['kopf'])
    bericht = {'schema': 'a148-a141-bericht/1', 'data_class': 'synthetic', 'not_a_gate': True, 'app_commit': app['kopf'],
               'pins': pins, 'spec_pin': SPEC, 'zonen_tage_geprueft': zonentage, 'seeds': [erster, letzter],
               'swift': lauf, 'erzeugen_sekunden': erzeugt, 'uhr': UHR, 'faelle': len(faelle),
               'medien': sum(f['medien'] for f in faelle if f['modus'] == 'auto'),
               'erzeugt': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'zusammenfassung': zusammenfassen(zeilen), 'zeilen': zeilen}
    (args.out / 'bericht.json').write_bytes(kanonisch(bericht))
    print(json.dumps({k: bericht['zusammenfassung'][k] for k in ('urteile', 'funde', 'kontext')}, ensure_ascii=False,
                     sort_keys=True))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Abbruch as e:
        print('ABBRUCH:', e, file=sys.stderr)
        sys.exit(2)

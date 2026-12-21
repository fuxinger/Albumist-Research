"""G3 (A148 Fable gap): places spread out instead of one point per stay.

Controlled synthetic worlds: everyday life around home (work 22/55 km, outings
at 29/31 km around the 30-km detection limit named by Fable, day trips 80 and
148 km), trips with several places (round trip over two countries, airport on
the way out and back, day trip from the holiday place), border trips, long
trips (14/21 days), photo-free days inside a trip (1-4) and home photos of
another person during the trip (shared library / sent pictures).

Expectations are authored per variant from Fuchs' rules (docs/DECISIONS.md and
the Fable report A148 r1), never from App code or App output. Cases the rules
do not decide stay 'unknown' and name an open question for Fuchs.
check_world() verifies independently that every authored claim meets the
literal condition of the rule it cites; verify() adds the strict rebuild.
The v1 truth only carries what v1 can state without overclaiming; the sidecar
carries the full physical assignment (actor, place, country, stay).
"""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha1, sha256
from math import asin, atan2, cos, degrees, inf, radians, sin
from pathlib import Path
import rm5_eligibility_witness as base
import reference as ref
from contract_policy import minimum_hours
from generator_r4_checks import verify_travel

SCHEMA = 'a148-g3-spread/1'
OWNER, PARTNER = 's-owner', 's-partner'
EARTH_KM = 6371.0088  # same radius as reference.km
# Test-design distance bands from home (km), NOT product thresholds. 'edge-30km'
# brackets the 30-km detection limit that Fable names (G3); no decision of Fuchs
# fixes it. 300 km is DECISIONS.md line 67 ("weit von zu Hause").
BANDS = ((1.0, 'home'), (25.0, 'near'), (35.0, 'edge-30km'), (300.0, 'region'), (inf, 'far'))
OFFSETS = {'s-land1': 60, 's-land2': 60, 's-land3': 120, 's-land4': 0}
# name, country, anchor place, km from anchor, bearing (degrees)
PLACE_SPEC = (
    ('home', 's-land1', None, 0.0, 0),
    ('work22', 's-land1', 'home', 22.0, 300), ('work55', 's-land1', 'home', 55.0, 200),
    ('edge29', 's-land1', 'home', 29.0, 80), ('edge31', 's-land1', 'home', 31.0, 80),
    ('day80', 's-land1', 'home', 80.0, 20), ('day148', 's-land1', 'home', 148.0, 140),
    ('airport1', 's-land1', 'home', 24.0, 45),
    ('far1', 's-land2', 'home', 700.0, 190), ('airport2', 's-land2', 'far1', 18.0, 270),
    ('stop-a', 's-land2', 'home', 650.0, 210), ('stop-b', 's-land2', 'stop-a', 160.0, 240),
    ('stop-c', 's-land3', 'stop-b', 180.0, 200),
    ('resort', 's-land2', 'home', 900.0, 170), ('excursion', 's-land2', 'resort', 110.0, 100),
    ('lake-a', 's-land2', 'home', 400.0, 250), ('lake-b', 's-land3', 'lake-a', 14.0, 300),
    ('far2', 's-land4', 'home', 1500.0, 230), ('far3', 's-land2', 'home', 1100.0, 150),
)
RULES = {
    'E30-50': 'docs/DECISIONS.md Z. 167 (E30-50): drei kurze Reisen (1-3 Tage) an denselben Ort (5 km) binnen '
              '365 Tagen machen ihn zum Routine-Ziel, Fotos ins Ortsalbum; seltenere kurze Reisen bleiben eigene Reisen',
    'E30-52/53': 'docs/DECISIONS.md Z. 169/170 (E30-52, E30-53): Urlaube sind Reisen, nie still ausblenden',
    'E30-58-R2': 'docs/DECISIONS.md Z. 175 (E30-58 R2): eigenes Reisealbum ab 5 eigenstaendigen Aufnahmen mit Ort',
    'E30-69-2': 'docs/DECISIONS.md Z. 186 (E30-69 (2)): zwei weit entfernte Ziele bleiben eine Reise, solange '
                'hoechstens drei Tage ohne Foto dazwischen liegen und nichts zeigt, dass man zu Hause war',
    'D67': 'docs/DECISIONS.md Z. 67 (P1-14): Heimfotos beenden eine Reise nur, wenn Hin- und Rueckweg moeglich '
           'waren; ein ganzer Tag nur mit Heimfotos zwischen zwei Reisetagen zeigt eine Nacht zu Hause (dritte Pruefung)',
    'E30-23': 'docs/DECISIONS.md Z. 141 (E30-23): das Land wird Ordner der Reise-Alben; ein Staedte-Album nur bei '
              'mehreren Besuchen (Fuchs 2.12.2026 17:43), nie fuer den Wohnort',
    'E30-74': 'docs/DECISIONS.md Z. 191 (E30-74): Zuhause-Frage nach der ersten Analyse; bestaetigtes Zuhause; '
              'dazu Fable F3 (regel-luecken-r1.md Z. 60-63): kein Alltagsfoto von zu Hause in einer Reise',
    'E30-76': 'docs/DECISIONS.md Z. 193 (E30-76): ferne Fotos bei gleichzeitigen Heimfotos bleiben ein '
              'Reise-Vorschlag mit Rueckfrage "Warst du dabei?"; wann die Frage kommt, legt A156 fest (offen)',
}
QUESTIONS = {
    'Q1-RADIUS': 'Ab welcher Entfernung von zu Hause ist ein Ausflug oder Tagesausflug eine eigene Reise? '
                 'Die Welten haben 29, 31, 80 und 148 km; die 30 km stehen nur im App-Code, nicht in einer Entscheidung.',
    'Q2-COUNTRY': 'In welchen Laenderordner kommt eine Reise mit Fotos in zwei Laendern (Rundreise, Grenzsee): '
                  'das Land mit den meisten Fotos? Und welches bei Gleichstand?',
    'Q3-GAP4': 'Ist ein Urlaub am selben Ort mit vier Tagen ohne Foto in der Mitte (kein Foto von zu Hause) '
               'eine Reise oder zwei? E30-69 legt nur bis drei Tage fest.',
    'Q4-AIRPORT': 'Gehoeren Fotos am Flughafen nahe zu Hause (24 km) auf Hin- und Rueckweg ins Reise-Album?',
    'Q5-SHARED': 'Gehoeren zugeschickte oder geteilte Fotos von zu Hause, die waehrend der Reise entstanden, ins '
                 'Reise-Album? DECISIONS Z. 67 sagt nur, wann sie die Reise beenden.',
    'Q6-SHARED-DAY': 'Ein ganzer Tag mit zugeschickten Heimfotos mitten im Urlaub teilt die Reise heute in zwei '
                     '(DECISIONS Z. 67, dritte Pruefung), obwohl man nie zu Hause war. Bleibt das so, auch mit '
                     '"Warst du dabei?" (E30-76, A156)?',
    'Q7-COMMUTE': 'Soll bei taeglichem Pendeln zur Arbeit "Bist du hier oefter?" kommen, oder reicht das Ortsalbum '
                  'nach E30-50? R1 (E30-58) laesst "die uebrigen Bedingungen" offen.',
}
VARIANTS = ('work-22km', 'work-55km', 'outing-29km', 'outing-31km', 'daytrips-80-148km',
            'roundtrip-two-countries', 'airport-legs', 'daytrip-from-vacation', 'long-14d', 'long-21d',
            'gap-1', 'gap-2', 'gap-3', 'gap-4', 'shared-home-same-day', 'shared-home-full-day',
            'border-majority', 'border-tie')
START, END = date(2024, 1, 1), date(2024, 4, 30)
DAY = timedelta(days=1)
_CODE = Path(__file__).read_bytes()
BLOB = sha1(b'blob ' + str(len(_CODE)).encode() + b'\0' + _CODE).hexdigest()


def _dest(lat, lon, km, bearing):
    d, b, p1, l1 = km / EARTH_KM, radians(bearing), radians(lat), radians(lon)
    p2 = asin(sin(p1) * cos(d) + cos(p1) * sin(d) * cos(b))
    l2 = l1 + atan2(sin(b) * sin(d) * cos(p1), cos(d) - sin(p1) * sin(p2))
    return round(degrees(p2), 6), round((degrees(l2) + 540) % 360 - 180, 6)


def band(km):
    for limit, name in BANDS:
        if km < limit:
            return name


def _places():
    out = {}
    for name, country, anchor, km, bearing in PLACE_SPEC:
        lat, lon = (48.0, 11.0) if anchor is None else _dest(out[anchor]['lat'], out[anchor]['lon'], km, bearing)
        out[name] = dict(lat=lat, lon=lon, city='s-c-' + name, country=country,
                         offset_minutes=OFFSETS[country], anchor=anchor, km_from_anchor=km)
    for p in out.values():
        p['km_from_home'] = round(ref.km(out['home'], p), 3)
        p['band'] = band(p['km_from_home'])
    return out


PLACES = _places()


def _loc(place):
    p = PLACES[place]
    return dict(lat=p['lat'], lon=p['lon'], city=p['city'], country=p['country'])


def _times(n, first=(9, 0), step=90):
    h, m = first
    return [((h * 60 + m + i * step) // 60, (h * 60 + m + i * step) % 60) for i in range(n)]


class _World:
    def __init__(self, variant, app_commit):
        f, _ = base.build(app_commit, 'trips')
        f['settings'].update(scope_year=None, trips=True, cities=True, months=False, home_album=False,
                             main_areas=['trips', 'cities'])
        f['assets'], f['albums'] = [], []
        f['truth'] = dict(home_assets=[], home_cities=['s-c-home'], home_country='s-land1',
                          confirmed_home_assets=[], episodes=[])
        f['provenance']['generator_blob'] = BLOB
        self.f, self.variant = f, variant
        self.events, self.stays, self.groups = [], {}, defaultdict(list)
        self.stay('s-home', 'home')

    def stay(self, sid, kind, actor=OWNER):
        self.stays[sid] = dict(id=sid, actor=actor, kind=kind)

    def shot(self, d, hm, place, stay, group):
        p, (h, m) = PLACES[place], hm
        local = datetime(d.year, d.month, d.day, h, m)
        utc = (local - timedelta(minutes=p['offset_minutes'])).strftime('%Y-%m-%dT%H:%M:%SZ')
        key = 's-g3-%03d' % len(self.events)
        self.f['assets'].append(dict(id=key, kind='photo', subtypes=[], captured_at=utc,
                                     offset_minutes=p['offset_minutes'], location=_loc(place),
                                     ignored=False, excluded=False))
        self.events.append(dict(id=key, capture_id='s-cap-' + key, actor=self.stays[stay]['actor'], place=place,
                                country=p['country'], stay=stay, local_day=d.isoformat(),
                                local_time='%02d:%02d' % (h, m), utc=utc))
        self.groups[group].append(key)
        if self.stays[stay]['kind'] == 'home':
            self.f['truth']['home_assets'].append(key)
            self.f['truth']['confirmed_home_assets'].append(key)
        return key

    def home(self, d, hms=((8, 30), (19, 0))):
        for hm in hms:
            self.shot(d, hm, 'home', 's-home', 'home')

    def routine(self, away, step=2):
        """Owner home photos every `step` days, except on days listed in `away`."""
        d = START
        while d <= END:
            if d not in away and (d - START).days % step == 0:
                self.home(d)
            d += DAY

    def days(self, stay, group, place, first, n, per_day=8, first_hm=(9, 0), step=90):
        for i in range(n):
            for hm in _times(per_day, first_hm, step):
                self.shot(first + i * DAY, hm, place, stay, group)

    def episode(self, eid, groups, purpose='vacation'):
        members = [k for g in groups for k in self.groups[g]]
        ev = {e['id']: e for e in self.events}
        places = Counter(ev[k]['place'] for k in members)
        countries = {PLACES[p]['country'] for p in places}
        if len(places) == 1:
            dest = _loc(next(iter(places)))
        else:  # several places: no single city; country only if unique (never fake one place)
            anchor = max(sorted(places), key=lambda p: places[p])
            dest = dict(lat=PLACES[anchor]['lat'], lon=PLACES[anchor]['lon'], city=None,
                        country=countries.pop() if len(countries) == 1 else None)
        days = sorted(ev[k]['local_day'] for k in members)
        self.f['truth']['episodes'].append(dict(id=eid, start=days[0], end=days[-1], destination=dest,
                                                members=members, purpose=purpose, answer='none'))

    def finish(self, expected):
        ev_by_stay = defaultdict(list)
        for e in self.events:
            ev_by_stay[e['stay']].append(e)
        stays = []
        for sid in sorted(self.stays):
            s = dict(self.stays[sid])
            days = sorted({e['local_day'] for e in ev_by_stay[sid]})
            if s['kind'] == 'home':
                s.update(start=START.isoformat(), end=END.isoformat())
            else:
                s.update(start=days[0], end=days[-1])
            span = (date.fromisoformat(s['end']) - date.fromisoformat(s['start'])).days + 1
            s['photo_free_days'] = span - len(days)
            s['members'] = [e['id'] for e in ev_by_stay[sid]]
            s['places'] = sorted({e['place'] for e in ev_by_stay[sid]})
            stays.append(s)
        used = sorted({e['place'] for e in self.events})
        raw = base.canonical(self.f)
        side = dict(schema=SCHEMA, data_class='synthetic', variant=self.variant,
                    fixture_sha256=sha256(raw).hexdigest(),
                    places={p: dict(PLACES[p]) for p in used}, stays=stays, events=self.events,
                    groups={g: list(v) for g, v in sorted(self.groups.items())}, expected=expected,
                    rules={k: RULES[k] for k in sorted(_rule_keys(expected))},
                    questions={q: QUESTIONS[q] for q in sorted(_question_keys(expected))})
        return raw, side


def _rule_keys(x):
    if isinstance(x, dict):
        return set().union(*(_rule_keys(v) for v in x.values())) if x else set()
    if isinstance(x, list):
        return set().union(*(_rule_keys(v) for v in x)) if x else set()
    return {x} if isinstance(x, str) and x in RULES else set()


def _question_keys(x):
    if isinstance(x, dict):
        return set().union(*(_question_keys(v) for v in x.values())) if x else set()
    if isinstance(x, list):
        return set().union(*(_question_keys(v) for v in x)) if x else set()
    return {x} if isinstance(x, str) and x in QUESTIONS else set()


def _exp(**kw):
    e = dict(preconditions=['home_confirmed_since_first_photo (E30-74, "Stimmt")', 'complete_trip_inventory'],
             required=[], exact_union=[], separate=[], forbidden=dict(groups=['home'], rule=['E30-74']),
             all_or_none=[], optional=[], country_folders=[], no_city_album=dict(cities=[], rule=['E30-23']),
             v1_episodes={}, unknown=[dict(code='RECURRING_QUESTION_LOWER_BOUND_UNDECIDED', question=None,
                                           reason='R1 (E30-58) nennt nur, wann vier Aufenthalte reichen')])
    for k, v in kw.items():
        if k in ('unknown', 'preconditions'):
            e[k] = e[k] + v
        else:
            e[k] = v
    return e


def _trip_folder(group, country):
    return dict(group=group, status='decided', value=country, candidate_most_photos=country, rule=['E30-23'],
                unknown=None)


def _mixed_folder(group, candidate):
    return dict(group=group, status='unknown', value=None, candidate_most_photos=candidate, rule=['E30-23'],
                unknown='MULTI_COUNTRY_FOLDER_UNDECIDED', question='Q2-COUNTRY')


def _work(w, place):
    commute = set()
    d = date(2024, 1, 8)
    while d <= date(2024, 2, 16):
        if d.weekday() < 5:
            commute.add(d)
        d += DAY
    w.routine(commute, step=1)
    for d in sorted(commute):
        sid = 's-work-' + d.strftime('%m%d')
        w.stay(sid, 'everyday')
        w.shot(d, (7, 30), 'home', 's-home', 'home')
        w.shot(d, (12, 0), place, sid, 'work')
        w.shot(d, (15, 30), place, sid, 'work')
        w.shot(d, (19, 30), 'home', 's-home', 'home')
    for d in sorted(commute):
        w.f['truth']['episodes'].append(dict(id='s-e-work-' + d.strftime('%m%d'), start=d.isoformat(),
                                             end=d.isoformat(), destination=_loc(place),
                                             members=[e['id'] for e in w.events
                                                      if e['stay'] == 's-work-' + d.strftime('%m%d')],
                                             purpose='everyday', answer='none'))
    return _exp(forbidden=dict(groups=['home', 'work'], rule=['E30-74', 'E30-50']),
                unknown=[dict(code='WORK_PLACE_ALBUM_UNDECIDED', question='Q1-RADIUS',
                              reason='Ortsalbum nach E30-50 nur, wenn der Arbeitsort als weg von zu Hause gilt'),
                         dict(code='COMMUTE_QUESTION_UNDECIDED', question='Q7-COMMUTE',
                              reason='E30-58 R1 gegen E30-50 nicht entschieden')],
                v1_episodes={'work': 'everyday'})


def _outing(w, place):
    d = date(2024, 3, 9)
    w.routine({d - DAY, d, d + DAY})
    w.home(d - DAY)
    w.stay('s-outing', 'outing')
    w.shot(d, (8, 0), 'home', 's-home', 'home')
    w.days('s-outing', 'outing', place, d, 1, per_day=12, first_hm=(10, 0), step=30)
    w.shot(d, (20, 0), 'home', 's-home', 'home')
    w.home(d + DAY)
    return _exp(all_or_none=[dict(group='outing', rule=['E30-50', 'E30-58-R2'], unknown='HOME_RADIUS_UNDECIDED',
                                  question='Q1-RADIUS')],
                no_city_album=dict(cities=[PLACES[place]['city']], rule=['E30-23']),
                preconditions=['day_trips_enabled (Schalter Tagesausfluege an)'],
                unknown=[dict(code='HOME_RADIUS_UNDECIDED', question='Q1-RADIUS',
                              reason='Ob der Ausflug eine Reise ist, haengt an einem Umkreis ohne Entscheidung')])


def _daytrips(w):
    a, b = date(2024, 2, 10), date(2024, 3, 16)
    w.routine({a - DAY, a, a + DAY, b - DAY, b, b + DAY})
    for d, place, sid, g in ((a, 'day80', 's-daytrip-80', 'daytrip80'), (b, 'day148', 's-daytrip-148', 'daytrip148')):
        w.stay(sid, 'outing')
        w.home(d - DAY)
        w.shot(d, (8, 0), 'home', 's-home', 'home')
        w.days(sid, g, place, d, 1, per_day=12, first_hm=(10, 0), step=30)
        w.shot(d, (20, 0), 'home', 's-home', 'home')
        w.home(d + DAY)
    return _exp(all_or_none=[dict(group=g, rule=['E30-50', 'E30-58-R2'], unknown='HOME_RADIUS_UNDECIDED',
                                  question='Q1-RADIUS') for g in ('daytrip80', 'daytrip148')],
                separate=[dict(groups=['daytrip80', 'daytrip148'], rule=['D67', 'E30-69-2'])],
                no_city_album=dict(cities=['s-c-day80', 's-c-day148'], rule=['E30-23']),
                preconditions=['day_trips_enabled (Schalter Tagesausfluege an)'],
                unknown=[dict(code='HOME_RADIUS_UNDECIDED', question='Q1-RADIUS',
                              reason='Tagesausflug 80/148 km: Umkreis ohne Entscheidung')])


def _trip_frame(w, first, last):
    """Home routine around one overnight trip: home photos the evening before and after."""
    w.routine({first - DAY + i * DAY for i in range((last - first).days + 3)})
    w.home(first - DAY, ((19, 0),))
    w.home(last + DAY, ((19, 0),))


def _roundtrip(w):
    first = date(2024, 3, 2)
    _trip_frame(w, first, first + 9 * DAY)
    w.stay('s-trip', 'trip')
    w.days('s-trip', 'main', 'stop-a', first, 3)
    w.days('s-trip', 'main', 'stop-b', first + 3 * DAY, 3, first_hm=(11, 0))
    w.days('s-trip', 'main', 'stop-c', first + 6 * DAY, 4, first_hm=(11, 0))
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['E30-69-2', 'E30-52/53'])],
                country_folders=[_mixed_folder('main', 's-land2')],
                no_city_album=dict(cities=['s-c-stop-a', 's-c-stop-b', 's-c-stop-c'], rule=['E30-23']),
                v1_episodes={'main': 's-e-main'},
                unknown=[dict(code='MULTI_COUNTRY_FOLDER_UNDECIDED', question='Q2-COUNTRY',
                              reason='E30-23 nennt keinen Ordner fuer Reisen ueber zwei Laender')])


def _airport(w):
    first, last = date(2024, 2, 10), date(2024, 2, 16)
    w.routine({first - DAY + i * DAY for i in range(9)})
    w.home(first - DAY, ((19, 0),))
    w.stay('s-trip', 'trip')
    w.shot(first, (7, 0), 'home', 's-home', 'home')
    for hm in ((9, 0), (9, 40)):
        w.shot(first, hm, 'airport1', 's-trip', 'airport-home')
    w.shot(first, (13, 30), 'airport2', 's-trip', 'main')
    for hm in ((15, 0), (16, 30), (18, 0), (19, 30)):
        w.shot(first, hm, 'far1', 's-trip', 'main')
    w.days('s-trip', 'main', 'far1', first + DAY, 5)
    for hm, place in (((8, 0), 'far1'), ((9, 0), 'far1'), ((11, 0), 'airport2'), ((11, 40), 'airport2')):
        w.shot(last, hm, place, 's-trip', 'main')
    for hm in ((16, 0), (16, 40)):
        w.shot(last, hm, 'airport1', 's-trip', 'airport-home')
    w.shot(last, (19, 30), 'home', 's-home', 'home')
    w.home(last + DAY, ((19, 0),))
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['E30-69-2', 'E30-52/53'])],
                optional=[dict(group='airport-home', attach=['main'], rule=['E30-58-R2'],
                               unknown='AIRPORT_NEAR_HOME_MEMBERSHIP_UNDECIDED', question='Q4-AIRPORT')],
                country_folders=[_trip_folder('main', 's-land2')],
                no_city_album=dict(cities=['s-c-far1', 's-c-airport2'], rule=['E30-23']),
                v1_episodes={'main': 's-e-main'},
                unknown=[dict(code='AIRPORT_NEAR_HOME_MEMBERSHIP_UNDECIDED', question='Q4-AIRPORT',
                              reason='keine Regel zu Fotos nahe zu Hause am Reisetag')])


def _from_vacation(w):
    first, last = date(2024, 4, 6), date(2024, 4, 13)
    _trip_frame(w, first, last)
    w.stay('s-trip', 'trip')
    w.days('s-trip', 'main', 'resort', first, 3)
    x = first + 3 * DAY
    w.shot(x, (8, 0), 'resort', 's-trip', 'main')
    w.days('s-trip', 'main', 'excursion', x, 1, per_day=8, first_hm=(10, 30), step=45)
    w.shot(x, (20, 0), 'resort', 's-trip', 'main')
    w.shot(x, (21, 0), 'resort', 's-trip', 'main')
    w.days('s-trip', 'main', 'resort', x + DAY, 4)
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['E30-69-2', 'E30-52/53'])],
                country_folders=[_trip_folder('main', 's-land2')],
                no_city_album=dict(cities=['s-c-resort', 's-c-excursion'], rule=['E30-23']),
                v1_episodes={'main': 's-e-main'})


def _long(w, n):
    first = date(2024, 2, 3)
    _trip_frame(w, first, first + (n - 1) * DAY)
    w.stay('s-trip', 'trip')
    w.days('s-trip', 'main', 'far2', first, n, per_day=6, step=120)
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['E30-69-2', 'E30-52/53'])],
                country_folders=[_trip_folder('main', 's-land4')],
                no_city_album=dict(cities=['s-c-far2'], rule=['E30-23']), v1_episodes={'main': 's-e-main'})


def _gap(w, n):
    first = date(2024, 3, 4)
    last = first + (5 + n) * DAY
    _trip_frame(w, first, last)
    w.stay('s-trip', 'trip')
    w.days('s-trip', 'part-a', 'far3', first, 3)
    w.days('s-trip', 'part-b', 'far3', first + (3 + n) * DAY, 3)
    folders = [_trip_folder('part-a', 's-land2'), _trip_folder('part-b', 's-land2')]
    if n <= 3:
        w.episode('s-e-main', ['part-a', 'part-b'])
        return _exp(required=[dict(group='part-a', exact=False, rule=['E30-69-2']),
                              dict(group='part-b', exact=False, rule=['E30-69-2'])],
                    exact_union=[dict(groups=['part-a', 'part-b'], one_trip=True, rule=['E30-69-2', 'E30-52/53'])],
                    country_folders=folders, no_city_album=dict(cities=['s-c-far3'], rule=['E30-23']),
                    v1_episodes={'part-a': 's-e-main', 'part-b': 's-e-main'})
    return _exp(required=[dict(group='part-a', exact=False, rule=['E30-52/53', 'E30-58-R2']),
                          dict(group='part-b', exact=False, rule=['E30-52/53', 'E30-58-R2'])],
                exact_union=[dict(groups=['part-a', 'part-b'], one_trip=None, rule=['E30-52/53'])],
                country_folders=folders,
                unknown=[dict(code='GAP_OVER_THREE_DAYS_UNDECIDED', question='Q3-GAP4',
                              reason='E30-69 (2) entscheidet nur bis drei fotofreie Tage')])


def _shared(w, full_day):
    first, last = date(2024, 3, 5), date(2024, 3, 11)
    _trip_frame(w, first, last)
    w.stay('s-trip', 'trip')
    w.stay('s-partner-home', 'shared-home', PARTNER)
    mid = first + 3 * DAY
    if full_day:
        w.days('s-trip', 'part-a', 'far1', first, 3)
        for hm in ((10, 0), (14, 0), (19, 0)):
            w.shot(mid, hm, 'home', 's-partner-home', 'shared')
        w.days('s-trip', 'part-b', 'far1', mid + DAY, 3)
        w.episode('s-e-part-a', ['part-a'])
        w.episode('s-e-part-b', ['part-b'])
        return _exp(required=[dict(group='part-a', exact=True, rule=['D67']),
                              dict(group='part-b', exact=True, rule=['D67'])],
                    separate=[dict(groups=['part-a', 'part-b'], rule=['D67'])],
                    optional=[dict(group='shared', attach=['part-a', 'part-b'], rule=['D67'],
                                   unknown='SHARED_PHOTO_MEMBERSHIP_UNDECIDED', question='Q5-SHARED')],
                    country_folders=[_trip_folder('part-a', 's-land2'), _trip_folder('part-b', 's-land2')],
                    v1_episodes={'part-a': 's-e-part-a', 'part-b': 's-e-part-b'},
                    unknown=[dict(code='SHARED_PHOTO_MEMBERSHIP_UNDECIDED', question='Q5-SHARED',
                                  reason='Zugehoerigkeit geteilter Heimfotos nicht entschieden'),
                             dict(code='SHARED_FULL_DAY_SPLIT_DIFFERS_FROM_PHYSICAL_STAY', question='Q6-SHARED-DAY',
                                  reason='Regel D67 teilt, physisch eine Reise; Sollwert folgt der Regel'),
                             dict(code='WARST_DU_DABEI_A156_PENDING', question=None,
                                  reason='E30-76: Zeitpunkt der Rueckfrage legt A156 fest')])
    w.days('s-trip', 'main', 'far1', first, 3)
    for hm in ((9, 0), (11, 0), (12, 0), (15, 0), (17, 0), (20, 0)):
        w.shot(mid, hm, 'far1', 's-trip', 'main')
    for hm in ((13, 0), (18, 0)):
        w.shot(mid, hm, 'home', 's-partner-home', 'shared')
    w.days('s-trip', 'main', 'far1', mid + DAY, 3)
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['D67', 'E30-76', 'E30-69-2'])],
                optional=[dict(group='shared', attach=['main'], rule=['D67'],
                               unknown='SHARED_PHOTO_MEMBERSHIP_UNDECIDED', question='Q5-SHARED')],
                country_folders=[_trip_folder('main', 's-land2')],
                no_city_album=dict(cities=['s-c-far1'], rule=['E30-23']), v1_episodes={'main': 's-e-main'},
                unknown=[dict(code='SHARED_PHOTO_MEMBERSHIP_UNDECIDED', question='Q5-SHARED',
                              reason='Zugehoerigkeit geteilter Heimfotos nicht entschieden'),
                         dict(code='WARST_DU_DABEI_A156_PENDING', question=None,
                              reason='E30-76: Zeitpunkt der Rueckfrage legt A156 fest')])


def _border(w, tie):
    first, last = date(2024, 4, 15), date(2024, 4, 20)
    _trip_frame(w, first, last)
    w.stay('s-trip', 'trip')
    if tie:
        w.days('s-trip', 'main', 'lake-a', first, 3, per_day=6, step=120)
        w.days('s-trip', 'main', 'lake-b', first + 3 * DAY, 3, per_day=6, first_hm=(11, 0), step=120)
    else:
        w.days('s-trip', 'main', 'lake-a', first, 2, per_day=6, step=120)
        x = first + 2 * DAY
        for hm in ((8, 0), (9, 0)):
            w.shot(x, hm, 'lake-a', 's-trip', 'main')
        w.days('s-trip', 'main', 'lake-b', x, 1, per_day=8, first_hm=(11, 0), step=50)
        w.shot(x, (20, 30), 'lake-a', 's-trip', 'main')
        w.days('s-trip', 'main', 'lake-a', x + DAY, 3, per_day=6, step=120)
    w.episode('s-e-main', ['main'])
    return _exp(required=[dict(group='main', exact=True, rule=['E30-69-2', 'E30-52/53'])],
                country_folders=[_mixed_folder('main', None if tie else 's-land2')],
                no_city_album=dict(cities=['s-c-lake-a', 's-c-lake-b'], rule=['E30-23']),
                v1_episodes={'main': 's-e-main'},
                unknown=[dict(code='MULTI_COUNTRY_FOLDER_UNDECIDED', question='Q2-COUNTRY',
                              reason='E30-23 nennt keinen Ordner fuer Reisen ueber zwei Laender')])


def build(app_commit, variant):
    if variant not in VARIANTS:
        raise ValueError('unknown G3 world')
    w = _World(variant, app_commit)
    if variant.startswith('work-'):
        expected = _work(w, 'work22' if variant == 'work-22km' else 'work55')
    elif variant.startswith('outing-'):
        expected = _outing(w, 'edge29' if variant == 'outing-29km' else 'edge31')
    elif variant == 'daytrips-80-148km':
        expected = _daytrips(w)
    elif variant == 'roundtrip-two-countries':
        expected = _roundtrip(w)
    elif variant == 'airport-legs':
        expected = _airport(w)
    elif variant == 'daytrip-from-vacation':
        expected = _from_vacation(w)
    elif variant.startswith('long-'):
        expected = _long(w, 14 if variant == 'long-14d' else 21)
    elif variant.startswith('gap-'):
        expected = _gap(w, int(variant[-1]))
    elif variant.startswith('shared-'):
        expected = _shared(w, variant == 'shared-home-full-day')
    else:
        expected = _border(w, variant == 'border-tie')
    return w.finish(expected)


# ---------------------------------------------------------------- checks

def _need(ok, msg):
    if not ok:
        raise ValueError(msg)


def _t(e):
    return ref.timestamp(e['utc'])


def _feasible(a, b):
    """Leg from event a to event b possible under the decided travel model (DECISIONS Z. 67)."""
    hours = (_t(b) - _t(a)).total_seconds() / 3600
    return hours >= minimum_hours(PLACES[a['place']], PLACES[b['place']])


def _home_evidence(members, events):
    """DECISIONS Z. 67: home photos inside the span that a return could reach (both legs possible)."""
    ms = sorted(members, key=_t)
    hits = []
    for h in events:
        if h['place'] != 'home' or not _t(ms[0]) < _t(h) < _t(ms[-1]):
            continue
        before = max((m for m in ms if _t(m) <= _t(h)), key=_t)
        after = min((m for m in ms if _t(m) >= _t(h)), key=_t)
        if _feasible(before, h) and _feasible(h, after):
            hits.append(h['id'])
    return hits


def _max_photo_free_run(members):
    days = sorted({date.fromisoformat(m['local_day']) for m in members})
    return max([(b - a).days - 1 for a, b in zip(days, days[1:])] or [0])


def _full_home_day_between(a_members, b_members, events):
    """DECISIONS Z. 67 third check: a whole day with only home photos between two travel days."""
    last_a, first_b = max(a_members, key=_t), min(b_members, key=_t)
    by_day = defaultdict(list)
    for e in events:
        by_day[e['local_day']].append(e)
    for day_key, es in by_day.items():
        if not last_a['local_day'] < day_key < first_b['local_day']:
            continue
        if all(e['place'] == 'home' for e in es):
            homes = sorted(es, key=_t)
            if _feasible(last_a, homes[0]) and _feasible(homes[-1], first_b):
                return True
    return False


def check_world(raw, side):
    """Independent consistency of world, truth and authored expectations (no rebuild)."""
    f = ref.load(raw)
    _need(type(side) is dict and side.get('schema') == SCHEMA and side.get('data_class') == 'synthetic',
          'invalid sidecar')
    _need(side.get('fixture_sha256') == sha256(raw).hexdigest(), 'fixture hash')
    assets = {a['id']: a for a in f['assets']}
    places, t = side['places'], f['truth']
    home = places['home']
    _need(t['home_cities'] == [home['city']] and t['home_country'] == home['country'], 'home keys')
    offsets = {}
    for name, p in places.items():
        k = ref.km(home, p)
        _need(abs(k - p['km_from_home']) <= 0.05 and p['band'] == band(k), 'distance band of ' + name)
        if p['anchor'] is not None:
            _need(abs(ref.km(PLACES[p['anchor']], p) - p['km_from_anchor']) <= 0.05, 'anchor distance ' + name)
        _need(offsets.setdefault(p['country'], p['offset_minutes']) == p['offset_minutes'], 'country offset')
    # every photo exactly once, bound to its asset
    stays = {s['id']: s for s in side['stays']}
    seen, caps, events = set(), set(), side['events']
    ev = {}
    for e in events:
        a = assets.get(e['id'])
        _need(a is not None and e['id'] not in seen and e['capture_id'] not in caps, 'event partition')
        p = places[e['place']]
        _need(a['location'] == dict(lat=p['lat'], lon=p['lon'], city=p['city'], country=p['country'])
              and e['country'] == p['country'], 'event place')
        _need(a['captured_at'] == e['utc'] and a['offset_minutes'] == p['offset_minutes'], 'event time')
        local = ref.timestamp(a['captured_at']) + timedelta(minutes=a['offset_minutes'])
        _need(local.date().isoformat() == e['local_day'] and local.strftime('%H:%M') == e['local_time'],
              'event local time')
        _need(e['stay'] in stays and stays[e['stay']]['actor'] == e['actor'], 'event stay/actor')
        seen.add(e['id']); caps.add(e['capture_id']); ev[e['id']] = e
    _need(seen == set(assets), 'every photo assigned exactly once')
    # stays: members, tight dates, photo-free days, kinds
    for s in stays.values():
        ms = [ev[k] for k in s['members']]
        _need(ms and {m['id'] for m in ms} == {e['id'] for e in events if e['stay'] == s['id']}, 'stay members')
        _need(s['places'] == sorted({m['place'] for m in ms}), 'stay places')
        days = sorted({m['local_day'] for m in ms})
        if s['kind'] in ('home', 'shared-home'):
            _need(s['places'] == ['home'], 'home stay place')
        if s['kind'] != 'home':
            _need((s['start'], s['end']) == (days[0], days[-1]), 'stay dates')
        span = (date.fromisoformat(s['end']) - date.fromisoformat(s['start'])).days + 1
        _need(s['photo_free_days'] == span - len(days) and all(s['start'] <= d <= s['end'] for d in days),
              'photo-free days')
        _need((s['actor'] == OWNER) == (s['kind'] != 'shared-home'), 'stay actor')
        if s['kind'] in ('outing', 'everyday'):
            _need(len(days) == 1 and 'home' not in s['places'], 'day visit')
    # owner timeline: an overnight trip is one contiguous run of the owner's photos
    owner = sorted((e for e in events if e['actor'] == OWNER), key=lambda e: (_t(e), e['id']))
    order = [e['stay'] for e in owner]
    for s in stays.values():
        if s['kind'] == 'trip':
            idx = [i for i, x in enumerate(order) if x == s['id']]
            _need(idx == list(range(idx[0], idx[-1] + 1)), 'trip interrupted by another stay')
    travel = verify_travel(raw, {e['id']: dict(actor=e['actor'], place='s-p-' + e['place']) for e in events})
    _need(travel['status'] == 'PASS', 'travel time impossible')
    # v1 projection: home truth, episodes only where decided
    owner_home = [e['id'] for e in events if stays[e['stay']]['kind'] == 'home']
    _need(set(owner_home) == set(t['home_assets']) == set(t['confirmed_home_assets'])
          and all(ev[k]['place'] == 'home' for k in owner_home), 'v1 home truth')
    groups, x = side['groups'], side['expected']
    _need({k for g in groups.values() for k in g} == set(assets)
          and sum(len(g) for g in groups.values()) == len(assets), 'groups partition')
    _need(set(groups['home']) == set(owner_home), 'home group')
    episodes = {e['id']: e for e in t['episodes']}
    want = defaultdict(list)
    for g, eid in x['v1_episodes'].items():
        if eid != 'everyday':
            want[eid] += groups[g]
    every = {s['id'] for s in stays.values() if s['kind'] == 'everyday'}
    if 'everyday' in x['v1_episodes'].values():
        _need({e['id'] for e in t['episodes'] if e['purpose'] == 'everyday'}
              == {'s-e-' + sid[2:] for sid in every}, 'v1 everyday episodes')
        for e in t['episodes']:
            if e['purpose'] == 'everyday':
                _need(set(e['members']) == set(stays['s-' + e['id'][4:]]['members']), 'everyday members')
    _need({e['id'] for e in t['episodes'] if e['purpose'] == 'vacation'} == set(want), 'v1 vacation episodes')
    for eid, members in want.items():
        e = episodes[eid]
        ms = [ev[k] for k in members]
        _need(set(e['members']) == set(members) and e['answer'] == 'none', 'v1 episode members')
        _need((e['start'], e['end']) == (min(m['local_day'] for m in ms), max(m['local_day'] for m in ms)),
              'v1 episode dates')
        ps = {m['place'] for m in ms}
        cs = {m['country'] for m in ms}
        if len(ps) == 1:
            p0 = places[next(iter(ps))]
            _need(e['destination'] == {k: p0[k] for k in ('lat', 'lon', 'city', 'country')}, 'v1 destination')
        else:
            _need(e['destination']['city'] is None
                  and e['destination']['country'] == (cs.pop() if len(cs) == 1 else None), 'v1 multi-place')
    _check_expected(x, groups, ev, stays, events, places)
    return dict(assets=len(assets), stays=len(stays), trips=sum(s['kind'] == 'trip' for s in stays.values()),
                required=len(x['required']), unknown=sorted(u['code'] for u in x['unknown']),
                countries=dict(sorted(Counter(e['country'] for e in events).items())),
                bands=dict(sorted(Counter(places[e['place']]['band'] for e in events).items())))


def _check_expected(x, groups, ev, stays, events, places):
    """Each authored claim must meet the literal condition of the rule it cites."""
    cls = Counter()
    for r in x['required']:
        cls.update(groups[r['group']])
    for g in x['forbidden']['groups']:
        cls.update(groups[g])
    for a in x['all_or_none']:
        cls.update(groups[a['group']])
    for o in x['optional']:
        cls.update(groups[o['group']])
    _need(set(cls) == set(ev) and all(c == 1 for c in cls.values()), 'every photo classified exactly once')
    def members(g):
        return [ev[k] for k in groups[g]]
    # one-trip claims: E30-69 (2) and DECISIONS Z. 67
    claims = [[r['group']] for r in x['required']] + [u['groups'] for u in x['exact_union'] if u['one_trip'] is True]
    for gs in claims:
        ms = [m for g in gs for m in members(g)]
        _need(all(stays[m['stay']]['kind'] == 'trip' and m['actor'] == OWNER for m in ms), 'trip claim actor')
        _need(len({m['id'] for m in ms}) >= 10, 'R2 size')
        _need(_max_photo_free_run(ms) <= 3 and not _home_evidence(ms, events), 'one-trip claim breaks rule')
    for u in x['exact_union']:
        ms = [m for g in u['groups'] for m in members(g)]
        if u['one_trip'] is None:
            _need(_max_photo_free_run(ms) > 3, 'undecided merge must be outside E30-69 (2)')
    for s in x['separate']:
        a, b = (members(g) for g in s['groups'])
        _need(_full_home_day_between(a, b, events), 'separation claim without night at home')
    for g in x['forbidden']['groups']:
        for m in members(g):
            st = stays[m['stay']]
            _need(st['kind'] in ('home', 'everyday') and m['actor'] == OWNER, 'forbidden kind')
        if g != 'home':  # E30-50: >=3 separate short visits to one named place within 365 days
            ms = members(g)
            _need(len({m['place'] for m in ms}) == 1 and places[ms[0]['place']]['city'] is not None, 'routine place')
            visits = sorted({m['stay'] for m in ms})
            days = sorted(date.fromisoformat(stays[v]['start']) for v in visits)
            _need(len(days) >= 3 and (days[2] - days[0]).days < 365, 'E30-50 condition')
            for v in visits:  # each visit ends at home the same day (separate short trips)
                last = max((m for m in ms if m['stay'] == v), key=_t)
                _need(any(e['place'] == 'home' and e['actor'] == OWNER and e['local_day'] == last['local_day']
                          and _t(e) > _t(last) for e in events), 'visit without return')
    for a in x['all_or_none']:
        ms = members(a['group'])
        _need(len({m['stay'] for m in ms}) == 1 and stays[ms[0]['stay']]['kind'] == 'outing', 'outing group')
        _need(len(ms) >= 5 and a['unknown'] and a['question'] in QUESTIONS, 'outing claim')
    for o in x['optional']:
        _need(o['unknown'] and o['question'] in QUESTIONS and len(groups[o['group']]) < 5, 'optional claim')
        _need(all(g in groups for g in o['attach']), 'optional attach')
    for c in x['country_folders']:
        cnt = Counter(m['country'] for m in members(c['group']))
        top = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
        cand = top[0][0] if len(top) == 1 or top[0][1] > top[1][1] else None
        _need(c['candidate_most_photos'] == cand, 'country candidate')
        if c['status'] == 'decided':
            _need(len(cnt) == 1 and c['value'] == cand and c['unknown'] is None, 'decided country needs one country')
        else:
            _need(len(cnt) > 1 and c['value'] is None and c['question'] in QUESTIONS, 'unknown country')
    for city in x['no_city_album']['cities']:
        visits = {e['stay'] for e in events if places[e['place']]['city'] == city}
        _need(city != places['home']['city'] and len(visits) == 1
              and stays[next(iter(visits))]['kind'] in ('trip', 'outing'), 'single-visit city')
    for u in x['unknown']:
        _need(u['question'] is None or u['question'] in QUESTIONS, 'unknown question')


def verify(raw, side):
    """Strict rebuild plus independent consistency."""
    summary = check_world(raw, side)
    f = ref.load(raw)
    if (raw, side) != build(f['provenance']['app_commit'], side['variant']):
        raise ValueError('deviation from declared G3 world')
    return summary


def compare(raw, side, trips, *, context_verified, complete, city_groups=None, country_folders=None):
    """Observed trip proposals (member lists) against the authored expectations.

    The harness must establish the preconditions (confirmed home, switches,
    complete trip inventory). Unknown items are reported, never PASS for them.
    country_folders: list of {country, members} for the observed default tree.
    """
    check_world(raw, side)
    x = side['expected']
    unknown = sorted({u['code'] for u in x['unknown']})
    if context_verified is not True or complete is not True or trips is None:
        return dict(status='UNMEASURED', findings=[], unknown=unknown)
    ids = {a['id'] for a in ref.load(raw)['assets']}
    _need(type(trips) is list, 'invalid trip inventory')
    obs = [frozenset(ref.unique(tr, ids)) for tr in trips]
    G = {g: frozenset(v) for g, v in side['groups'].items()}
    opt = defaultdict(frozenset)
    for o in x['optional']:
        for g in o['attach']:
            opt[g] |= G[o['group']]
    findings = set()
    if any(c > 1 for c in Counter(k for tr in obs for k in tr).values()):
        findings.add('G3_DOUBLE_MEMBERSHIP')
    holder = {}
    for r in x['required']:
        g = G[r['group']]
        inside, touch = [tr for tr in obs if g <= tr], [tr for tr in obs if tr & g]
        if len(inside) != 1 or len(touch) != 1:
            findings.add('G3_REQUIRED_SPLIT_OR_MISSING:' + r['group'])
            continue
        holder[r['group']] = inside[0]
        if r['exact'] and inside[0] - g - opt[r['group']]:
            findings.add('G3_EXTRA_MEMBERS:' + r['group'])
    for u in x['exact_union']:
        allowed = frozenset().union(*(G[g] | opt[g] for g in u['groups']))
        hs = [holder.get(g) for g in u['groups']]
        if any(h is not None and h - allowed for h in hs):
            findings.add('G3_EXTRA_MEMBERS:' + '+'.join(u['groups']))
        if u['one_trip'] is True and None not in hs and len(set(hs)) != 1:
            findings.add('G3_TRIP_SPLIT:' + '+'.join(u['groups']))
    for s in x['separate']:
        a, b = (G[g] for g in s['groups'])
        if any(tr & a and tr & b for tr in obs):
            findings.add('G3_MERGED:' + '+'.join(s['groups']))
    forbidden = frozenset().union(*(G[g] for g in x['forbidden']['groups']))
    if any(tr & forbidden for tr in obs):
        findings.add('G3_FORBIDDEN_IN_TRIP')
    for a in x['all_or_none']:
        g = G[a['group']]
        touch = [tr for tr in obs if tr & g]
        if touch and not (len(touch) == 1 and g <= touch[0] and touch[0] <= g | opt[a['group']]):
            findings.add('G3_PARTIAL_OR_MIXED:' + a['group'])
    for o in x['optional']:
        g, homes = G[o['group']], [G[h] for h in o['attach']]
        if any(tr & g and not any(tr & h for h in homes) for tr in obs):
            findings.add('G3_OPTIONAL_ELSEWHERE:' + o['group'])
    if city_groups is not None:
        ev = {e['id']: e for e in side['events']}
        banned = set(x['no_city_album']['cities'])
        for cg in city_groups:
            if any(side['places'][ev[k]['place']]['city'] in banned for k in ref.unique(cg, ids)):
                findings.add('G3_SINGLE_VISIT_CITY_ALBUM')
    if country_folders is not None:
        ev = {e['id']: e for e in side['events']}
        for c in x['country_folders']:
            tr = holder.get(c['group'])
            if c['status'] != 'decided' or tr is None:
                continue
            if len({ev[k]['country'] for k in tr}) > 1:
                unknown = sorted(set(unknown) | {'MIXED_COUNTRY_TRIP_FOLDER_UNDECIDED'})
                continue
            placed = [cf['country'] for cf in country_folders if frozenset(ref.unique(cf['members'], ids)) == tr]
            if placed != [c['value']]:
                findings.add('G3_COUNTRY_FOLDER:' + c['group'])
    return dict(status='FINDING' if findings else 'PASS', findings=sorted(findings), unknown=unknown)


def ideal_observation(side):
    """One observation that meets every decided expectation (for tests only, not an oracle output)."""
    x, G = side['expected'], side['groups']
    trips = []
    done = set()
    for u in x['exact_union']:
        if u['one_trip'] is True:
            trips.append(sorted(k for g in u['groups'] for k in G[g]))
            done.update(u['groups'])
    for r in x['required']:
        if r['group'] not in done:
            trips.append(sorted(G[r['group']]))
    return trips

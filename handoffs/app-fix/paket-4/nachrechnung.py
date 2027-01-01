"""Kleine Modellrechnungen für Paket 4. Python 3, keine Dateien, keine Swift-Ausführung."""
from math import asin, atan2, cos, sin, sqrt, radians
from statistics import median, median_high

R = 6_371_008.8


def distance(a, b):
    x, y = a
    u, v = b
    h = sin((x - u) / 2)**2 + cos(x) * cos(u) * sin((y - v) / 2)**2
    return 2 * R * asin(sqrt(h))


def clock(lon):
    # Tage 0...39 nur A. Danach morgens ein Foto in A und fünf um 16.30 UTC in B.
    # B ist dann der Tagespunkt. Beide Stadtkerne haben 40 Tage, es gibt nur
    # eine Woche mit Rückkehr nach B. Daher greift die Zeitregel.
    evening = 16.5 + lon / 15 >= 17
    days = [{0}] * 40 + ([{1}] if evening else [{0, 1}]) * 40
    weights = [[0, 0] for _ in days]
    for i in range(1, len(days)):
        for place in days[i]:
            weights[i][place] += 2 if place in days[i-1] else 1
        for place in days[i-1] - days[i]:
            weights[i-1][place] += 1
    best = [0, 0]
    prev = []
    cost = 2 * (35-1)
    for row in weights:
        top = int(best[1] > best[0])
        prev.append([top if best[top] - cost >= b else p for p, b in enumerate(best)])
        best = [max(b, best[top] - cost) + row[p] for p, b in enumerate(best)]
    current = int(best[1] >= best[0])
    path = []
    for step in reversed(prev):
        path.append(current)
        current = step[current]
    path.reverse()
    # Beim Umzug zählen am ersten Tag beide Wohnungen. An den anderen Tagen
    # steht zwischen den Besuchen ein Heimfoto, mehr als 10 Stunden vor der
    # nächsten Abfahrt. Jede Tagesgruppe braucht mindestens fünf Aufnahmen.
    trips = sum(1 for i in range(40, 80) if path[i] == 0 and path[i-1] == 0)
    return best, trips


def commute(sign, reducer, last=1.134):
    first = [sign * x for x in [0.982, 1.018] * 3]
    assert len({round(x * 20) for x in first}) == 1
    midpoint = reducer(sorted(first * 2))
    meters = R * abs(radians(last * sign - midpoint))
    # Ohne die letzten vier Nächte reichen weder 71 noch 43 Tage für 120.
    # Zusammen 127 Tage, alle 14 Tage eine Nacht, vier am gleichen Punkt.
    runs = [first + [last * sign]*4] if meters <= 15_000 else [first, [last * sign]*4]
    count = sum(1 for a in runs if (len(a)-1)*14+1 >= 120 and
                max(a.count(v) for v in set(a)) >= max(4, len(a)/3))
    return round(meters, 1), count


def walk(distances):
    lat = radians(2)
    coords = [(lat, radians(4 + x/(111_320*cos(lat)))) for x in distances]
    template = coords[:-1]
    x = sum(cos(a)*cos(b) for a, b in template)
    y = sum(cos(a)*sin(b) for a, b in template)
    z = sum(sin(a) for a, b in template)
    d = distance((atan2(z, sqrt(x*x+y*y)), atan2(y, x)), coords[-1])
    def rank(p):
        ds = [distance(p, other) for other in coords]
        return (-sum(v <= 1000 for v in ds), sum(ds))
    return round(d, 1), distances[coords.index(min(coords, key=rank))]


def flight(wait, shift=0.0002):
    window, gate, exit_, home = [(radians(1), radians(x)) for x in (0, 3, 3+shift, -2)]
    leg = distance(window, gate)
    ret = distance(gate, home)
    assert 400 < leg*3.6/1800 <= 1500
    assert 200 < ret*3.6/(3600+wait) < 400
    assert leg + ret > 1.3*distance(window, home)+2000
    # Ohne dokumentierten Aufenthalt greift das Umkehr-Veto.
    return wait >= 2400 and 0 < distance(gate, exit_) < 3000


def votes(n):
    return 2*12 > 12+n, (n+2)*4 >= (12+n+2), n*4 >= 12+n or n*2 > n+2


def homes(delay, meters, fix):
    a, b = set(range(10)), set(range(delay, delay+10))
    shared = len(a & b)
    same = fix and meters <= 200 and shared >= 0.8*max(len(a), len(b))
    # Zehn Abende in jeder eigenen Spanne mit Fotos, keine weiteren Orte in der Nähe.
    return 2 if same or len(a) >= 2*shared else 0


if __name__ == "__main__":
    print("Z866 Sonnenzeit, Halbtage und Anzahl Tagesreisen", clock(15), clock(-15))
    assert clock(15) == ([79, 90], 0) and clock(-15) == ([158, 90], 40)
    for sign in (1, -1):
        assert clock(15*sign) != clock(-15*sign)
        print("Z866 Pendeln, Meter und Orte", sign, commute(sign, median_high), commute(sign, median))
        assert commute(sign, median_high)[1] == int(sign == 1)
        assert commute(sign, median)[1] == 1 and commute(sign, median, 1.16)[1] == 0
    once = walk([0, 2800, 4300])
    twice = walk([0, 0, 2800, 4300])
    print("Z738 Abstand zum dritten Foto in Metern", once[0], twice[0])
    assert once[0] < 3000 < twice[0]
    assert walk([0, 1500, 2800])[1] == 1500 and walk([0, 0, 1500, 2800])[1] == 0
    assert 55*10 >= 9*58 and 9*10 >= 9*10 and 89*10 < 9*100
    print("Z740 Überlappung", round(100*55/58, 2))
    assert not flight(2399) and flight(2400) and not flight(2400, 0)
    print("Z741 Umkehr-Veto aufgehoben", flight(2399), flight(2400), flight(2400, 0))
    assert votes(30) == (False, True, True) and votes(1) == (True, False, False)
    print("Z747 Wohnung, Alltagsort, gewählter Heimradius", votes(30), votes(1))
    for delay, meters, expected in [(0, 100, 2), (2, 100, 2), (3, 100, 0), (0, 250, 0)]:
        print("Z750 Tage Versatz, Meter, ausgeblendete Ortsteile vorher und nachher",
              delay, meters, homes(delay, meters, False), homes(delay, meters, True))
        assert homes(delay, meters, False) == 0 and homes(delay, meters, True) == expected

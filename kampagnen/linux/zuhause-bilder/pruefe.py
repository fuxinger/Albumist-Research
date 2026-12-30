"""Check of faelle.json (A274) against the written rule in SOLL.md. Standard library only, no app code.

python3 pruefe.py [file]          work out every value from times, places and pictures, compare, exit 1 on any difference
python3 pruefe.py --probe [file]  plant one wrong value at a time; every one must be caught

`art` is used for one thing only: "alltag" says where the everyday life of the invented person is (the main home, whose rule is
A249's and not repeated here); the check still wants to SEE that home. Every other label is ignored when a value is worked out.
"""
import copy
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from zoneinfo import ZoneInfo

GROUPS = ["one-home", "two-weekly", "other-weekends", "shifts", "student", "partner", "parents", "holiday-house", "favourite-town", "move",
          "redecorated", "no-indoor", "sent", "pets", "van-boat", "clinic", "work-flat", "two-flats", "friends", "office", "new-phone"]
KINDS = {"alltag", "urlaub", "besuch", "auszeit", "zweitwohnung", "unterwegs", "fremd", "arbeit"}
HOME_KM = 30            # E30-91 R1
TWO_MONTHS = 61         # E30-226 "more than two months"
HALF_YEAR = 183         # my reading, question part 2
WEEKLY = 9.5            # mean days from arrival to arrival: at least three arrivals in four weeks
FORTNIGHT = 14.5
PAUSE = 28              # longer away from the second place: a new stretch
ONE_MONTH = 30          # short library: same room before and after being away
STILL = 35              # a second home seen in the last five weeks still lasts


def km(a, b):
    p, q = radians(a["lat"]), radians(b["lat"])
    h = sin((q - p) / 2) ** 2 + cos(p) * cos(q) * sin(radians(b["lon"] - a["lon"]) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))


class Life:
    """What can be seen: own photo days, places, rooms, pets."""

    def __init__(self, stays, towns):
        self.stays, self.towns = stays, towns
        self.span = [(date.fromisoformat(s["von"]), date.fromisoformat(s["bis"])) for s in stays]
        self.days = []
        for i, (s, (a, b)) in enumerate(zip(stays, self.span)):
            days = [a + timedelta(n) for n in range(0, (b - a).days + 1, s["alle"])]
            self.days.append([d for d in days if not any(x <= d <= y for x, y in self.span[i + 1:])])
        self.own = [s["bilder"].get("fremd", 0) < 1 for s in stays]
        self.last = max(d for i, ds in enumerate(self.days) if self.own[i] for d in ds)
        self.first = min(d for i, ds in enumerate(self.days) if self.own[i] for d in ds)
        # sightings of rooms and pets: only own photos, rooms only where a dwelling was photographed from inside
        self.seen = defaultdict(list)
        for i, s in enumerate(stays):
            if s["bilder"].get("fremd", 0) < 0.5:
                for x in (s["bilder"]["raeume"] if s["bilder"]["innen"] > 0 else []):
                    self.seen["raum", x].append((min(self.days[i]), i))
                for x in s["bilder"]["tiere"]:
                    self.seen["tier", x].append((min(self.days[i]), i))

    def near(self, a, b):
        return km(self.towns[a], self.towns[b]) <= HOME_KM

    def travels(self, x):
        """a room or pet that is seen at three places, or comes back to a place after another one"""
        path = []
        for _, i in sorted(self.seen[x]):
            if not path or not self.near(path[-1], self.stays[i]["ort"]):
                path.append(self.stays[i]["ort"])
        return len(path) > 2

    def marks(self, i):
        return {x for x, at in self.seen.items() if any(j == i for _, j in at)}

    def only_here(self, x, ort):
        return all(self.near(self.stays[i]["ort"], ort) for _, i in self.seen[x])


def phases(life):
    """the everyday life: neighbours in one area are one phase"""
    out = []
    for i in sorted((i for i, s in enumerate(life.stays) if s["art"] == "alltag"), key=lambda i: life.span[i][0]):
        if out and life.near(out[-1]["ort"], life.stays[i]["ort"]):
            out[-1]["stays"].append(i)
        else:
            out.append({"ort": life.stays[i]["ort"], "stays": [i]})
    for p in out:
        p["days"] = sorted(d for i in p["stays"] for d in life.days[i])
    return out


def main_home_shows(life, ph, k):
    """step 2 of the rule: is this phase visibly a home without any answer?"""
    p = ph[k]
    days, other = p["days"], sorted(d for i, ds in enumerate(life.days) if life.own[i] and not life.near(life.stays[i]["ort"], p["ort"]) for d in ds)
    if len(days) < 5:
        return False
    length = (days[-1] - days[0]).days
    returns = sum(any(a < o < b for o in other) for a, b in zip(days, days[1:]))
    if length > TWO_MONTHS or returns >= 2:
        return True
    rooms = [x for x in life.seen if x[0] == "raum"]
    if length >= ONE_MONTH and returns:        # the same room before and after being away
        for x in rooms:
            at = sorted(d for i in p["stays"] if x in life.marks(i) for d in life.days[i])
            if not life.travels(x) and at and any(at[0] < o < at[-1] for o in other):
                return True
    if k and length >= ONE_MONTH:              # the furniture came along and the old home was not seen again
        was = ph[k - 1]
        return any(any(j in was["stays"] for _, j in life.seen[x]) and any(j in p["stays"] for _, j in life.seen[x]) and not life.travels(x)
                   for x in rooms) and not any(d > days[0] and life.near(life.stays[i]["ort"], was["ort"]) for i, ds in enumerate(life.days) for d in ds)
    return False


def runs(items, gap, limit):
    out = []
    for i in items:
        if out and gap(out[-1][-1], i) <= limit:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def second_place(life, group, is_main):
    """step 3 of the rule for all own stays at one place away from the main home -> {stay: (value, after yes)}, homes"""
    span, stays = life.span, life.stays
    ort = stays[group[0]]["ort"]

    def third(lo, hi):   # days spent at other places that are neither home nor this one
        return sum((min(b, hi) - max(a, lo)).days + 1 for j, (a, b) in enumerate(span)
                   if life.own[j] and j not in group and not is_main(j) and not life.near(stays[j]["ort"], ort) and a <= hi and b >= lo)

    def step(i, j):
        return (span[j][0] - span[i][0]).days - third(span[i][1], span[j][0])

    def away(i, j):
        return (span[j][0] - span[i][1]).days - 1 - third(span[i][1], span[j][0])

    value, homes = {i: ("reise", "reise") for i in group}, []

    def size(r):
        return (span[r[-1]][1] - span[r[0]][0]).days + 1

    def dwelling(r):
        """same: one room or resident pet in three stays; changing: rooms seen in three stays, none twice; else nothing"""
        count = Counter(x for i in r for x in life.marks(i) if not life.travels(x) and life.only_here(x, ort))
        if any(n >= 3 for n in count.values()):
            return "same"
        inside = [i for i in r if any(x[0] == "raum" for x in life.marks(i))]
        return "changing" if len(inside) >= 3 and all(n == 1 for x, n in count.items() if x[0] == "raum") else "nothing"

    done = set()
    for r in runs(group, step, 14):                                  # weekly: E30-226
        if len(r) > 2 and size(r) > TWO_MONTHS and sum(map(step, r, r[1:])) / (len(r) - 1) <= WEEKLY:
            nights = any(span[i][1] > span[i][0] for i in r)
            value.update({i: ("daheim", "daheim") for i in r})
            done |= set(r)
            if nights:
                homes.append((r, False))
    for r in runs([i for i in group if i not in done], away, PAUSE):  # regular, not weekly, a third of the time or more
        if len(r) < 3 or size(r) <= HALF_YEAR or not any(span[i][1] > span[i][0] for i in r):
            continue
        share = sum((span[i][1] - span[i][0]).days + 1 for i in r) / (size(r) - third(span[r[0]][0], span[r[-1]][1]))
        if share < 1 / 3:
            continue
        kind = dwelling(r)
        done |= set(r)
        if kind == "same" and share >= 1 / 2:
            value.update({i: ("daheim", "daheim") for i in r})
            homes.append((r, False))
        else:
            value.update({i: ("offen", "reise" if kind == "changing" else "daheim") for i in r})
            homes.append((r, True))
    for r in runs([i for i in group if i not in done], step, 14):     # every second weekend in one dwelling
        if len(r) > 2 and size(r) > TWO_MONTHS and sum(map(step, r, r[1:])) / (len(r) - 1) <= FORTNIGHT \
                and any(span[i][1] > span[i][0] for i in r) and dwelling(r) == "same":
            value.update({i: ("offen", "reise") for i in r})
            homes.append((r, True))
    return value, homes


def work_out(stays, towns, answer=None):
    """-> list of (value, value after yes), set of homes (place, from, to, open)"""
    life = Life(stays, towns)
    ph = phases(life)
    n = len(stays)
    value = [None] * n
    homes = []
    since = date.fromisoformat(answer["seit"]) if answer and "seit" in answer else None
    place = answer["ort"] if since else None
    main = []        # (place, from, to) of the main homes for the 30 km question
    for k, p in enumerate(ph):
        final = k == len(ph) - 1
        told = final and place and life.near(place, p["ort"])
        sure = told or main_home_shows(life, ph, k)
        for i in p["stays"]:
            value[i] = ("daheim", "daheim") if sure else ("offen", "offen")
        start = since if told else p["days"][0]
        homes.append([p["ort"], start, None if final else p["days"][-1], not sure])
        main.append((p["ort"], date.min if k == 0 else p["days"][0], date.max if final else p["days"][-1]))
    if place and not ph:
        homes.append([place, since, None, False])
        main.append((place, since, date.max))

    def is_main(i):
        return any(life.near(stays[i]["ort"], o) and a <= life.span[i][1] and b >= life.span[i][0] for o, a, b in main)

    rest = []
    for i in range(n):
        if value[i]:
            continue
        if is_main(i):
            value[i] = ("daheim", "daheim")
        elif not life.own[i]:
            value[i] = ("offen", "offen")
        else:
            rest.append(i)
    areas = []
    for i in sorted(rest, key=lambda i: life.span[i][0]):
        for g in areas:
            if life.near(stays[g[0]]["ort"], stays[i]["ort"]):
                g.append(i)
                break
        else:
            areas.append([i])
    for g in areas:
        got, second = second_place(life, g, is_main)
        ort = stays[g[0]]["ort"]
        if not main and not second:      # no home known: more than two months in one go and half of the whole time in one town
            there = sum((life.span[i][1] - life.span[i][0]).days + 1 for i in g)
            if max((life.span[i][1] - life.span[i][0]).days + 1 for i in g) > TWO_MONTHS and there * 2 >= (life.last - life.first).days + 1:
                rooms = {x for i in g for x in life.marks(i) if x[0] == "raum"}
                if not (rooms and all(life.travels(x) for x in rooms)):
                    got = {i: ("offen", "offen") for i in g}
                    second = [(g, True)]
        for i, v in got.items():
            value[i] = v
        for r, is_open in second:
            a, b = min(life.days[r[0]]), life.span[r[-1]][1]
            for h in homes:             # the old main home goes on as second home without a break
                if not is_open and life.near(h[0], ort) and h[2] and 0 <= (a - h[2]).days <= STILL:
                    h[2] = b
                    a = None
                    break
            else:
                homes.append([ort, a, b, is_open])
                h = homes[-1]
            if h[2] and (life.last - h[2]).days <= STILL:
                h[2] = None
    return life, value, {(o, str(a), str(b) if b else None, bool(x)) for o, a, b, x in homes}


def label_shows(life, need, zeiten, homes):
    """the label "alltag" must agree with what one can see (step 2), so that no value is right only because of a label"""
    ph, stays, span = phases(life), life.stays, life.span
    for k, p in enumerate(ph):
        a, b = p["days"][0], p["days"][-1]
        on_end = max(sum(1 for d in p["days"] if x <= d < x + timedelta(5)) for x in p["days"])
        need(main_home_shows(life, ph, k) or (b - a).days >= ONE_MONTH and (on_end < 3 or len(p["days"]) >= 5), f"{p['ort']}: under a month in one go is a holiday, not everyday life")
        time = Counter()
        for i, (x, y) in enumerate(span):
            if life.own[i] and i not in p["stays"]:
                time[stays[i]["ort"]] += max(0, (min(y, b) - max(x, a)).days + 1)
        mine = (b - a).days + 1 - sum(time.values())
        for ort, n in time.items():
            need(n <= mine or any(life.near(h["ort"], ort) for h in homes) or life.near(ort, p["ort"]), f"{ort} has more time than the home {p['ort']}")
    end = max((max(life.days[i]), i) for i in range(len(stays)) if life.own[i])[1]
    if ph and stays[end]["art"] != "alltag":
        need((span[end][1] - span[end][0]).days < ONE_MONTH or zeiten[end] == "offen", "a month or more away and not back yet: must be open (E30-83)")
    if not ph:
        need(len(stays) > 1 or (life.last - life.first).days < ONE_MONTH or "offen" in zeiten, "one stay of a month or more and nothing else: must be open")
    order = sorted((i for i in range(len(stays)) if life.own[i] and stays[i]["art"] != "alltag"), key=lambda i: span[i][0])
    for i in order:              # an arrival counts only if one was seen elsewhere since the last stay
        before = [j for j in order if span[j][1] < span[i][0] and stays[j]["ort"] == stays[i]["ort"]]
        if before:
            need(any(span[before[-1]][1] < d < span[i][0] and stays[j]["ort"] != stays[i]["ort"] for j, ds in enumerate(life.days) if life.own[j] for d in ds)
                 or any(not life.own[j] and span[before[-1]][1] < span[j][0] < span[i][0] for j in range(len(stays)))   # one stay with sent photos in it
                 or (span[i][0] - span[before[-1]][1]).days > PAUSE, f"arrival {stays[i]['ort']} {stays[i]['von']} cannot be seen")


def blind(stays):
    out = copy.deepcopy(stays)
    for s in out:
        s["bilder"].update(innen=0.0, raeume=[], tiere=[])
    return out


def check_case(c, towns, bad, others):
    def need(ok, text):
        if not ok:
            bad.append(f'{c.get("id")}: {text}')
        return ok

    if not need(set(c) - {"zwilling"} == {"id", "gruppe", "titel", "regeln", "aufenthalte", "soll", "grund"}, "keys"):
        return 0
    need(re.fullmatch(r"[A-Z]\d\d", c["id"]) and c["gruppe"] in GROUPS and c["titel"] and len(c["grund"]) > 14, "id, group, title or reason")
    need(c["regeln"] and all(re.fullmatch(r"E30-\d+", r) for r in c["regeln"]), "rules")
    stays, soll = c["aufenthalte"], c["soll"]
    for s in stays:
        b = s.get("bilder", {})
        if not need(set(s) == {"ort", "von", "bis", "alle", "je", "art", "bilder"} and s["ort"] in towns and s["art"] in KINDS and s["alle"] >= 1
                    and 1 <= s["je"] <= 14 and s["von"] <= s["bis"] <= "2026-12-29" and set(b) - {"fremd"} == {"innen", "raeume", "tiere"}
                    and 0 <= b["innen"] <= 1 and 0 <= b.get("fremd", 0) <= 1 and (s["art"] == "fremd") == (b.get("fremd", 0) == 1), f"stay {s}"):
            return 0
    if not need(set(soll) in ({"ohne"}, {"ohne", "mit"}), "soll"):
        return 0
    life = Life(stays, towns)
    photos = [len(d) * s["je"] for d, s in zip(life.days, stays)]
    if not need(all(photos), f"stay without a photo {[i for i, n in enumerate(photos) if not n]}"):
        return 0
    for name, part in soll.items():
        answer = part if name == "mit" else None
        extra = {"ort"} | ({"seit"} if part.get("ort") != "keins" else set()) if answer else set()
        if not need(set(part) - {"bei_ja"} == {"zuhause", "zeiten"} | extra and len(part["zeiten"]) == len(stays), f"{name}: keys"):
            continue
        _, value, homes = work_out(stays, towns, answer)
        for i, (v, got) in enumerate(zip(part["zeiten"], value)):
            need(v == got[0], f'{name}[{i}] {stays[i]["ort"]} {stays[i]["von"]}: file {v}, rule {got[0]}')
            if v == "reise":
                need(photos[i] >= 5 and stays[i]["alle"] <= 3, f"{name}[{i}]: under five photos or pauses, no single trip (E30-110)")
        yes = part.get("bei_ja", part["zeiten"])
        for i, (v, got) in enumerate(zip(yes, value)):
            need(v == got[1], f"{name}[{i}] after yes: file {v}, rule {got[1]}")
        need(("bei_ja" in part) == any(a != b for a, b in value), f"{name}: bei_ja")
        told = {(h["ort"], h["von"], h["bis"], h.get("offen", False)) for h in part["zuhause"]}
        need(told == homes and len(told) == len(part["zuhause"]), f"{name} homes: file {sorted(told - homes, key=str)}, rule {sorted(homes - told, key=str)}")
        # what pictures may never do: turn a sure day at home into a trip, or a sure trip into a day at home
        _, plain, _ = work_out(blind(stays), towns, answer)
        for i, (a, b) in enumerate(zip(plain, value)):
            need((a[0], b[0]) not in {("daheim", "reise"), ("daheim", "offen"), ("reise", "daheim")} and (a[1], b[1]) not in {("daheim", "offen"), ("reise", "daheim")},
                 f"{name}[{i}]: pictures turn {a} into {b}")
    label_shows(life, need, soll["ohne"]["zeiten"], soll["ohne"]["zuhause"])
    # nothing near the 30 km edge without saying so
    ph = {stays[i]["ort"] for i, s in enumerate(stays) if s["art"] == "alltag"}
    close = [km(towns[s["ort"]], towns[h]) for s in stays for h in ph if s["ort"] != h]
    said = re.search(r"near: (\d+) km", c["titel"])
    need(abs(min(close) - int(said[1])) <= 1.5 if said else not close or min(close) > 60, f"distance {min(close, default=0):.0f} km")
    # three stays of up to three days within a year may go to a place album (E30-50): the rule must be named, and only then
    short = defaultdict(list)
    after = soll["ohne"].get("bei_ja", soll["ohne"]["zeiten"])
    for i, s in enumerate(stays):
        if after[i] == "reise" and (life.span[i][1] - life.span[i][0]).days < 3:
            short[s["ort"]].append(life.span[i][0])
    routine = any((x[k + 2] - x[k]).days <= 365 for x in map(sorted, short.values()) for k in range(len(x) - 2))
    need(routine == ("E30-50" in c["regeln"]), f"short stays within a year: {routine}, but rules {c['regeln']}")
    if "zwilling" in c:
        t = c["zwilling"]
        o = others.get(t["id"])
        if need(o and set(t) == {"id", "gleich", "wert"} and o["id"] != c["id"], "twin"):
            def times(x):
                return [(s["ort"], s["von"], s["bis"], s["alle"], s["je"]) for s in x["aufenthalte"]]

            def pictures(x):
                return {k for s in x["aufenthalte"] if s["art"] != "alltag" for k in s["bilder"]["raeume"] + s["bilder"]["tiere"] if not k.startswith("hotel")}

            def values(x):
                z = x["soll"]["ohne"]
                full = list(zip(z["zeiten"], z.get("bei_ja", z["zeiten"])))
                return full if t["gleich"] == "zeiten" else {v for v, s in zip(full, x["aufenthalte"]) if s["art"] != "alltag"}
            need(times(c) == times(o) if t["gleich"] == "zeiten" else pictures(c) == pictures(o) and times(c) != times(o), "twin differs in the wrong thing")
            if t["gleich"] == "zeiten":
                need([s["bilder"] for s in c["aufenthalte"]] != [s["bilder"] for s in o["aufenthalte"]], "twin has the same pictures")
            need((values(c) == values(o)) == (t["wert"] == "gleich"), "twin: values equal or not")
    return sum(photos)


def check(data):
    bad, sizes = [], {}
    if set(data) != {"schema", "orte", "faelle"} or data["schema"] != "a274-zuhause-bilder/1":
        return ["file: schema"], sizes
    for k, t in data["orte"].items():
        if set(t) != {"name", "lat", "lon", "zone", "land"} or not (-90 < t["lat"] < 90 and -180 < t["lon"] < 180) or not ZoneInfo(t["zone"]):
            bad.append(f"town {k}")
    others = {c["id"]: c for c in data["faelle"]}
    if len(others) != len(data["faelle"]):
        bad.append("double id")
    for g in GROUPS:
        n = [c for c in data["faelle"] if c["gruppe"] == g]
        if len(n) < 2 or not any("zwilling" in c for c in n):
            bad.append(f"group {g}: too few cases or no twin")
    for c in data["faelle"]:
        sizes[c["id"]] = check_case(c, data["orte"], bad, others)
    return bad, sizes


def probe(data):
    """one wrong value at a time; returns planted per kind and the ones not caught"""
    planted, missed = Counter(), []
    others = {c["id"]: c for c in data["faelle"]}
    flip = {"daheim": ["reise", "offen"], "reise": ["daheim", "offen"], "offen": ["daheim", "reise"]}
    for c in data["faelle"]:
        plans = []
        trip = next((s["ort"] for s, v in zip(c["aufenthalte"], c["soll"]["ohne"]["zeiten"]) if v == "reise"), None)
        for name, part in c["soll"].items():
            for key in ("zeiten", "bei_ja"):
                for i, v in enumerate(part.get(key, [])):
                    plans += [(f"value {key}", f"{name}[{i}]={w}", lambda d, n=name, k=key, i=i, w=w: d["soll"][n][k].__setitem__(i, w)) for w in flip[v]]
            for j, h in enumerate(part["zuhause"]):
                plans.append(("home left out", f"{name} {j}", lambda d, n=name, j=j: d["soll"][n]["zuhause"].pop(j)))
                later = str(date.fromisoformat(h["von"]) + timedelta(1))
                plans.append(("home a day later", f"{name} {j}", lambda d, n=name, j=j, x=later: d["soll"][n]["zuhause"][j].__setitem__("von", x)))
                plans.append(("home ends or not", f"{name} {j}", lambda d, n=name, j=j, h=h: d["soll"][n]["zuhause"][j].__setitem__("bis", None if h["bis"] else "2025-12-01")))
                plans.append(("home sure or open", f"{name} {j}", lambda d, n=name, j=j, h=h: d["soll"][n]["zuhause"][j].__setitem__("offen", not h.get("offen", False))))
            if trip and trip not in {h["ort"] for h in part["zuhause"]}:
                plans.append(("holiday town as home", name, lambda d, n=name: d["soll"][n]["zuhause"].append({"ort": trip, "von": "2025-01-01", "bis": None})))
        for i, s in enumerate(c["aufenthalte"]):
            if s["art"] not in ("alltag", "fremd") and c["soll"]["ohne"]["zeiten"][i] == "reise":
                plans.append(("trip labelled as everyday life", f"{i}", lambda d, i=i: d["aufenthalte"][i].__setitem__("art", "alltag")))
        if "zwilling" in c:
            t = c["zwilling"]
            plans.append(("twin claim", "", lambda d, t=t: d["zwilling"].__setitem__("wert", "anders" if t["wert"] == "gleich" else "gleich")))
            if t["gleich"] == "zeiten" and t["wert"] == "anders":
                def swap(d, o=others[t["id"]]):
                    for a, b in zip(d["aufenthalte"], o["aufenthalte"]):
                        a["bilder"] = copy.deepcopy(b["bilder"])
                    d.pop("zwilling")
                plans.append(("pictures of the twin", "", swap))
        for kind, label, plant in plans:
            wrong = copy.deepcopy(c)
            plant(wrong)
            found = []
            check_case(wrong, data["orte"], found, others)
            planted[kind] += 1
            if not found:
                missed.append(f'{c["id"]} {kind} {label}')
    return planted, missed


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    data = json.loads(Path(args[0] if args else Path(__file__).with_name("faelle.json")).read_text(encoding="utf-8"))
    bad, sizes = check(data)
    for line in bad:
        print("WRONG", line)
    heads = ["cases", "stays", "photos", "daheim", "reise", "offen", "yes:daheim", "yes:reise", "yes:offen"]
    table = defaultdict(Counter)
    for c in data["faelle"]:
        row, z = table[c["gruppe"]], c["soll"]["ohne"]
        row.update(cases=1, stays=len(c["aufenthalte"]), photos=sizes.get(c["id"], 0))
        row.update(z["zeiten"])
        row.update("yes:" + v for v in z.get("bei_ja", z["zeiten"]))
    print(f'{"group":15}' + "".join(f"{h:>11}" for h in heads))
    for g in GROUPS + ["all"]:
        row = sum(table.values(), Counter()) if g == "all" else table[g]
        print(f"{g:15}" + "".join(f"{row[h]:11}" for h in heads))
    moved = Counter()
    for c in data["faelle"]:
        a, b = work_out(c["aufenthalte"], data["orte"])[1], work_out(blind(c["aufenthalte"]), data["orte"])[1]
        for x, y in {(y, x) for x, y in zip(a, b) if x != y}:
            moved[f"{x[0]}/{x[1]} -> {y[0]}/{y[1]}"] += 1
    print("cases in which the pictures change a value (without pictures -> with, now/after yes):", dict(moved))
    if "--probe" in sys.argv:
        planted, missed = probe(data)
        print(f"probe: {sum(planted.values())} wrong values planted, {sum(planted.values()) - len(missed)} caught", dict(planted))
        for m in missed:
            print("MISSED", m)
        bad += missed
    print("RED" if bad else "GREEN", len(data["faelle"]), "cases")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

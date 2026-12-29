"""Independent check of faelle.json (A249). Standard library only, no app code.

python3 pruefe.py [file]          check the file, print counts, exit 1 on any error
python3 pruefe.py --probe [file]  plant one wrong value at a time; every one must be caught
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

GROUPS = ["no-home", "rare-home", "short-library", "move", "before-move",
          "second-home", "long-stay", "clock", "sizes", "ten-towns"]
KINDS = {"alltag", "urlaub", "besuch", "auszeit", "zweitwohnung", "unterwegs", "fehler"}
VALUES = {"reise", "daheim", "offen"}
HOME_KM, FAR_KM, NEAR_HOLIDAY_KM, YEAR = 30, 150, 300, 365


def km(a, b):
    p, q = radians(a["lat"]), radians(b["lat"])
    h = sin((q - p) / 2) ** 2 + cos(p) * cos(q) * sin(radians(b["lon"] - a["lon"]) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))


def photo_days(stays):
    """Per stay the days that keep their photos: a later stay replaces every earlier one between von and bis."""
    spans = [(date.fromisoformat(s["von"]), date.fromisoformat(s["bis"])) for s in stays]
    out = []
    for i, (s, (a, b)) in enumerate(zip(stays, spans)):
        days = [a + timedelta(n) for n in range(0, (b - a).days + 1, s["alle"])]
        out.append([d for d in days if not any(x <= d <= y for x, y in spans[i + 1:])])
    return spans, out


def check_case(c, towns, bad):
    def need(ok, text):
        if not ok:
            bad.append(f'{c.get("id")}: {text}')
        return ok

    if not need(set(c) == {"id", "gruppe", "titel", "regeln", "aufenthalte", "soll", "grund"}, "keys"):
        return 0
    need(re.fullmatch(r"[A-Z]\d\d", c["id"]), "id")
    need(c["gruppe"] in GROUPS, "group")
    need(c["regeln"] and all(re.fullmatch(r"E30-\d+", r) for r in c["regeln"]), "rules")
    need(len(c["grund"]) > 20 and c["titel"], "reason or title")
    stays, soll = c["aufenthalte"], c["soll"]
    for s in stays:
        if not need(set(s) == {"ort", "von", "bis", "alle", "je", "art"} and s["ort"] in towns and s["art"] in KINDS
                    and isinstance(s["alle"], int) and s["alle"] >= 1 and isinstance(s["je"], int) and 1 <= s["je"] <= 14
                    and date.fromisoformat(s["von"]) <= date.fromisoformat(s["bis"]), f"stay {s}"):
            return 0
    if not need(set(soll) in ({"ohne"}, {"ohne", "mit"}) and set(soll["ohne"]) == {"zuhause", "zeiten"}, "soll"):
        return 0
    spans, days = photo_days(stays)
    photos = [len(d) * s["je"] for d, s in zip(days, stays)]
    need(all(photos), f"stay without a photo {photos}")
    dist = lambda a, b: km(towns[a], towns[b])
    life = sorted((i for i, s in enumerate(stays) if s["art"] == "alltag"), key=lambda i: spans[i][0])
    normal = [i for i, s in enumerate(stays) if s["art"] != "fehler"]
    need(all(max(d) <= date(2026, 12, 29) for i in normal for d in [days[i]] if d), "photo in the future")

    # phases of everyday life: neighbours in one town are one phase
    phases = []
    for i in life:
        if phases and phases[-1]["ort"] == stays[i]["ort"]:
            phases[-1]["bis"] = max(phases[-1]["bis"], spans[i][1])
            phases[-1]["stays"].append(i)
        else:
            phases.append({"ort": stays[i]["ort"], "von": spans[i][0], "bis": spans[i][1], "stays": [i]})
    for a, b in zip(phases, phases[1:]):
        need(a["bis"] < b["von"], "two homes at one time")
    mit = soll.get("mit")
    home = None
    if mit:
        home = mit["ort"]
        need(set(mit) == ({"ort", "zeiten"} if home == "keins" else {"ort", "seit", "zeiten"}), "mit keys")
        need(home == "keins" or home in towns, "mit town")
    since = date.fromisoformat(mit["seit"]) if mit and "seit" in mit else None
    if since:
        if phases:
            need(phases[-1]["ort"] == home, "answer is not the last home of the life")
            if len(phases) == 1:
                need(since <= phases[0]["von"], "moved in after the first day at home")
            else:
                need(since == phases[-1]["von"], "moved in on another day than the life says")
        else:
            need(since <= min(a for a, _ in (spans[i] for i in normal)), "moved in after the first photo")

    # distances: nothing near the 30 km edge, exceptions are named in the title
    near = re.search(r"near: (\d+) km", c["titel"])
    homes_all = {p["ort"] for p in phases} | ({home} if home and home != "keins" else set())
    closest = [dist(s["ort"], h) for s in stays for h in homes_all if s["ort"] != h]
    if near:
        need(abs(min(closest) - int(near[1])) <= 2 and min(closest) >= 40, f"near {min(closest):.0f}")
    elif closest:
        need(min(closest) > FAR_KM, f"only {min(closest):.0f} km from a home")

    # the home at the end
    allowed = soll["ohne"]["zuhause"]
    v0 = soll["ohne"]["zeiten"]
    need(allowed and len(set(allowed)) == len(allowed) and all(z == "keins" or z in towns for z in allowed), "zuhause")
    open_towns = {s["ort"] for s, v in zip(stays, v0) if v == "offen" and s["art"] not in ("fehler", "zweitwohnung")}
    for z in allowed:
        need(z == "keins" or z in {p["ort"] for p in phases} | open_towns, f"{z} is only a holiday town (E30-172)")
    if phases:
        need(phases[-1]["ort"] in allowed, "last home of the life is missing in zuhause")
        n = len({d for i in phases[-1]["stays"] for d in days[i]})
        need(n >= 5 or len(allowed) > 1, f"{n} photo days are no proof of a home")
    else:
        need("keins" in allowed, "nobody lives here, keins is missing")

    def elsewhere(town, lo, hi):
        return any(lo < d < hi for i in normal if stays[i]["ort"] != town for d in days[i])

    newest = max((max(days[i]), i) for i in normal if days[i])[1]
    for name, part in soll.items():
        vals = part["zeiten"]
        if not need(len(vals) == len(stays) and set(vals) <= VALUES, f"{name}: zeiten"):
            continue
        for i, (s, v) in enumerate(zip(stays, vals)):
            tag = f'{name}[{i}] {s["ort"]} {s["von"]} = {v}'
            if v == "offen":
                continue
            a, b = spans[i]
            # homes of that time, from the life and, from the move-in day on, from the answer
            if s["art"] == "fehler":
                here = {home if home not in (None, "keins") else phases[-1]["ort"]}
            elif name == "mit" and since and (a >= since or not phases):
                here = {home}
            elif s["art"] == "alltag":
                here = {s["ort"]}
            else:
                here = {p["ort"] for p in phases if p["von"] <= b and p["bis"] >= a}
                if not here:
                    here = {p["ort"] for p in phases if p["bis"] < a} and {[p["ort"] for p in phases if p["bis"] < a][-1]}
                    here |= {p["ort"] for p in phases if p["von"] > b and not here}
            away = [dist(s["ort"], h) for h in here]
            if v == "daheim":
                need(away and min(away) <= HOME_KM, f"{tag}, but it is not at the home of that time {sorted(here)}")
                if name == "ohne" and s["art"] == "alltag":
                    n = len({d for j in life if stays[j]["ort"] == s["ort"] for d in days[j]})
                    need(n >= 5, f"{tag}: only {n} photo days there, cannot be sure")
                    k = next(k for k, p in enumerate(phases) if i in p["stays"])
                    if 0 < k < len(phases) - 1 and phases[k - 1]["ort"] == phases[k + 1]["ort"]:
                        need((phases[k + 1]["von"] - phases[k]["von"]).days > YEAR, f"{tag}: up to a year with a return is time away (E30-83)")
            else:
                need(not away or min(away) > HOME_KM, f"{tag}, but it is at the home of that time {sorted(here)}")
                need(photos[i] >= 5, f"{tag}: {photos[i]} photos are no trip (E30-110 no. 6)")
                limit = 3 if away and min(away) < NEAR_HOLIDAY_KM else 4
                need(s["alle"] <= limit, f"{tag}: pauses may part the stay (E30-110 no. 5, E30-91 R3)")
                if s["art"] == "auszeit":
                    need((b - a).days < YEAR, f"{tag}: longer than a year is living there (E30-83)")
                    if name == "ohne":
                        there = [d for j in life for d in days[j]]
                        need(any(d < a for d in there) and any(d > b for d in there), f"{tag}: no return visible")
                if name == "ohne":
                    for k, p in enumerate(phases):
                        if p["ort"] != s["ort"]:
                            continue
                        pd = [d for j in p["stays"] for d in days[j]]
                        if min(pd) > b:
                            need(elsewhere(s["ort"], b, min(pd)), f"{tag}: nothing between the visit and the move, undecidable")
                        if max(pd) < a:
                            need(elsewhere(s["ort"], max(pd), a), f"{tag}: nothing between everyday life and the visit, undecidable")
                            if i == newest:
                                need((a - phases[-1]["von"]).days > YEAR, f"{tag}: newest photos at the old home within a year, undecidable")
        if mit:
            for i, (x, y) in enumerate(zip(v0, mit["zeiten"])):
                need("offen" in (x, y) or x == y, f"stay {i}: {x} before and {y} after the right answer")
    # three stays of up to three days in one town within a year may go to a place album: the rule must be named
    short = defaultdict(list)
    for i, s in enumerate(stays):
        if s["art"] not in ("alltag", "fehler") and (spans[i][1] - spans[i][0]).days < 3:
            short[s["ort"]].append(spans[i][0])
    routine = any((x[k + 2] - x[k]).days <= YEAR for x in map(sorted, short.values()) for k in range(len(x) - 2))
    need(routine == ("E30-50" in c["regeln"]), f"short stays within a year: {routine}, but rules {c['regeln']}")
    if c["gruppe"] == "sizes":
        want = int(re.search(r"about ([\d,]+) photos", c["titel"])[1].replace(",", ""))
        need(abs(sum(photos) - want) <= want * 0.1, f"{sum(photos)} photos instead of {want}")
    return sum(photos)


def check(data):
    bad, sizes = [], {}
    if set(data) != {"schema", "orte", "faelle"} or data["schema"] != "a249-zuhause/1":
        return ["file: schema"], sizes
    for k, t in data["orte"].items():
        if set(t) != {"name", "lat", "lon", "zone", "land"} or not (-90 < t["lat"] < 90 and -180 < t["lon"] < 180) \
                or not re.fullmatch("[A-Z]{2}", t["land"]) or not ZoneInfo(t["zone"]):
            bad.append(f"town {k}")
    ids = [c["id"] for c in data["faelle"]]
    if len(set(ids)) != len(ids):
        bad.append("double id")
    if {c["gruppe"] for c in data["faelle"]} != set(GROUPS):
        bad.append("a group is missing")
    for c in data["faelle"]:
        sizes[c["id"]] = check_case(c, data["orte"], bad)
    return bad, sizes


def probe(data):
    """One wrong value at a time in a copy; returns (planted, not caught)."""
    planted, missed = 0, []
    for n, c in enumerate(data["faelle"]):
        variants = []
        for part in c["soll"]:
            for i, v in enumerate(c["soll"][part]["zeiten"]):
                if v != "offen":
                    variants.append((f"{part}[{i}]", lambda d, part=part, i=i, v=v:
                                     d["soll"][part]["zeiten"].__setitem__(i, "daheim" if v == "reise" else "reise")))
        for i, both in enumerate(zip(*(part["zeiten"] for part in c["soll"].values()))):
            if len(both) == 2 and "offen" not in both:
                def flip(d, i=i, v=both[0]):
                    for part in d["soll"].values():
                        part["zeiten"][i] = "daheim" if v == "reise" else "reise"
                variants.append((f"both[{i}]", flip))
        trip = next((s["ort"] for s, v in zip(c["aufenthalte"], c["soll"]["ohne"]["zeiten"]) if v == "reise" and
                     s["ort"] not in {x["ort"] for x in c["aufenthalte"] if x["art"] == "alltag"}), None)
        if trip:
            variants.append(("zuhause", lambda d: d["soll"]["ohne"].__setitem__("zuhause", [trip])))
        if len({s["ort"] for s in c["aufenthalte"] if s["art"] == "alltag"}) > 1 and "seit" in c["soll"].get("mit", {}):
            later = (date.fromisoformat(c["soll"]["mit"]["seit"]) + timedelta(1)).isoformat()
            variants.append(("seit", lambda d: d["soll"]["mit"].__setitem__("seit", later)))
        for label, plant in variants:
            wrong = copy.deepcopy(c)
            plant(wrong)
            found = []
            check_case(wrong, data["orte"], found)
            planted += 1
            if not found:
                missed.append(f'{c["id"]} {label}')
    return planted, missed


def main():
    args = [a for a in sys.argv[1:] if a != "--probe"]
    data = json.loads(Path(args[0] if args else Path(__file__).with_name("faelle.json")).read_text(encoding="utf-8"))
    bad, sizes = check(data)
    for line in bad:
        print("WRONG", line)
    table = defaultdict(Counter)
    for c in data["faelle"]:
        row = table[c["gruppe"]]
        row["cases"] += 1
        row["stays"] += len(c["aufenthalte"])
        row["photos"] += sizes.get(c["id"], 0)
        for part in c["soll"]:
            for v in c["soll"][part]["zeiten"]:
                row[f"{part} {v}"] += 1
        row["home sure"] += len(c["soll"]["ohne"]["zuhause"]) == 1
    heads = ["cases", "stays", "photos", "home sure"] + [f"{p} {v}" for p in ("ohne", "mit") for v in ("reise", "daheim", "offen")]
    print(f'{"group":14}' + "".join(f"{h:>13}" for h in heads))
    for g in GROUPS + ["all"]:
        row = sum(table.values(), Counter()) if g == "all" else table[g]
        print(f"{g:14}" + "".join(f"{row[h]:13}" for h in heads))
    if "--probe" in sys.argv:
        planted, missed = probe(data)
        print(f"probe: {planted} wrong values planted, {planted - len(missed)} caught")
        for m in missed:
            print("MISSED", m)
        bad += missed
    print("RED" if bad else "GREEN", len(data["faelle"]), "cases")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

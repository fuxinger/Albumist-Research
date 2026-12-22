"""Predeclared R-M5 witnesses; synthetic only, never native evidence.

The plan is deliberately handwritten, not inferred from proposals or ring
output. Enable only the declared main areas; harness must confirm the
home, trip, chronology and actual matching-album context before comparison.
"""
import json

TRIP = tuple("s-t%02d" % i for i in range(10))
HOME = ("s-h0", "s-h1")
OTHER = ("s-ignored", "s-excluded", "s-both", "s-outside")


def build(app_commit, mode):
    if mode not in ("trips", "trips-months", "none"):
        raise ValueError("unsupported controlled mode")
    home = dict(lat=48.0, lon=11.0, city="s-home", country="s-land1")
    away = dict(lat=41.0, lon=12.0, city="s-away", country="s-land2")
    assets = []
    def add(key, timestamp, place, ignored=False, excluded=False):
        assets.append(dict(id=key, kind="photo", subtypes=[],
                           captured_at=timestamp, offset_minutes=120,
                           location=place, ignored=ignored, excluded=excluded))
    for i, key in enumerate(TRIP):
        add(key, "2024-06-%02dT%02d:00:00Z" % (4+i//5, 6+2*(i%5)), away)
    for i, key in enumerate(HOME):
        add(key, "2024-06-%02dT09:00:00Z" % (1+7*i), home)
    add(OTHER[0], "2024-06-01T10:00:00Z", home, ignored=True)
    add(OTHER[1], "2024-06-01T11:00:00Z", home, excluded=True)
    add(OTHER[2], "2024-06-01T12:00:00Z", home, ignored=True, excluded=True)
    add(OTHER[3], "2023-06-01T09:00:00Z", home)
    active = [] if mode == "none" else ["trips"]
    if mode == "trips-months":
        active.append("months")
    fixture = dict(schema="a137-library/1", data_class="synthetic", calendar="gregorian",
                   provenance=dict(seed="1", app_commit=app_commit, generator_blob="0"*40,
                                   fixture_blob="0"*40, profile="handwritten"),
                   settings=dict(scope_year=2024, trips=True, cities=False,
                                 months="months" in active, home_album=False, main_areas=active),
                   assets=assets, albums=[],
                   truth=dict(home_assets=list(HOME+OTHER), home_cities=["s-home"],
                              home_country="s-land1", confirmed_home_assets=list(HOME),
                              episodes=[dict(id="s-e1", start="2024-06-04", end="2024-06-05",
                                             destination=away, members=list(TRIP),
                                             purpose="vacation", answer="none")]))
    requirements = {key: [] for key in TRIP+HOME+OTHER}
    if "trips" in active:
        for key in TRIP:
            requirements[key].append("trips")
    if "months" in active:
        for key in TRIP+HOME:
            requirements[key].append("months")
    return fixture, requirements


def controls(mode):
    """Fixed membership and ring observations, not generated from the app."""
    if mode == "none":
        return dict(memberships={}, counted=[], sorted_ids=[], not_sorted=[],
                    counts=dict(ring_total=0, ring_sorted=0, ring_unsorted=0))
    if mode == "trips":
        return dict(memberships={"trips": list(TRIP)}, counted=list(TRIP),
                    sorted_ids=list(TRIP), not_sorted=[],
                    counts=dict(ring_total=10, ring_sorted=10, ring_unsorted=0))
    if mode == "trips-months":
        # E30-90 (5), E30-92 T2-F2: the trip album alone sorts a trip photo; the month
        # album alone does not. Five photos lie in each, so both halves are witnessed.
        return dict(memberships={"trips": list(TRIP[:5]), "months": list(HOME+TRIP[5:])},
                    counted=list(TRIP+HOME), sorted_ids=list(HOME+TRIP[:5]),
                    not_sorted=list(TRIP[5:]),
                    counts=dict(ring_total=12, ring_sorted=7, ring_unsorted=5))
    raise ValueError("unsupported controlled mode")


def canonical(fixture):
    return json.dumps(fixture, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

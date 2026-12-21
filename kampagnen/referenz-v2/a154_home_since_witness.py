"""Synthetic A154 decision witnesses, independent of the native detector."""

import json
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo


START = date(2022, 1, 1)
AWAY_START = date(2022, 6, 1)
DAY = timedelta(days=1)


def wall_day(day, hour, zone):
    """Construct an observation at an explicitly local calendar time."""
    local = datetime.combine(day, time(hour), zone)
    return local.astimezone(ZoneInfo("UTC")).astimezone(zone).date()


def return_case(name, inclusive_days, expected_date, source):
    last_away = AWAY_START + (inclusive_days - 1) * DAY
    returned = last_away + DAY
    span = (last_away - AWAY_START).days
    for zone in (ZoneInfo("UTC"), ZoneInfo("Europe/Berlin")):
        for hour in (0, 12, 23):
            first = wall_day(AWAY_START, hour, zone)
            last = wall_day(last_away, hour, zone)
            back = wall_day(returned, hour, zone)
            observed_span = (last - first).days
            proposed = back if observed_span > 365 else START
            assert observed_span == span and proposed == expected_date
    return dict(case=name, source=source, first_away=AWAY_START.isoformat(),
                last_away=last_away.isoformat(), return_day=returned.isoformat(),
                inclusive_away_days=inclusive_days, first_to_last_days=span,
                proposed_day=expected_date.isoformat(), proposed_month=expected_date.isoformat()[:7])


def sparse_home_case():
    away_offsets = {day for start in range(10, 331, 40) for day in range(start, start + 8)}
    years = []
    for year in range(2019, 2026):
        first = date(year, 1, 1)
        away = [first + offset * DAY for offset in sorted(away_offsets)]
        home = [first + offset * DAY for offset in range(0, 365, 30) if offset not in away_offsets]
        away_months = {d.month for d in away}
        home_months = {d.month for d in home}
        assert len(away_months) > len(home_months)
        years.append(dict(year=year, away_months=len(away_months), home_months=len(home_months)))
    assert away[-1] == date(2025, 12, 4)
    assert next(d for d in home if d > away[-1]) == date(2025, 12, 27)
    return dict(case="z289-sparse-home", months_observed=years,
                proposed_strictly_after=away[-1].isoformat(),
                first_observed_home_day_after=next(d for d in home if d > away[-1]).isoformat(),
                exact_proposed_day=None)


def boundary_case():
    cutoff = date(2024, 7, 1)
    # One asset just before the confirmed date is a role probe. It does not
    # itself constitute a qualifying trip.
    june = {f"june-holiday-{i:02}": date(2024, 6, 10) + (i // 3) * DAY for i in range(12)}
    june["june-30-role-probe"] = cutoff - DAY
    july = {f"july-home-{i:02}": cutoff + (i // 3) * DAY for i in range(12)}
    unrelated = [f"third-place-{i:02}" for i in range(12)]
    declared = june | july
    actual_home = {name for name, day in declared.items() if day >= cutoff}
    holiday = sorted(name for name in june if name.startswith("june-holiday-"))
    assert actual_home == set(july) and "june-30-role-probe" not in actual_home
    assert "july-home-00" in actual_home and not actual_home.intersection(holiday)
    assert set(unrelated).isdisjoint(declared) and len(holiday) == 12
    assert all(day >= date(2024, 1, 1) for day in june.values())  # false early override loses the episode
    assert all(day < date(2024, 9, 1) for day in july.values())  # false late override misses the home role
    return dict(case="r9-confirmed-cutoff", confirmed_local_day=cutoff.isoformat(),
                photos_at_confirmed_place={key: day.isoformat() for key, day in sorted(declared.items())},
                expected_home_ids=sorted(actual_home), expected_earlier_holiday_ids=holiday,
                independent_trip_ids=unrelated, earlier_role_probe="june-30-role-probe",
                focal_qualifying_june_trips=1, focal_qualifying_july_trips=0)


def main():
    result = {
        "schema": "a154-home-since-witness/1",
        "data_class": "synthetic",
        "e30_83": [
            return_case("temporary-364", 364, START, "G4"),
            return_case("temporary-366", 366, START, "G4"),
            return_case("first-last-366", 367, date(2023, 6, 3), "control"),
        ],
        "e30_89": sparse_home_case(),
        "r9": boundary_case(),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""R3/R4: observation limits, not Albumist product thresholds."""


def home_days(library, dates, eligible):
    assets = {a['id']: a for a in library['assets']}
    return {dates[k] for k in set(library['truth']['home_assets']) & eligible
            if dates[k] is not None and assets[k]['location'] is not None
            and assets[k]['kind'] == 'photo' and not assets[k]['subtypes']}


def separated(left, right, observed_home_days):
    """A clean home photo strictly between planned episodes is separation evidence."""
    left, right = sorted((left, right), key=lambda x: (x['start'], x['end']))
    return any(left['end'] < d.isoformat() < right['start'] for d in observed_home_days)


def aliased_home_keys(library):
    """Only the four-place random-generator geocoder: home and planned away share a key.

    This cannot establish that an observed town album is the actual home town.
    No distance cutoff or exemption for genuine home albums is introduced.
    """
    if library['provenance']['profile'] != 'random-library':
        return set()
    return set(library['truth']['home_cities']) & {
        e['destination']['city'] for e in library['truth']['episodes']
        if e['purpose'] == 'vacation' and e['answer'] == 'none'}

"""Controlled E30-23/R-M5 single-visit stand-in witness, not native evidence."""
import rm5_eligibility_witness as base

TRIP_ALBUM = 's-trip-album'
DECOY_ALBUM = 's-unrelated-album'


def build(app_commit):
    """Independent plan: one clean visit; its trip album also serves places.

    Native use requires independently bound collection identities, complete
    membership inventory, controlled settings and actual applicable context.
    The v1 fixture alone does not encode album titles or folder paths.
    """
    fixture, requirements = base.build(app_commit, 'trips')
    fixture['settings'].update(cities=True, main_areas=['trips', 'cities'])
    for key in base.TRIP:
        requirements[key].append('cities')
    # The unrelated album is deliberately not an acceptable album for either area.
    links = {area: {key: [TRIP_ALBUM] for key in base.TRIP}
             for area in ('trips', 'cities')}
    return fixture, requirements, links


def project(fixture, requirements, links, inventory, *, complete):
    """Project actual membership through predeclared links, never app matches.

    None or unproven completeness means unmeasured. An absent album in a
    proven complete inventory is measured absent, not a missing export.
    Logical collection IDs must be mapped independently by the harness.
    """
    if complete is not True or inventory is None or links is None or requirements is None:
        return None
    if type(inventory) is not dict or type(links) is not dict:
        raise ValueError('invalid membership projection')
    ids = {a['id'] for a in fixture['assets']}
    active = {k for k in ('trips', 'cities', 'months')
              if fixture['settings'][k] and k in fixture['settings']['main_areas']}
    if type(requirements) is not dict or set(requirements) != ids:
        raise ValueError('incomplete requirements')
    if set(links) != active:
        raise ValueError('incomplete area links')
    def tokens(values):
        if (type(values) is not list or any(type(v) is not str or not v for v in values)
                or len(values) != len(set(values))):
            raise ValueError('invalid or duplicate IDs')
        return set(values)
    for required in requirements.values():
        if not tokens(required) <= active:
            raise ValueError('invalid requirements')
    observed = {}
    for album, members in inventory.items():
        if type(album) is not str or not album:
            raise ValueError('invalid album ID')
        observed[album] = tokens(members)
        if not observed[album] <= ids:
            raise ValueError('foreign asset')
    out = {}
    for area, by_asset in links.items():
        expected = {key for key, areas in requirements.items() if area in areas}
        if type(by_asset) is not dict or set(by_asset) != expected:
            raise ValueError('invalid asset links')
        covered = set()
        for asset, albums in by_asset.items():
            allowed = tokens(albums)
            if not allowed:
                raise ValueError('empty allowed album link')
            if any(asset in observed.get(album, ()) for album in allowed):
                covered.add(asset)
        out[area] = sorted(covered)
    return out

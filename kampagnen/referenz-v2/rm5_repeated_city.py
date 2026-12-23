"""E30-23: two separated visits; conditional controlled R-M5 witness."""
from copy import deepcopy
import rm5_eligibility_witness as base
from rm5_standin_witness import project

FIRST = base.TRIP
SECOND = tuple('s-v%02d' % i for i in range(10))
CITY = 's-city-album'
TRIPS = ('s-first-trip', 's-second-trip')


def build(app_commit):
    """Only use when both trips and an independent city album qualify.

    City switch on, same named destination, enough photos, controlled home
    and two distinct visits; actual collection roles must be bound beforehand.
    Since E30-90 (5) the trip album alone sorts its photos; since E30-116 there is no
    city album when all its photos lie in trips; one that exists stays.
    No numeric city threshold or general matching rule is inferred here.
    """
    f, req = base.build(app_commit, 'trips')
    f['settings'].update(cities=True, main_areas=['trips', 'cities'])
    by_id = {a['id']: a for a in f['assets']}
    for i, key in enumerate(SECOND):
        a = deepcopy(by_id[FIRST[i]])
        a.update(id=key, captured_at=a['captured_at'].replace('2024-06-', '2024-09-'))
        f['assets'].append(a)
    e = deepcopy(f['truth']['episodes'][0])
    e.update(id='s-e2', start='2024-09-04', end='2024-09-05', members=list(SECOND))
    f['truth']['episodes'].append(e)
    links = {'trips': {}, 'cities': {}}
    for group, album in zip((FIRST, SECOND), TRIPS):
        for key in group:
            req[key] = ['trips', 'cities']
            links['trips'][key] = [album]
            links['cities'][key] = [CITY]
    return f, req, links


def memberships(plan, inventory, *, context_verified, inventory_complete):
    if context_verified is not True:
        return None
    return project(*plan, inventory, complete=inventory_complete)

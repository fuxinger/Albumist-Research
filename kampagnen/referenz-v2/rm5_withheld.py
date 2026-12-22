"""Conditional R-M5 witness for a withheld place album (no new suggestion)."""
import rm5_eligibility_witness as base
from rm5_standin_witness import project

ALBUM = 's-existing-country'
DECOY = 's-unrelated'


def build(app_commit, existing):
    """Independent initial inventory, not inferred from the app's output.

    Requires verified withheld-place context: country-album creation disabled,
    no qualifying city or trip stand-in, and existing matching album role
    independently established. The v1 schema alone cannot express that context.
    Eligibility follows the controlled existing assignment, not a new proposal.
    """
    if type(existing) is not list or len(set(existing)) != len(existing) or not set(existing) <= set(base.TRIP):
        raise ValueError('invalid planned members')
    f, req = base.build(app_commit, 'trips')
    f['settings'].update(trips=False, cities=True, main_areas=['cities'])
    f['albums'] = [{'id': ALBUM, 'owner': 'user', 'members': existing[:]}]
    for key in req:
        req[key] = ['cities'] if key in existing else []
    links = {'cities': {key: [ALBUM] for key in existing}}
    return f, req, links


def memberships(plan, inventory, *, context_verified, inventory_complete, unchanged):
    # This witness is not a history model: an actual user edit needs a new plan.
    if context_verified is not True or unchanged is not True:
        return None
    return project(*plan, inventory, complete=inventory_complete)

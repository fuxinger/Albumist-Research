"""A141 r4 G2 plan preflight: independent synthetic actor itineraries, not an App gate."""
from collections import defaultdict
from hashlib import sha256
import reference as ref
from contract_policy import minimum_hours

# A generator design margin, not a product threshold or actual-world speed claim.
MARGIN_SECONDS=1800


def verify_travel(raw, assignment):
    """assignment maps every asset ID to independently planned actor and place IDs.

    Shared/imported pictures must have their own actor. Place IDs are physical
    generator locations, NOT the synthetic geocoder's answer (which may be null).
    """
    d=ref.load(raw); A={a['id']:a for a in d['assets']}
    ref.need(type(assignment) is dict and set(assignment)==set(A),'incomplete itinerary assignment')
    per_actor=defaultdict(list); unknown=0; failures=[]; checks=0
    for k,a in A.items():
        x=ref.obj(assignment[k],'actor place');ref.key(x['actor']);ref.key(x['place'])
        if a['captured_at'] is None or a['location'] is None:unknown+=1;continue
        per_actor[x['actor']].append((ref.timestamp(a['captured_at']),k,x['place'],a['location']))
    for actor,events in sorted(per_actor.items()):
        events.sort(key=lambda e:(e[0],e[1]))
        for (t1,k1,p1,z1),(t2,k2,p2,z2) in zip(events,events[1:]):
            if p1==p2:continue
            checks+=1
            elapsed=(t2-t1).total_seconds()
            required=minimum_hours(z1,z2)*3600+MARGIN_SECONDS
            if elapsed<required:failures.append(dict(actor=actor,from_id=k1,to_id=k2,elapsed_seconds=elapsed,minimum_with_margin_seconds=round(required,3)))
    return dict(schema='a141-travel-preflight/1',fixture_sha256=sha256(raw).hexdigest(),
                status='INVALID_GENERATOR' if failures else 'UNMEASURED' if unknown or not checks else 'PASS',
                checks=checks,unknown_assets=unknown,failures=failures,margin_seconds=MARGIN_SECONDS,not_a_gate=True)

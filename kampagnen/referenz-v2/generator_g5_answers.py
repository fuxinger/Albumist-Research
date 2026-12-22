"""G5/E30-59: explicit user-answer lifecycle witnesses, not native evidence."""
import generator_g4_years as g4
import reference as ref

STEPS = ('prompt', 'answer-no', 'settled', 'restart', 'settled', 'revoke-no', 'settled')
TARGET = 's-away'


def build(app_commit):
    raw, world = g4.build(app_commit, 'within')
    return raw, dict(schema='a148-g5-answers/1', world=world, target=TARGET,
                     steps=list(STEPS), data_class='synthetic')


def compare(raw, plan, observations, *, context_verified, complete):
    """Independent trace expectations; incomplete evidence is not a PASS.

    Context must establish actual matching target, qualifying visits, unchanged
    settings, stable analysis and complete visible proposal/answer inventories.
    Action records must be native observations of successful explicit actions.
    After revocation, do not prescribe trip grouping or a fresh question.
    """
    f = ref.load(raw)
    if (raw, plan) != build(f['provenance']['app_commit']):
        raise ValueError('invalid plan')
    g4.verify(raw, plan['world'])
    if context_verified is not True or complete is not True:
        return 'UNMEASURED'
    if not isinstance(observations, list) or len(observations) != len(STEPS):
        return 'UNMEASURED'
    if any(not isinstance(o, dict) or o.get('step') != step or o.get('target') != TARGET
           for step, o in zip(STEPS, observations)):
        return 'UNMEASURED'
    prompt, answer, first, restart, again, revoke, last = observations
    if prompt.get('shown') is False:
        return 'FINDING'
    if prompt.get('shown') is not True or any(o.get('executed') is not True
                                              for o in (answer, restart, revoke)):
        return 'UNMEASURED'
    needed = {k for e in f['truth']['episodes'] for k in e['members']}
    assets = {a['id'] for a in f['assets']}
    failures = []
    for o in (first, again, last):
        if type(o.get('visible_no')) is not bool or type(o.get('explicit_home_answer')) is not bool:
            return 'UNMEASURED'
    for o in (first, again):
        if not isinstance(o.get('travel_members'), list):
            return 'UNMEASURED'
        members = set(ref.unique(o['travel_members'], assets))
        failures.append(not o['visible_no'] or o['explicit_home_answer'] or not needed <= members)
    failures.append(last['visible_no'] or last['explicit_home_answer'])
    return 'FINDING' if any(failures) else 'PASS'

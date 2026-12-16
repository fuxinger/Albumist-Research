"""A148 R-M2/R-M3: additional measured v2 detail equality, no product gate."""
from collections import Counter


def measured_details(a, b):
    """Project already validated observations. Null/unknown is never measured empty."""
    findings, unknown = Counter(), Counter()
    checks = 0

    def compare(code, x, y, unavailable=False):
        nonlocal checks
        if unavailable or x is None or y is None:
            unknown[code] += 1
        else:
            checks += 1
            if x != y:
                findings[code] += 1

    def groups(field, key, fields):
        x, y = a[field], b[field]
        if x is None or y is None:
            unknown[field.upper()] += 1
            return
        x = {v[key]: v for v in x}; y = {v[key]: v for v in y}
        # Membership changes belong to the base comparison, not invented detail matches.
        if x.keys() != y.keys():
            unknown[field.upper()+'_UNMATCHED_GROUPS'] += 1
        for k in sorted(x.keys() & y.keys()):
            left, right = x[k], y[k]
            for f in fields:
                compare(field.upper()+'_'+f.upper(), left[f], right[f])
            if field == 'trip_details':
                kinds = (left['title_kind'], right['title_kind'])
                compare('TITLE_KIND', *kinds, unavailable='unknown' in kinds)
                if kinds == ('default', 'default'):
                    for f in ('title_country', 'title_year'):
                        compare(f.upper(), left[f], right[f])
                else:
                    unknown['TITLE_TEXT_NOT_EXPORTED'] += 1

    groups('trip_details', 'trip_key', ('city', 'country'))
    groups('question_details', 'question_key', ('city', 'country'))
    for field in ('country_folders', 'ring_ids'):
        left, right = a[field], b[field]
        if left is None or right is None:
            unknown[field.upper()] += 1
            continue
        if field == 'country_folders':
            # Exact folder keys and links, order not significant.
            compare('COUNTRY_FOLDERS', {v['key']: frozenset(v['trip_keys']) for v in left},
                    {v['key']: frozenset(v['trip_keys']) for v in right})
        else:
            for k in ('counted', 'sorted', 'not_sorted'):
                compare('RING_IDS_'+k.upper(), frozenset(left[k]), frozenset(right[k]))
    return dict(checks=checks, findings=dict(sorted(findings.items())), unknown=dict(sorted(unknown.items())),
                status='FINDING' if findings else 'UNMEASURED' if unknown or not checks else 'PASS')


def pair(raw1, raw2, a, b, *, mode, expected_app_commit, context):
    """Validate both original v2 observations via pinned v1/v2 stack, then compare details.

    Context is independent harness evidence, not inferred from app output. R-M3
    quiescence includes expiration of the observed one-hour online-lookup pause.
    Caller must validate actual app/build and dependencies before calling.
    """
    from hashlib import sha256
    from contract_v2 import compare
    from properties import rm2, rm3
    if mode not in ('R-M2', 'R-M3'):
        raise ValueError('unsupported detail pair mode')
    fields = {'same_run_context'} if mode == 'R-M2' else {
        'same_final_state', 'quiescent', 'controlled_history', 'lookup_cooldown_complete'}
    if type(context) is not dict or set(context) != fields or any(type(v) is not bool for v in context.values()):
        raise ValueError('invalid independent context evidence')
    # Full base and extension validation, no fake comparator or app-derived truth.
    diffs = [compare(raw1, a, expected_app_commit=expected_app_commit),
             compare(raw2, b, expected_app_commit=expected_app_commit)]
    if mode == 'R-M2':
        base = rm2(raw1, raw2, a['base'], b['base'], **context)
    else:
        base = rm3(raw1, raw2, a['base'], b['base'], same_final_state=context['same_final_state'],
                   quiescent=context['quiescent'] and context['lookup_cooldown_complete'],
                   controlled_history=context['controlled_history'])
    details = (dict(checks=0, findings={}, unknown={'PAIR_CONTEXT_UNMEASURED':1}, status='UNMEASURED')
               if base['status'] == 'UNMEASURED' else measured_details(a, b))
    return dict(schema='a148-detail-pair/1', data_class='synthetic', not_a_gate=True,
                mode=mode, app_commit=expected_app_commit,
                fixture_sha256=[sha256(raw1).hexdigest(), sha256(raw2).hexdigest()],
                observation_canonical_sha256=[d['observation_canonical_sha256'] for d in diffs],
                seed_diff_statuses=[d['status'] for d in diffs],
                context=dict(sorted(context.items())), base=base, details=details)

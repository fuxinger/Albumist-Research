"""Pure, separate H5 scenarios; not a new product or purchase rule."""

MAX_INT = (1 << 63)-1


def undo_projection(nodes, *, closure_verified, charged, refunded):
    """Z204: synthetic graph; no deletion or mutation.

    Node: id, parent (None root), kind (folder/album), owner (plan/user/other),
    state (present/absent/unknown), protected (user-added content or adopted album).
    Returned removal candidates are safe only under the supplied snapshot, not a
    PhotoKit guarantee. Credit is a H5 recommendation, not settled product policy.
    """
    if type(closure_verified) is not bool or not all(type(v) is int and v >= 0 for v in (charged, refunded)) or refunded>charged:
        raise ValueError('bad ledger')
    rows={n['id']:n for n in nodes}
    if len(rows)!=len(nodes):raise ValueError('duplicate node')
    children={i:[] for i in rows}
    for i,n in rows.items():
        if set(n)!={'id','parent','kind','owner','state','protected'} or n['kind'] not in ('album','folder') or n['owner'] not in ('plan','user','other') or n['state'] not in ('present','absent','unknown') or type(n['protected']) is not bool:
            raise ValueError('invalid node')
        p=n['parent']
        if p is not None:
            if p not in rows or rows[p]['kind']!='folder':raise ValueError('missing/nonfolder parent')
            children[p].append(i)
    visiting=set(); done={}; keep=set(); remove=set(); pending=set()
    def walk(i):
        if i in visiting:raise ValueError('cycle')
        if i in done:return done[i]
        visiting.add(i);n=rows[i];cs=[walk(c) for c in children[i]]
        if n['state']=='absent' and any(v!='absent' for v in cs):raise ValueError('absent parent with child')
        if n['state']=='unknown':pending.add(i);result='unknown'
        elif n['state']=='absent':result='absent'
        elif n['owner']!='plan' or n['protected'] or 'keep' in cs:
            keep.add(i);result='keep'
        elif 'unknown' in cs:pending.add(i);result='unknown'
        else:remove.add(i);result='candidate'
        visiting.remove(i);done[i]=result;return result
    for i in rows:walk(i)
    # Do not call a merely proposed removal complete. Every deletion must be observed absent.
    open_work=bool(pending or remove)
    kept_plan=sorted(i for i in keep if rows[i]['owner']=='plan')
    complete=closure_verified and not open_work
    state='open' if not complete else ('complete_with_protected_remainder' if kept_plan else 'complete')
    return dict(removal_candidates=sorted(remove),retained=sorted(keep),unresolved=sorted(pending),state=state,
                retry_candidates=sorted(remove),retry_requires_reconciliation=bool(pending),
                credit_recommendation=charged-refunded if complete else 0,
                credit_policy='H5_RECOMMENDATION_NOT_DECIDED_FOR_PROTECTED_REMAINDER',original_changes=0)


def counter_diagnosis(copies, effective, *, arithmetic_overflow=False):
    """Z198: independent diagnostics, not a reimplementation of Z197 merge.

    copies contain state readable/missing/unreadable/malformed; readable values
    are signed Int64 raw contributions from old total/plan/refund. effective is
    the separately established prior numeric result; never recalculate or mutate.
    arithmetic_overflow is a separately observed arithmetic event, not inferred
    from a final saturated total (exact MAX and overflow can look the same).
    """
    if type(arithmetic_overflow) is not bool or any(type(v) is not int or v<0 for v in effective.values()):raise ValueError('invalid effective values')
    damaged=arithmetic_overflow; unknown=False; missing=False; boundary=False
    for c in copies:
        state=c['state']
        if state=='malformed':damaged=True
        elif state=='unreadable':unknown=True
        elif state=='missing':missing=True
        elif state=='readable':
            for v in c['values']:
                if type(v) is not int or not -(1<<63)<=v<=MAX_INT or v<0:damaged=True
                elif v==MAX_INT:boundary=True
        else:raise ValueError('invalid copy state')
    return dict(damaged=damaged,not_verifiable=unknown,missing_copy=missing,limit_reached=boundary or arithmetic_overflow or MAX_INT in effective.values(),
                effective=dict(effective),policy='H5_DIAGNOSTIC_INTERPRETATION; NO_MERGE_OR_PURCHASE_CHANGE')

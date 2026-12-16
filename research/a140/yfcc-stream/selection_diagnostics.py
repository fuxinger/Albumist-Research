"""Private aggregate diagnostics, not a new product or dataset acceptance gate.
Only use a fully verified export receipt and the matching authenticated scan manifest.
Do not publish individual IDs, rows, per-user statistics or unapproved aggregates.
"""
from compact import selection_counts
from stream import require

# Proposed pre-score review flags, not automatic rejection. Fixed before real data.
REVIEW_NUMERATOR=1
REVIEW_DENOMINATOR=100


def diagnostics(scan, verified):
    c=verified['selection'];require(set(c)==set(selection_counts()) and all(type(v) is int and v>=0 for v in c.values()))
    require(c['exported_groups']==verified['groups'] and c['exported_events']==verified['events'])
    require(c['eligible_events']==scan['eligible']==c['short_events']+c['oversized_events']+c['json_limit_events']+c['exported_events'])
    require(all(type(scan[k]) is int and scan[k]>=0 for k in ('pages','freelist_pages','candidate_rows','unreachable_candidate_rows','eligible')))
    require(scan['pages']>=2 and scan['freelist_pages']<=scan['pages']-2)
    require(scan['candidate_rows']==scan['eligible']+scan['unreachable_candidate_rows'])
    for key in ('short','oversized','json_limit','exported'):
        require((c[key+'_groups']==0)==(c[key+'_events']==0) and c[key+'_groups']<=c[key+'_events'])
    excluded_groups=c['oversized_groups']+c['json_limit_groups'];excluded_events=c['oversized_events']+c['json_limit_events']
    qualified_groups=excluded_groups+c['exported_groups'];qualified_events=excluded_events+c['exported_events']
    def share(n,d):return dict(numerator=n,denominator=d,fraction=n/d if d else None,
                               review=(n*REVIEW_DENOMINATOR>=d*REVIEW_NUMERATOR) if d else None)
    return dict(schema='a140-selection-diagnostics/1',review_fraction=.01,not_a_gate=True,
                freelist_pages=share(scan['freelist_pages'],scan['pages']),
                unreachable_candidates=share(scan['unreachable_candidate_rows'],scan['candidate_rows']),
                excluded_qualified_groups=share(excluded_groups,qualified_groups),
                excluded_qualified_events=share(excluded_events,qualified_events),
                short_events=share(c['short_events'],c['eligible_events']),
                no_qualified_groups=qualified_groups==0)

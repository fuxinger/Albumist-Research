"""Was-wäre-wenn für zwei Stellen in outcome_compare.py (nur Auswertung, ändert nichts im Vertrag).
A: Dropped-Kennung eines Stellvertreters wörtlich vergleichen, wenn sie nicht mehr unter den Vorschlägen steht.
   Achtung: die Kennung eines häufigen Ortes übernimmt die App aus der früheren Analyse (FrequentPlaceDetector);
   bei append und delete hängt sie darum zu Recht vom Weg ab.
B: Zuordnungen (matches) auch bei F9 vergleichen. Aufruf: wasware.py <referenz-v2> <export> [<export> ...]"""
import json, os, sys, types
from collections import Counter
ref = sys.argv[1]
src = open(os.path.join(ref, 'outcome_compare.py')).read()
def variant(name, old, new):
    assert src.count(old) == 1, (name, old)
    m = types.ModuleType(name); m.__file__ = os.path.join(ref, 'outcome_compare.py')
    sys.path.insert(0, ref); exec(compile(src.replace(old, new), name, 'exec'), m.__dict__); sys.path.pop(0)
    return m
orig = variant('orig', 'def compare(', 'def compare(')
A = variant('A', "else:dropkey=None;unresolved=True", "else:dropkey='id:'+drop")
B = variant('B', "    if full:\n        measured=both", "    if True:\n        measured=both")
CMP = '79380962125e30e018664eed1556b4b5631ab181'
for export in sys.argv[2:]:
    tally = {}
    for f in sorted(os.listdir(os.path.join(export, 'report'))):
        k = f[:-5]; mode = k.split('-', 1)[1]
        raw = lambda d: open(os.path.join(export, d, f), 'rb').read()
        try:
            pins = json.load(open(os.path.join(export, 'pins', f)))
            args = (raw('plan'), raw('left'), raw('right'), raw('context'))
        except FileNotFoundError:
            continue
        t = tally.setdefault(mode, Counter())
        res = {}
        for name, mod in (('orig', orig), ('A', A), ('B', B)):
            r = mod.compare(*args, expected_plan_sha256=pins['plan_sha256'], comparison_commit=CMP)
            res[name] = r
            t[f"{name}:{r['status']}"] += 1
            for c in r['findings']:
                t[f'{name}:fund:{c}'] += 1
        if mode in ('append', 'delete', 'resume') and 'F9_MATCHES_UNMEASURED' not in res['B']['unknown']:
            t['B:F9_MATCHES_gemessen'] += 1
        if any(c.endswith('_STANDINS_UNMEASURED') for c in res['orig']['unknown']):
            t['orig:standins_ungemessen'] += 1
            if not any(c.endswith('_STANDINS_UNMEASURED') for c in res['A']['unknown']):
                t['A:standins_jetzt_gemessen'] += 1
    print(export)
    for mode, t in sorted(tally.items()):
        print(' ', mode, dict(sorted(t.items())))

# Kennungen: gleicher Inhalt links und rechts -> gleiche Kennung?
def ids(snapshot):
    out = {}
    for b in ('open', 'dismissed', 'withheld'):
        for row in snapshot[b] or []:
            key = json.dumps({k: row[k] for k in row if k != 'id'}, sort_keys=True)
            out.setdefault(key, set()).add(row['id'])
    return out
for export in sys.argv[2:]:
    same = other = ways = 0
    for f in sorted(os.listdir(os.path.join(export, 'report'))):
        try:
            l = json.load(open(os.path.join(export, 'left', f)))['snapshot']
            r = json.load(open(os.path.join(export, 'right', f)))['snapshot']
        except FileNotFoundError:
            continue
        if l is None or r is None:
            continue
        ways += 1
        a, b = ids(l), ids(r)
        for k in a.keys() & b.keys():
            if a[k] == b[k]:
                same += 1
            else:
                other += 1
    print(export, 'Wege', ways, 'inhaltsgleiche Vorschläge mit gleicher Kennung', same, 'mit anderer', other)

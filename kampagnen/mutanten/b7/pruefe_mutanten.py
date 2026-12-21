import sys, runpy, collections
ns = runpy.run_path(sys.argv[1]); root = sys.argv[2]; ok = True
for name in ('MUTANTS', 'RESERVE'):
    M = ns.get(name, []); ids = collections.Counter(m['id'] for m in M)
    print(f'== {name}: {len(M)}')
    for m in M:
        p = root + '/' + m['file']
        try: t = open(p, encoding='utf-8').read()
        except OSError: print(m['id'], 'FEHLT', p); ok = False; continue
        n = t.count(m['old']); line = t[:t.find(m['old'])].count('\n') + 1 if n else 0
        bad = [k for k, v in (('old!=1', n != 1), ('new==old', m['new'] == m['old']), ('id doppelt', ids[m['id']] > 1),
                              ('zeile>160', any(len(l) > 160 for l in m['new'].splitlines()))) if v]
        print(f"{m['id']} {m['area']:13} {m['file'].split('/')[-1]}:{line} vorkommen={n} {'OK' if not bad else ' '.join(bad)}")
        ok &= not bad
    print('Bereiche:', dict(collections.Counter(m['area'] for m in M)))
allids = [m['id'] for n in ('MUTANTS', 'RESERVE') for m in ns.get(n, [])]
print('IDs eindeutig ueber beide Listen:', len(allids) == len(set(allids)))
print('ALLE OK' if ok and len(allids) == len(set(allids)) else 'FEHLER')

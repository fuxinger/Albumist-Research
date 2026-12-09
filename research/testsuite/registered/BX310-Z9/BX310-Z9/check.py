import pathlib,json,collections
P=pathlib.Path(__file__).parent;load=lambda p:json.loads((P/p).read_text());checked=0; memberships=0; aggregates=0
for prefix in ['', 'caller_']:
 rows=load(prefix+'cases.json');data={a:load(prefix+a+'.json') for a in ['original','strict']};
 for i,r in enumerate(rows):
  target=r.get('target');albums={k:set(v) for k,v in r['albums'].items()};valid=lambda t:t in albums and t not in r['restricted'];invalidsource=r['mode']=='merge' and any(not valid(s) for s in r['sourceIDs']);invalidtarget=target is not None and not valid(target);bad=set(r['ignored']+r['blocked']+r['neverTarget']+r['neverSource']+r['excluded']);selected=set(r['proposal'])-set(r['excluded']);merged=selected|set().union(*(albums.get(s,set()) for s in r['sourceIDs']));
  for arm,d in data.items():
   z=d[i];assert z['id']==i and z['status']=='draft' and z['deletes']==z['removes']==0 and len(z['adds'])==len(set(z['adds']));block=False;create=0;wish=set();adds=set()
   if not r['rejected']:
    if r['mode']=='control':
     if invalidtarget:block=True
     elif target is not None or not r['deleted']:
      create=int(target is None);wish=selected-bad;adds=wish-albums.get(target,set())
    elif invalidsource:block=True
    elif arm=='strict':
     if invalidtarget:block=True
     elif target is not None or not r['deleted']:
      create=int(target is None);wish=merged-bad;adds=wish-albums.get(target,set())
    else:
     block=invalidtarget;create=int(target is None or invalidtarget);wish=merged;adds=wish-(albums.get(target,set()) if target is not None and not invalidtarget else set())
   assert z['blocked']==block and z['creates']==create and set(z['adds'])==adds and set(z['wishes'])==wish,(prefix,i,arm,z,adds,wish);checked+=1;memberships+=len(adds)+len(wish)
   assert all(op.startswith('add:') or op=='createAlbum' for op in z['operations'])
   if prefix: assert all(op.startswith('add:') for op in z['operations']) and all('a' in op for op in z['operations'])
 if prefix:
  summary=load('caller_summary.json')
  for arm,d in data.items():
   for f,ss in summary[arm].items():
    c=collections.Counter(cases=0,adds=0,forbidden_adds=0,cases_with_forbidden_adds=0,blocked=0)
    for r,z in zip(rows,d):
     if r['family']!=f:continue
     bad=set(r['ignored']+r['blocked']+r['neverTarget']);n=len(bad&set(z['adds']));c.update(cases=1,adds=len(z['adds']),forbidden_adds=n,cases_with_forbidden_adds=int(n>0),blocked=int(z['blocked']))
    assert dict(c)==ss;aggregates+=1
 else:
  summary=load('summary.json')
  for f,kinds in summary.items():
   for k,arms in kinds.items():
    for arm,ss in arms.items():
     c=collections.Counter()
     for i in range(0,len(rows),2):
      r=rows[i];z=data[arm][i];ct=data[arm][i+1]
      if (r['family'],r['targetKind'])!=(f,k):continue
      bad=set(r['excluded']+r['ignored']+r['blocked']+r['neverTarget']+r['neverSource']);n=len(bad&set(z['adds']));c.update(cases=1,blocking=int(z['blocked']),creations=z['creates'],forbidden_adds=n,forbidden_wishes=len(bad&set(z['wishes'])),cases_with_forbidden_adds=int(n>0),control_forbidden_adds=len(bad&set(ct['adds'])),adds=len(z['adds']),deletes=z['deletes'],removes=z['removes'],blocked_with_steps=int(z['blocked'] and bool(z['operations'])))
     assert dict(c)==ss,(f,k,arm,c,ss);aggregates+=1
print('PASS',checked,'actual draft outputs independently reconstructed;',memberships,'stored add/wish membership values;',aggregates,'aggregate rows; no destructive operations')

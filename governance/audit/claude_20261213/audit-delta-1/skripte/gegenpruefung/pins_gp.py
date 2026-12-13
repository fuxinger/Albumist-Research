import re,subprocess,sys,collections
R='/home/claude/Albumist-Research'; I='/home/claude/albumist-ios'
OLD='0ad28eab2f5728355b3b24c53694d53ae30e8021'; NEW='c8d1e702b8e75dfee20ec28fc9563818e448936f'
diff=subprocess.run(['git','-C',R,'diff','-U0',OLD,NEW,'--','governance/RESUME_CURRENT.md'],capture_output=True,text=True).stdout
added=[l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
print('added lines',len(added))
text='\n'.join(added)
runs=re.findall(r'[0-9a-f]{40,}',text)
lens=collections.Counter(len(r) for r in runs)
print('hex runs by length',dict(lens))
def typ(repo,h):
    p=subprocess.run(['git','-C',repo,'cat-file','-t',h],capture_output=True,text=True)
    return p.stdout.strip() if p.returncode==0 else None
# naive: first 40 of every run
naive=set(r[:40] for r in runs)
print('naive distinct 40-prefix',len(naive))
exact40=set(r for r in runs if len(r)==40)
print('distinct exact-40 runs',len(exact40))
r41=sorted(set(r for r in runs if len(r)==41))
print('41-runs',len(r41))
r64=set(r for r in runs if len(r)==64)
print('distinct 64-runs (SHA256)',len(r64))
other=[r for r in runs if len(r) not in (40,41,64)]
print('other lengths',[(len(r),r[:12]) for r in other][:10])
# careful: 40-runs + 41-runs resolved by trying both alignments
cands=set(exact40)
res41={}
for r in r41:
    a,b=r[:40],r[1:]
    ta=typ(R,a) or typ(I,a); tb=typ(R,b) or typ(I,b)
    res41[r]=(ta,tb)
    cands.add(b)   # glued 'b' of blob / other letter: take last 40 by default
print('41-run alignments (first40 type, last40 type):')
for r,(ta,tb) in res41.items(): print('  ',r,ta,tb)
pub=collections.Counter(); priv=[]
for h in sorted(cands):
    t=typ(R,h); src='research'
    if not t:
        t=typ(I,h); src='ios'
    if t: pub[(src,t)]+=1
    else: priv.append(h)
print('careful distinct 40-hashes',len(cands)); print('public',dict(pub),sum(pub.values())); print('not public',len(priv))
# label of private ones
lab=collections.Counter()
for h in priv:
    m=re.search(r'(commit|blob|terminal|Terminal)\s*:?\s*'+h,text)
    m2=re.search(r'([A-Za-z]+)\s?'+h,text)
    lab[(m2.group(1).lower() if m2 else 'none')]+=1
print('private by preceding word',dict(lab))
# naive check: how many naive hashes are sha256 prefixes
print('naive that are sha256 prefixes',len([h for h in naive if any(s.startswith(h) for s in r64)]))

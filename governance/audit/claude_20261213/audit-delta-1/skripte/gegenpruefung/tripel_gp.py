import re,subprocess,collections
R='/home/claude/Albumist-Research'
OLD='0ad28eab2f5728355b3b24c53694d53ae30e8021'; NEW='c8d1e702b8e75dfee20ec28fc9563818e448936f'
def git(*a):
    p=subprocess.run(['git','-C',R,*a],capture_output=True,text=True); return p.returncode,p.stdout
diff=git('diff','-U0',OLD,NEW,'--','governance/RESUME_CURRENT.md')[1]
added=[l[1:] for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++')]
def hashes(z):
    out=[]
    for r in re.findall(r'[0-9a-f]{40,}',z):
        if len(r)==40: out.append(r)
        elif len(r)==41: out.append(r[1:])
    return out
def typ(h):
    rc,o=git('cat-file','-t',h); return o.strip() if rc==0 else None
trees={}
def tree(c):
    if c not in trees:
        trees[c]={}
        for e in git('ls-tree','-r',c)[1].splitlines():
            meta,p=e.split('\t',1); trees[c].setdefault(meta.split()[2],[]).append(p)
    return trees[c]
seen=set(); ok=0; bad=[]
for z in added:
    hs=hashes(z)
    commits=[h for h in hs if typ(h)=='commit']; blobs=[h for h in hs if typ(h)=='blob']
    for b in dict.fromkeys(blobs):
        if b in seen: continue
        seen.add(b)
        # nearest preceding commit hash in text before the blob
        pos=z.find(b); pre=z[:pos]
        prev=[h for h in hashes(pre) if h in commits]
        near=prev[-1] if prev else None
        hit=[(c[:8],p) for c in commits for p in tree(c).get(b,[])]
        nearhit=[p for p in tree(near).get(b,[])] if near else []
        names=set(re.findall(r'[A-Za-z0-9_.\-]+\.(?:py|md|json)',z))
        named=[(c,p) for c,p in hit if p.rsplit('/',1)[-1] in names]
        status='OK' if (nearhit and any(p.rsplit('/',1)[-1] in names for p in nearhit)) else ('OK-otherCommitInEntry' if named else 'CHECK')
        if status.startswith('OK'): ok+=1
        else: bad.append(b)
        print(status,b[:10],'near',near[:8] if near else None,'->',nearhit[:1] or named[:1] or hit[:1])
print('public blobs',len(seen),'ok',ok,'check',len(bad))

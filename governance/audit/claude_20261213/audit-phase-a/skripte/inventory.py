import subprocess, sys, json, collections, csv, os
def tree(repo, commit):
    out = subprocess.run(["git","-C",repo,"ls-tree","-r","-l",commit], capture_output=True, text=True, check=True).stdout
    rows=[]
    for line in out.splitlines():
        meta, path = line.split("\t",1)
        mode, typ, blob, size = meta.split()
        rows.append(dict(path=path, blob=blob, size=int(size) if size!='-' else 0, mode=mode, type=typ))
    return rows
specs = [("albumist-ios","/home/claude/albumist-ios","cca53fa7dd995fa752735da4bbf5031a0b49564a"),
         ("Albumist-Research","/home/claude/Albumist-Research","0ad28eab2f5728355b3b24c53694d53ae30e8021"),
         ("Albumist-Research@media-branch","/home/claude/Albumist-Research","434072b67a1e898c4a0b7acf899d2624b8ec1fa8")]
allrows=[]
for name, repo, commit in specs:
    rows = tree(repo, commit)
    tot = sum(r['size'] for r in rows)
    print(f"== {name} {commit[:7]} files={len(rows)} bytes={tot}")
    top = collections.Counter(); topb=collections.Counter()
    for r in rows:
        parts=r['path'].split('/')
        k = '/'.join(parts[:2]) if len(parts)>2 else parts[0]
        top[k]+=1; topb[k]+=r['size']
    for k,v in sorted(top.items(), key=lambda x:-topb[x[0]])[:45]:
        print(f"  {v:6d} files {topb[k]:>10d} B  {k}")
    ext = collections.Counter(os.path.splitext(r['path'])[1] or '(none)' for r in rows)
    print("  ext:", ext.most_common(20))
    for r in rows: allrows.append(dict(repo=name, commit=commit, **r))
with open("/home/claude/audit_work/out/tree_inventory.csv","w",newline="") as f:
    w=csv.DictWriter(f, fieldnames=["repo","commit","path","blob","size","mode","type"]); w.writeheader(); w.writerows(allrows)

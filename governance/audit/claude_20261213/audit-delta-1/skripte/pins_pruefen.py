#!/usr/bin/env python3
"""Delta 1: Quellpins der neuen RESUME-Einträge gegen die öffentlichen Git-Objekte prüfen (nur lesend).

Aufruf: python3 -I pins_pruefen.py <research-repo> <ios-repo> <alt-commit> <neu-commit>
Liest die in <alt>..<neu> hinzugefügten Zeilen von governance/RESUME_CURRENT.md, sammelt alle 40-stelligen Hashes,
bestimmt ihren Objekttyp in beiden Repos und prüft für jeden Blob, ob ein im selben Eintrag genannter Commit ihn
unter einem im Eintrag genannten Pfad (oder Dateinamen) enthält. Schreibt nichts außer auf stdout.
"""
import re
import subprocess
import sys

# Hexfolgen von 40 Zeichen; 41 bis 43 Zeichen nur, wenn sie an ein Wort stoßen (z. B. „blob<hash>“, „Queue<hash>“):
# dann zählen die letzten 40 Zeichen. 64-stellige SHA-256-Werte werden nicht erfasst.
LAUF = re.compile(r"(?<![0-9a-f])[0-9a-f]{40,43}(?![0-9a-f])")


class _Treffer:
    def __init__(self, h, start):
        self._h, self._s = h, start

    def group(self, i=0):
        return self._h

    def start(self):
        return self._s


class _Hex:
    @staticmethod
    def finditer(z):
        for m in LAUF.finditer(z):
            n = len(m.group(0))
            if n == 40:
                yield _Treffer(m.group(0), m.start())
            elif m.start() > 0 and z[m.start() - 1].isalpha():
                yield _Treffer(m.group(0)[n - 40:], m.start() + n - 40)

    def findall(self, z):
        return [t.group(1) for t in self.finditer(z)]


HEX = _Hex()
VOR = re.compile(r"(commit|blob|tree|tag)[\s:=/]*$", re.I)
PFAD = re.compile(r"[A-Za-z0-9_.\-]+(?:/[A-Za-z0-9_.\-]+)*\.(?:py|md|json|tf|sh|yml|yaml|txt|csv)\b")


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def typ(repo, h):
    rc, out = git(repo, "cat-file", "-t", h)
    return out if rc == 0 else None


def main():
    research, ios, alt, neu = sys.argv[1:5]
    rc, diff = git(research, "diff", "--unified=0", alt, neu, "--", "governance/RESUME_CURRENT.md")
    zeilen = [z[1:] for z in diff.splitlines() if z.startswith("+") and not z.startswith("+++")]
    alle, typen, etikett = [], {}, {}
    for z in zeilen:
        for m in HEX.finditer(z):
            h = m.group(1)
            v = VOR.search(z[max(0, m.start() - 12):m.start()])
            etikett.setdefault(h, set()).add(v.group(1).lower() if v else "-")
        for h in HEX.findall(z):
            if h not in typen:
                t = typ(research, h)
                typen[h] = ("research", t) if t else (("ios", typ(ios, h)) if typ(ios, h) else ("privat oder unbekannt", None))
                alle.append(h)
    zaehl = {}
    for h in alle:
        k = f"{typen[h][0]}:{typen[h][1]}"
        zaehl[k] = zaehl.get(k, 0) + 1
    print(f"hinzugefuegte Zeilen: {len(zeilen)}; verschiedene 40-stellige Hashes: {len(alle)}")
    for k, v in sorted(zaehl.items()):
        print(f"  {k}: {v}")
    # Tripel: Blob im Baum eines im selben Eintrag genannten Commits, unter genanntem Pfad oder Dateinamen
    ok, offen = 0, []
    for z in zeilen:
        commits = [h for h in HEX.findall(z) if typen[h] == ("research", "commit")]
        blobs = [h for h in HEX.findall(z) if typen[h] == ("research", "blob")]
        pfade = set(PFAD.findall(z))
        namen = {p.rsplit("/", 1)[-1] for p in pfade}
        for b in dict.fromkeys(blobs):
            treffer = None
            for c in commits:
                rc, baum = git(research, "ls-tree", "-r", c)
                for e in baum.splitlines():
                    meta, pfad = e.split("\t", 1)
                    if meta.split()[2] == b and (pfad in pfade or pfad.rsplit("/", 1)[-1] in namen):
                        treffer = (c[:12], pfad)
                        break
                if treffer:
                    break
            if treffer:
                ok += 1
                print(f"  TRIPEL OK  blob {b[:12]} = {treffer[1]} @ {treffer[0]}")
            else:
                offen.append(b)
                print(f"  TRIPEL ?   blob {b[:12]} ohne passenden (Commit, Pfad) im selben Eintrag")
    print(f"Tripel bestaetigt: {ok}; ohne automatischen Treffer: {len(offen)}")
    priv = [h for h in alle if typen[h][0] == "privat oder unbekannt"]
    nach = {}
    for h in priv:
        k = "/".join(sorted(etikett[h]))
        nach[k] = nach.get(k, 0) + 1
    print("nicht oeffentlich nach Bezeichnung im Text: " + ", ".join(f"{k}: {v}" for k, v in sorted(nach.items())))
    print("nicht oeffentlich: " + " ".join(h[:12] for h in priv))
    oeff = [h for h in alle if typen[h][0] != "privat oder unbekannt"]
    falsch = [h for h in oeff if typen[h][1] not in etikett[h] and "-" not in etikett[h]]
    print(f"oeffentliche Objekte mit abweichender Bezeichnung (commit/blob vertauscht): {len(falsch)} " + " ".join(h[:12] for h in falsch))


if __name__ == "__main__":
    main()

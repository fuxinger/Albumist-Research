#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export SWIFT_BACKTRACE=disable
ulimit -c 0
echo 'extern int renameat2(int, const char *, int, const char *, unsigned int);' > "$tmp/rename.h"
echo 'module COpenSSL [system] { header "/usr/include/openssl/evp.h" header "rename.h" link "crypto" export * }' > "$tmp/module.modulemap"
swiftc --version
swiftc -I "$tmp" -swift-version 6 -O -use-ld=bfd WorldPacks.swift ShelfIndex.swift AppleSource.swift Test.swift "$@" -o "$tmp/t"
python3 pack.py mini "$tmp/input" "$tmp/m"
python3 pack.py pack "$tmp/input" "$tmp/m2"
diff -qr "$tmp/m" "$tmp/m2"
for mode in basic lock abort unset network; do "$tmp/t" "$tmp/m" "$tmp/$mode" "$mode"; done
rc=0
"$tmp/t" "$tmp/m" "$tmp/resume" crash || rc=$?
test "$rc" = 77
"$tmp/t" "$tmp/m" "$tmp/resume" restart
python3 - "$tmp" <<'PY'
import os, shutil, sys, zipfile
from pathlib import Path
from pack import pack
tmp = Path(sys.argv[1])
# New app ships a different edition. Same lengths, different bytes.
with zipfile.ZipFile(tmp / "input/florenz.zip") as z:
    rows = [(i,z.read(i)) for i in z.infolist()]
with zipfile.ZipFile(tmp / "input/florenz.zip","w") as z:
    for i,b in rows:
        z.writestr(i,b.replace(b"florenz",b"newcity"))
import json
pack(json.loads((tmp / "input/gruppen.json").read_text()), tmp / "input", tmp / "revision")
for kind in ("short","version","damaged","wrongpiece","outside"):
    dst = tmp / ("src-"+kind)
    shutil.copytree(tmp / "m",dst)
    p = dst / "Apple/gruppe-a/gruppe-a.bin"
    b = p.read_bytes()
    if kind == "short":
        p.write_bytes(b[:-1])
    elif kind == "version":
        p.write_bytes(b"OWPACK02"+b[8:])
    elif kind == "wrongpiece":
        q = dst / "Bundle/florenz.json"
        rows = json.loads(q.read_text())
        rows[0]["sha"] = "0"*64
        q.write_text(json.dumps(rows))
    elif kind == "damaged":
        p.write_bytes(b[:8]+bytes([b[8]^255])+b[9:])
    else:
        p.write_bytes(b[:-1]+bytes([b[-1]^255])) # even damage outside the selected area
with zipfile.ZipFile(tmp / "input/bad.zip","w") as z:
    z.writestr("welt/index.html","ok")
    z.writestr("welt/paket.json",'{"nummer":8}')
    z.writestr("welt/../x","forbidden")
try:
    pack({"test":["bad"]},tmp/"input",tmp/"badoutput")
    raise AssertionError("path traversal")
except ValueError:
    print("PASS traversal")
PY
for mode in short version damaged wrongpiece; do "$tmp/t" "$tmp/src-$mode" "$tmp/$mode" "$mode"; done
for mode in upgrade corruptOld; do "$tmp/t" "$tmp/m" "$tmp/$mode" "$mode" "$tmp/revision"; done
for mode in outside strict; do "$tmp/t" "$tmp/src-outside" "$tmp/$mode" "$mode"; done
for size in probe gross; do
    python3 pack.py "$size" "$tmp/$size-in" "$tmp/$size-out"
    python3 pack.py pack "$tmp/$size-in" "$tmp/$size-repack"
    diff -qr "$tmp/$size-out" "$tmp/$size-repack"
    sha256sum "$tmp/$size-out"/Apple/*/*.bin
    for mode in large full full large large full; do
        python3 measure.py "$tmp/t" "$tmp/$size-out" "$tmp/$size-local" "$mode"
        rm -rf -- "$tmp/$size-local"
    done
    if [[ $size == gross ]]; then
        "$tmp/t" "$tmp/$size-out" "$tmp/concurrent" concurrent
    fi
done

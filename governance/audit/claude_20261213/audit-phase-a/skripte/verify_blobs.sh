#!/bin/bash
# verify pinned blob hashes from the frozen mandate
R=/home/claude/Albumist-Research; I=/home/claude/albumist-ios
chk(){ repo=$1; commit=$2; path=$3; want=$4; got=$(git -C "$repo" rev-parse "$commit:$path" 2>/dev/null || echo MISSING); if [ "$got" = "$want" ]; then s=OK; else s=MISMATCH; fi; echo "$s $(basename $repo) ${commit:0:7} $path want=${want:0:12} got=${got:0:12}"; }
M=0ad28eab2f5728355b3b24c53694d53ae30e8021; B=434072b67a1e898c4a0b7acf899d2624b8ec1fa8; C=cca53fa7dd995fa752735da4bbf5031a0b49564a
grep -oE '\[[^]]+\]\(https://github.com/fuxinger/(Albumist-Research|albumist-ios)/blob/[0-9a-f]{40}/[^)]+\) — Blob `[0-9a-f]{40}`' /tmp/mandate_pinned.md | while read -r line; do
  repo=$(echo "$line" | grep -oE 'fuxinger/(Albumist-Research|albumist-ios)' | cut -d/ -f2)
  commit=$(echo "$line" | grep -oE 'blob/[0-9a-f]{40}' | cut -d/ -f2)
  path=$(echo "$line" | sed -E 's#.*blob/[0-9a-f]{40}/([^)]+)\).*#\1#')
  blob=$(echo "$line" | grep -oE 'Blob `[0-9a-f]{40}`' | grep -oE '[0-9a-f]{40}')
  if [ "$repo" = "albumist-ios" ]; then r=$I; else r=$R; fi
  chk "$r" "$commit" "$path" "$blob"
done

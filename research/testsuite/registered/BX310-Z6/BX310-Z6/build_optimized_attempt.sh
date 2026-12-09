#!/bin/bash
set -eu
S="$1"; B="$2"; D="$(cd "$(dirname "$0")" && pwd)";mkdir -p "$B"
(echo 'import Foundation';sed -n '199,314p' "$S/Status/ManagedAlbumTracker.swift") > "$B/OverrideFragment.swift"
sed -n '1,9p' "$S/Time/Chronology.swift" > "$B/ChronologyFragment.swift"
(sed -n '1,13p' "$S/Naming/Naming.swift";sed -n '267,$p' "$S/Naming/Naming.swift") > "$B/TitleFragment.swift"
files=(Domain/Identifiers.swift Domain/Collections.swift Domain/Organization.swift Domain/MediaAsset.swift Places/Place.swift Places/Continent.swift Places/DisputedAreas.swift Proposals/AlbumProposal.swift Matching/AlbumMatcher.swift Geo/GeoMath.swift)
for i in "${!files[@]}";do files[$i]="$S/${files[$i]}";done
if [ "${3:-original}" = candidate ]; then
 python "$D/candidate.py" "$S/Matching/AlbumMatcher.swift" "$B/CandidateMatcher.swift"
 for i in "${!files[@]}";do if [ "${files[$i]}" = "$S/Matching/AlbumMatcher.swift" ]; then files[$i]="$B/CandidateMatcher.swift"; fi;done
fi
swiftc -O -parse-as-library "${files[@]}" "$B/"*Fragment.swift "$D/Runner.swift" -o "$B/run"

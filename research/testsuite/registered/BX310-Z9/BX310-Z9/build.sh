#!/bin/bash
set -eu
S="$1"; B="$2"; D="$(cd "$(dirname "$0")" && pwd)";mkdir -p "$B"
(echo 'import Foundation';sed -n '199,314p' "$S/Status/ManagedAlbumTracker.swift") > "$B/OverrideFragment.swift"
sed -n '1,9p' "$S/Time/Chronology.swift" > "$B/ChronologyFragment.swift"
(sed -n '1,13p' "$S/Naming/Naming.swift";sed -n '267,$p' "$S/Naming/Naming.swift") > "$B/TitleFragment.swift"
E=$(find "$S" -name ChangeExecutor.swift)
(echo 'import Foundation'; echo 'public actor ChangeExecutor {'; grep -F 'public static let lateCreateWait: TimeInterval = 10 * 60' "$E"; echo '}') > "$B/ExecutorConstantFragment.swift"
files=(Domain/Identifiers.swift Domain/Collections.swift Domain/Organization.swift Domain/MediaAsset.swift Places/Place.swift Places/Continent.swift Places/DisputedAreas.swift Proposals/AlbumProposal.swift Matching/AlbumMatcher.swift Geo/GeoMath.swift Planning/OrganizationPlanner.swift Planning/ChangePlan.swift Planning/FreeAlbumLedger.swift Planning/FreeFilms.swift)
for i in "${!files[@]}";do files[$i]="$S/${files[$i]}";done
if [ "${3:-original}" = candidate ]; then
 python "$D/candidate.py" "$S/Planning/OrganizationPlanner.swift" "$B/CandidatePlanner.swift"
 for i in "${!files[@]}";do if [ "${files[$i]}" = "$S/Planning/OrganizationPlanner.swift" ]; then files[$i]="$B/CandidatePlanner.swift"; fi;done
fi
swiftc -parse-as-library "${files[@]}" "$B/"*Fragment.swift "$D/Runner.swift" -o "$B/run"

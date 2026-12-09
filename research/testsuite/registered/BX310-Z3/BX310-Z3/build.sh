#!/bin/bash
set -eu
S="$1"; D="$(cd "$(dirname "$0")" && pwd)"; B="$2"; mkdir -p "$B"
{ sed -n '1,254p;366,370p' "$S/Trips/Home.swift"; } > "$B/HomeFragment.swift"
{ sed -n '1,181p;242,330p' "$S/Trips/RecurringPlaces.swift"; } > "$B/RecurringFragment.swift"
sed -n '1,13p' "$S/Naming/Naming.swift" > "$B/TitleFragment.swift"
{ echo 'import Foundation'; sed -n '185,$p' "$S/Places/FrequentPlaceDetector.swift"; } > "$B/CalendarFragment.swift"
files=(Domain/Identifiers.swift Domain/MediaAsset.swift Geo/GeoMath.swift Geo/GeoClusterer.swift Places/Place.swift Places/Continent.swift Places/DisputedAreas.swift Trips/TripDetector.swift)
for i in "${!files[@]}"; do files[$i]="$S/${files[$i]}"; done
swiftc -parse-as-library "${files[@]}" "$B/"*Fragment.swift "$D/Runner.swift" -o "$B/run"

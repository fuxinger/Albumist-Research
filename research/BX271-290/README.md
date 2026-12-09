# BX271–290 — Block 2 partial checkpoints
- [BX275 reference methods and original source](BX275/REPORT.md)
- [BX280 HMM and original GPS functions](BX280/REPORT.md)
- [BX285 sparse path reconstruction](BX285/REPORT.md)
- [BX290 stay/movement and independent checks](BX290/REPORT.md)
- [Compact measurements](summary.md)
12 original reports, protocols and programs checked by blob hash. Full raw data, Swift compilation failure logs and source hashes in external BX290 nested delta. Restore source at 6b3646546a98bddc542591f2c8f9427b814389b4, verify against archived BX136 pin and BX275/source_hashes.txt. In restored source root: C=Sources/AlbumistCore; swiftc -parse-as-library $C/Domain/Identifiers.swift $C/Domain/MediaAsset.swift $C/Geo/GeoMath.swift /path/BX275/main.swift -o /path/gps_probe. Then cd BX280; OPENBLAS_NUM_THREADS=1 python probe.py /path/gps_probe results.json; cd ../BX285; python route.py results.json; cd ../BX290; OPENBLAS_NUM_THREADS=1 python stops.py results.json; python verify.py .. verify.json. Exact raw scores in archive. Generated data only; actual GPS functions not full TripDetector. No product decision.

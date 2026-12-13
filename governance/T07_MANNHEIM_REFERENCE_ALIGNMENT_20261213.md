# T07 Mannheim reference alignment pilot — 2026-12-13

## Source clarification
Publisher paper https://pmc.ncbi.nlm.nih.gov/articles/PMC10980999/ confirms 101 original scans and 101 PAGE XML annotations per variant, and describes two manual corrections by different transcribers. This reconciles the actual repository count (101 unique page references, 202 XML files) with the paper, not the inconsistent README/METADATA quantities. The publisher's collection access statement https://www.bib.uni-mannheim.de/lehren-und-forschen/forschungsdatenzentrum/datenangebot-des-fdz/deutscher-reichsanzeiger-und-preussischer-staatsanzeiger/ and service statement https://digi.bib.uni-mannheim.de/service/ identify the scans as Public Domain Mark 1.0; ground truth CC0 1.0 verified previously. Public domain designation is not a blanket privacy or scientific approval.

## Actual scan acquisition attempt
Publisher script blob b7d322de094092de226b8962900e535257cf6d28 and URL list blob 520f838d01dff2fb5aa3ef1d26c24a9208961037 read at immutable commit 4481981456350ae9ae93bc3eb3740ce9024a4178. Decoded documented URL base and selected first previously inspected page, 1820_84_0220.jpg. One bounded local HTTPS GET to https://digi.bib.uni-mannheim.de/reichsanzeiger.fcgi?FIF=/reichsanzeiger/film/002-9883/0220.jp2&CVT=jpeg failed before connection: temporary DNS resolution failure (Errno -3). Supported download tool also declined because the URL had not been viewed; web open then returned inaccessible. No original bytes, dimensions decoded, checksum or pixel alignment. No further unchanged retries.

## Actual line-level variant comparison
Eight original PAGE XML files fetched at the same immutable publisher commit, four distinct pages (two prior lexicographic pilot pages plus two chosen development candidates from 1871 and 1938 to broaden date/layout coverage). This is a convenience pilot, not statistical sampling. Lightweight regex structural audit (not XML parser/schema validation) extracted TextLine id, first Coords points attribute, first Unicode element, and declared Page dimensions. Compared raw serialized Unicode and coordinate strings by line id, checked finite polygon coordinates, >=3 vertices, within declared image bounds, nonempty Unicode element and duplicate line ids. No raw text exported.

| Page | Baseline blob | Table variant blob | Unique lines | Exact raw Unicode | Exact coords | Table regions in variant |
|---|---|---|---:|---:|---:|---:|
| 1820_84_0220 | 36ce93b8e387b76755cef320ddbaa4cbff6ed716 | 9c196259d26eb10f4182050a463bc5bddbb7b0ab | 260 | 260 | 260 | 0 |
| 1829_73_0295 | 5f8583e935af4a2bd4bcde59095d4c176fa91c76 | efdd5c9d7eff50ee01ed61a2c124d3cceeade032 | 329 | 329 | 329 | 0 |
| 1871_65_0045 | 7bd936ab20b9fc38c0558d35a484672273590b74 | 125e2ad0ed17472c69150e806475e972e28a8a2b | 291 | 291 | 291 | 0 |
| 1938_41_0426 | bff7001cb3638312810f5f5986729506bb5ff78f | 57aa48ebc6276626466bf1b76caf5256b012a3c4 | 1489 | 1489 | 1489 | 6 |
| Total | | | 2369 | 2369 | 2369 | 6 |

All 4738 variant line entries passed these limited checks: zero malformed coordinate records, out-of-bounds vertices, empty Unicode elements, duplicate line IDs. All corresponding line IDs present and dimensions match across variants. Six explicit TableRegion tags in 1938 table variant vs zero baseline. Do not double count variants; retain distinct layout semantics. Raw serialized text equality does not imply correct transcription, and polygon bounds against declared dimensions do not establish pixel alignment. No image download, actual OCR inference, independent privacy/group/sufficiency review, admission or held-out scoring. No new Oracle job, resource, cost, automation or production change. Next use an authorized available scan route; source rights cleared at publisher declaration level, scan availability remains blocked here. 

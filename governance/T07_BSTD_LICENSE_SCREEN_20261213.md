# T07 BSTD actual user-provided license manifest screening — 2026-12-13

Owner provided the authorized dataset license JSON via an iPhone Safari webarchive. Actual local parsing, no account credential or gated file request by assistant. Original WebArchive 10,212,311 bytes SHA256 329bf5751a8df7ad7af168b7ea64a2872ae28649db63ddba16a9b6c91136b2a2; main resource declared application/json but contains Safari HTML pre wrapper, extracted HTML-unescaped UTF-8 JSON 10,179,968 bytes SHA256 10679535e100896a2169818c56ab8a935d23e0aed44890157c42a30df89103ce. Local hash pins the extracted representation, not a publisher checksum or original network response byte proof. Schema 1.1, dataset v17.58, actual 6582 entries. Publisher aggregate status counters reproduced from rows. Train 5263, reserved test 1319. No test images, annotations, or scores inspected; only manifest metadata split and source relationships used for contamination prevention. No raw registry rows, creator strings, URLs or extracted file transferred to GitHub or Oracle.

## Conservative screening of train metadata
Fixed first-failure order: status must be verified_match or verified_current_only; exact generic CC BY/CC BY-SA name/version and corresponding canonical creativecommons.org URL or CC0 with observed deed URL; no recorded restrictions; nonempty artist, credit, Commons page and source URL; exclude source components touching test. Group by explicit duplicate_source_of links (all target keys exist) and exact source_url/commons_page_url after percent decoding and http to https normalization. All training source URL hostnames upload.wikimedia.org. This is metadata deduplication only, no visual deduplication.

| Outcome | Train references |
|---|---:|
| Candidate | 4571 |
| Noneligible status, including public domain requiring separate basis review | 204 |
| License outside conservative allowlist | 451 |
| Recorded restriction | 8 |
| Missing attribution fields | 4 |
| Test-connected component after prior filters | 25 |
| Total | 5263 |

29 train references in test-connected components before other filters. Candidate 4524 source components; not independent verified groups. 4571 candidate rows: CC BY-SA 4.0 2757, CC BY-SA 3.0 973, CC BY 3.0 306, CC0 187, CC BY 2.0 162, CC BY-SA 2.0 106, CC BY 4.0 54, CC BY 2.5 13, CC BY-SA 2.5 12, CC BY-SA 1.0 1. Exclusion order is mutually exclusive, not total per-reason incidence. Metadata null restriction does not prove no restriction; current source evidence not independently refreshed. Public domain and other licenses not categorically invalid, require separate review. Candidate classification does not establish image rights, historical license, privacy, independence or scientific approval.

Next: validate current primary source and exact image bytes for a bounded approved development subset, keep dataset test sealed, independently review privacy/reference/sufficiency and source/group independence before any model test. User upload establishes access to this license registry, not automatic download rights/access for other gated files. No images or annotations acquired, zero admitted, no Oracle job, resource creation, cost, new automation, or product change. Raw gated manifest retained only in conversation/local runtime, not published.

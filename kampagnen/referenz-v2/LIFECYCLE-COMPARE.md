# A148 — unabhängiger Vergleich von Anlegen, Ergänzen und Rückgängig

> Stand 22.12.2026 (A177): Sollwerte, die durch die Regeln vom 17. bis 22.12.2026 anders sind, stehen in
> [REGELN-A177.md](REGELN-A177.md). Wo dieser Text abweicht, gilt jene Tabelle. Pins und Testzahlen unten sind der alte Stand.
16.12.2026 · Research-Delta zu F6/F8 aus Fable-Runde 1 (E30-68). Nur synthetische Metadaten. Kein App-Write, keine externen Läufe, keine neue Produktregel oder Merge-Sperre.
 
## Lieferung
- lifecycle_compare.py @c3683b0a18f132c4ef49c9e8783f4f14d95de424, Blob be1b72d8cf619af7f9e6e3c47c6156f0e86d7d39.
- test_lifecycle_compare.py @97162126756cd13343443fad2aadf217d3c37de1, Blob a1431d5dd835caf591941c210dfad1c1c2ffedd8.
Beide Blobs exakt mit lokal ausgeführtem Code abgeglichen. 12/12 neue Testmethoden in 0,032 s. Positiver kontrollierter Verlauf enthält 30 Einzelprüfungen. Negativkontrollen: zu viele Mitglieder im neu angelegten Album, falscher Name/Ordner, gelöschtes/unberechtigt verändertes bestehendes Album, Restordner nach Undo, Zählerfehler/Sortiert-Liste, Sprung bei Reanalyse, fehlender Restore, erneute sichere Anlage, geänderte Vorschlagsmitglieder, falsche Pins, fremde/duplizierte IDs, fehlende Beobachtung. Alles Testdoubles, keine neue native Messung.

## Anschlussvertrag (nur kontrollierte Testwelt)
Alle Eingaben UTF-8-JSON, keine doppelten Schlüssel, keine nichtendlichen Werte. Kein echtes Foto, keine reale Bibliothek. Der unabhängige Harness sichert gepinnten App-Build und Fixture samt vollständigem synthetischen Asset-Inventar, zeichnet vor der Ausführung den tatsächlich gewählten Aktionsplan auf und beobachtet die realen Zustände. Diese Datei ist kein App-Importformat. Vergleich:
```sh
python lifecycle_compare.py plan.json trace.json context.json new-report.json \
  --plan-sha256 <unabhängig-vor-Ausführung-gepinnter-Planhash> \
  --comparison-commit c3683b0a18f132c4ef49c9e8783f4f14d95de424
python -m unittest -v test_lifecycle_compare
```
Den tatsächlichen Comparison-Checkout, Fixture-Bytes und Action-Plan unabhängig prüfen; das Tool bindet die angegebenen Pins, attestiert keinen Build. Ausgabe wird nur neu angelegt, nicht überschrieben.

**a148-lifecycle-plan/1**: schema, data_class=synthetic, app_commit (40 hex), fixture_sha256 (64 hex), asset_ids (vollständige eindeutige synthetische IDs), actions (Liste aus proposal_id, op=create|extend, album_id=null bei create, bestehende Zielalbum-ID bei extend). Plan enthält Entscheidungen zu tatsächlich angebotenen Vorschlägen, vor dem Anwenden; kein aus späteren Ergebnissen rückgerechneter Plan. Mehrere Aktionen auf dasselbe Ziel sind im ersten Vertrag nicht unterstützt. Neue Album-ID muss vor Ausführung unbekannt bleiben.

**a148-lifecycle-trace/1**: schema, data_class, app_commit, fixture_sha256, plan_sha256 (Rohbytes), snapshots (genau before, applied, reanalyzed, undone, final). before nach frischer ruhender Analyse; applied nach tatsächlicher Anwendung und rematch; reanalyzed nach erneuter ruhender Analyse; undone nach wirklichem Rückgängig und rematch; final nach erneuter Analyse. Überall gleicher synthetischer Assetbestand und unveränderter kontrollierter Scope, keine parallelen Benutzer-/Cloud-/Settings-Änderungen. Jede Stufe null falls nicht erhoben, sonst:
- albums: Liste {id,title,folder,members}; folder als geordnete Liste von Ordnernamen, [] = Wurzel; members tatsächliche vollständige Asset-ID-Menge.
- folders: Liste {id,path}; path vollständiger nichtleerer Ordnerpfad; Eltern müssen vorhanden sein. Erster Vertrag nur eindeutig benannte Ordnerpfade, keine kollidierenden Geschwisterpfade; keine stillschweigende Bereinigung. Bestehende Ordner- und Album-IDs bleiben bei diesem kontrollierten Undo erhalten.
- proposals: Liste {id,title,folder,kind,members}; tatsächliche Vorschläge im beobachteten Scope, nicht Sollwerte und nicht aus Fixture-Wahrheit gebaut. Der abschließende Inhaltsvergleich ignoriert IDs, vergleicht aber Name, Ordner, Art, Mitgliedermengen einschließlich doppelter semantischer Vorschläge.
- ring: library (alle Assets), total, fully, partial, unsorted, open, outside, ignored, excluded (ganzzahlige disjunkte Kategorien nach F8 b), fully_ids (tatsächliche IDs der Liste „Sortiert“, nicht aus Ringzahl oder Sollwert rekonstruiert).
- pending_safe_ids: tatsächliche Proposal-IDs, für die der zweite echte Plan „Alle sicheren übernehmen“ eine Änderung plant. Nur erheben, wenn dieser Plan beobachtet wurde. Kein Ableiten aus bloß offenen Vorschlägen. before muss die Menge der tatsächlich gewählten sicheren Aktionen sein, wenn all_safe_selected belegt ist.
- remembered_album_ids: tatsächlich gemerkte Album-IDs in kontrolliertem Zustand; Vergleich before/final.
Jedes dieser Felder null = ungemessen, [] = gemessen leer. Fehlerhafte Schema-/ID-/Pfadbindungen führen zu ValueError, nicht PASS. Kein Anspruch auf vollständige Prüfung beliebiger realer Mediatheken oder Ordnerkollisionen.

**a148-lifecycle-context/1**: schema, data_class, app_commit, fixture_sha256, plan_sha256, trace_sha256 (Rohbytes), evidence_kind=native_reported|test_double, flags (genau build_verified, synthetic_input_replayed, action_plan_executed, inventory_complete, ring_complete, quiescent, history_controlled, all_safe_selected; bool). Unabhängiger Harness belegt Build, vollständigen Scope, tatsächliche Aktionsausführung, rematch, ruhende Analyse inkl. abgelaufener Lookup-Pause und keine unabhängigen Zustandsänderungen. Flags sind keine eigenständige Attestation. Unbelegte Voraussetzungen false; ungemessene Schritte null. Report: PASS/FINDING/UNMEASURED, Einzelchecks und konkrete Codes, Evidence-Klasse, Pins; not_a_gate=true. Keine Zusammenfassung von UNMEASURED als bestanden.

## Was genau abgedeckt ist
F6: exakt neue Alben nach tatsächlichem gewähltem Vorschlag; Erweiterung eines vorhandenen Albums nur Mitgliedermengen-Vereinigung, Titel und Ordner erhalten; andere Alben exakt unverändert; nur notwendige neue Ordner; Reanalyse verändert Inventar nicht; Undo und finale Analyse stellen Inventar wieder her; zweite sichere Übernahme plant nichts bei vollständiger vorheriger Auswahl; gemerkte Album-IDs zurückgesetzt.
F8: fünf echte Ring-Beobachtungsstufen, Partitionen und unabhängige Sortiert-Liste, Gesamtsumme invariant, vollständig sortiert sinkt durch Apply nicht, kein Sprung bei Reanalyse, Ring nach Undo/final exakt wie zuvor inkl. ID-Menge.
Teil von F5/F9: finaler Vorschlagsinhalt wie vor Apply (Name, Ordner, Art, Mitglieder), nicht IDs. StandIns/dismissed/withheld/matches, alle übrigen F9-Historien (unterschiedlicher Import, Löschung, Pause), F11 späte Fotos, Titelbild/Datum/Grundtext und tatsächliche native Lifecycle-Traces sind **nicht** Teil dieses neuen Vertrages. R-M5 bleibt getrennte unabhängige Area-/Eligibility-Prüfung; diese Ringprüfung ersetzt sie nicht. G5/G6/G9 benötigen weiterhin echte native Aktionen und breitere Generatorfälle. Keine Behauptung vollständiger A148-Abnahme.

## Nächster Anschluss
Claude: bereits gemergte native F6/F8-Tests nicht blind wiederholen. Aus diesen kontrollierten Tests einen tatsächlichen fünfstufigen Export plus unabhängige Ausführungs-/Kontextbelege liefern und gegen dieses Tool prüfen; vorab Übersetzung der Ringkategorien/Ordnerpfade prüfen. F6/F8-Output ist Lebenszyklusinvariante relativ zum beobachteten Vorschlag; die fachliche Richtigkeit dieses Vorschlags muss separat gegen R-M7/v2 gemessen werden. Kein externer Lauf aus dieser Lieferung.

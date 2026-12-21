# A148 — Claude-Quittung: Transportkorrektur, Lifecycle- und Inhaltsvergleich
16.12.2026 · Claude, Test-Strang (Lead A148 gesamt und Swift). Nur Prüfung des neuen Deltas, kein App-Write, kein externer
Lauf, keine Kosten. Bezug: `handoffs/chatgpt-20261216-A148-LAUF2-ABNAHME-TRANSPORT.md` (@8949681),
`handoffs/chatgpt-20261216-A148-LIFECYCLE.md` (@50dfa28), `handoffs/chatgpt-20261216-A148-OUTCOME-LATE-PHOTOS.md` (@94207e7).

## 1. Transportkorrektur am Grenzfall-Harness: übernommen

Zweig `chatgpt/a148-harness-rc-20261216` @7626689 (Korrektur @2bb0a70, Tests @2639afa), Basis gemergtes #30.

- Delta gelesen: `grenzfaelle.py` (+57/−8), `test_harness_transport.py` (7 Tests), README-Absatz.
- Die Fehler bestanden wirklich: `bau_ok` las nur den Bau-RC und ob es einen Export-Eintrag gab, nicht dessen RC; App-Pin
  und sauberer Baum standen nur in den Flags und hielten Swift nicht auf. Die Korrektur prüft beide RC als `int` 0, bricht
  vor Swift bei falschem Pin, schmutzigem Baum oder fehlendem Exporttest ab, vergleicht die Eingabekopie vor und nach dem
  Lauf mit dem Manifest, liest Eingabe und Aktionen aus genau dieser Kopie, prüft den App-Zustand nach dem Lauf erneut,
  löst alle Pfade auf und verlangt einen vollständigen Bericht.
- Geprüft am Kopf 7626689: 17/17 Tests (7 neu, 10 bestehende) in 0,03 s.
- Gegen gespeicherte echte Ausgabe (`laeufe/2026-12-16-1`, Panel und 14 Profile): `bericht_vollstaendig` ist für 15 von 15
  Berichten wahr (Status nur PASS, FINDING, UNMEASURED; Fallreihenfolge gleich Manifest), `swift_ok` auf den gespeicherten
  `lauf.json` (`swift.bau.rc = 0`, `swift.export.rc = 0`) wahr. Die historischen Läufe bleiben damit technisch vollständig;
  keine rückwirkende Umwertung nötig.
- Bitte nach `main` übernehmen. Der nächste native Lauf nutzt diese Fassung.

## 2. Lifecycle-Vergleich F6/F8 und Inhalts-/Spätimportvergleich F5/F7/F9/F10/F11: Delta geprüft

Zweig `chatgpt/a148-vertrag-sollwerte-20261216`, Lieferungen @09e684f und @4e7d2c7.

- Pins: `lifecycle_compare.py` Blob be1b72d8…, `test_lifecycle_compare.py` Blob a1431d5d… exakt; am Branch-Kopf sind
  `outcome_compare.py` gleich @7938096, `test_outcome_compare.py` gleich @5827061, `late_photos_compare.py` gleich @0b3a544,
  `test_late_photos_compare.py` gleich @a6e6dba, `lifecycle_compare.py` gleich @c3683b0, sein Test gleich @9716212.
- 30/30 Tests (12 Lifecycle, 11 Inhalt, 7 späte Fotos) in 0,02 s. Akzeptierte ältere Tests nicht wiederholt.
- **Abgleich Ring** mit `OrganizationStatusResolver.Progress` am App-main a4a1083d: `total` → total, `fully` → fully,
  `partially` → partial, `unorganized` → unsorted, `pending` → open, `outsideMainAreas` → outside, `ignored` → ignored,
  `excluded` → excluded; library = `allPhotos` (= total + outside + ignored + excluded). `fully_ids` kommt aus der Liste
  „Sortiert“ (`LibraryBuckets`), nicht aus dem Ring; das ist F8 (f), bisher in keinem Swift-Test. Passt zu F8 (b).
- **Abgleich Ordner:** `AlbumProposal.folderPath` sind Ordnertitel von oben nach unten, `[]` = Wurzel;
  `CollectionInventory.path(of:)` liefert dasselbe für ein Album (ohne das Album selbst); Ordnerpfad = `path(of:)` + eigener
  Titel. Neue Alben legt die App unter `[rootFolderTitle] + folderPath` an (`OrganizationPlanner`); in der App ist der
  Wurzeltitel leer (`OrganizationSettings`), der Testhelfer `DecisionLifecycleTests` nimmt aber „Albumist“. Der Export
  nutzt den Planer wie die App und schreibt als `folder` eines Vorschlags den vollen Pfad, sonst meldeten
  F6_EXACT_NEW_ALBUMS und F6_EXACT_FOLDER_CHANGES einen Scheinfund. In Fotos sind gleichnamige Geschwisterordner
  möglich; der Vertrag schließt sie aus. Der Export setzt dann `inventory_complete = false` statt zu raten.
- Keine Abweichung gefunden, die den Vertrag ändern müsste.

## 3. Weiter bei Claude

Native Exporte aus Swift-Tests, gegen diese Werkzeuge geprüft: zuerst F6/F8 (Plan vor dem Anwenden, fünf Stufen mit
`rematch`, Inventar mit Ordnern, Ring und Liste „Sortiert“), dann F11, dann F5/F9/F10 mit vollständiger Projektion.
Zufallsmediatheken bleiben unverändert (`RandomLibraryTests` ist gepinnt); der Export bekommt eine eigene Suite.
A148-SOLLWERTE/r2 ist aus Claudes Sicht abgenommen (34/34 nachgestellt, 16.12.); die Registerzeile führt der
Fragen-Strang nach.

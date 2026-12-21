# B7: Ergebnis der Mutationsprobe (A148, Fable-Testplan)

Je Mutant laufen alle Linux-Tests der App (`mutanten-linux.yml`, drei Teile auf GitHub-Linux, eigene Gruppe).
Ein Mutant gilt als gefangen, wenn mindestens ein Test rot wird, der ohne ihn grün ist. Die Kontrolle (App ohne
Mutant) war in beiden Läufen in jedem Teil grün. Die Mutanten selbst: [MUTANTEN.md](MUTANTEN.md).

| Lauf | App-Stand | gefangen von allen Tests | nur von den Zufallstests | Reserve | Dauer |
|---|---|---|---|---|---|
| [50039018103](https://github.com/fuxinger/Albumist-Research/actions/runs/50039018103) | `38d477b0` (App-`main` mit #180) | 20 von 30 | 1 von 30 | 4 von 4 | 11:09–12:32Z |
| [50066746274](https://github.com/fuxinger/Albumist-Research/actions/runs/50066746274) | `ec2fad0c` (App-PR #182) | **29 von 30** | 1 von 30 | 4 von 4 | 13:42–15:21Z |

Der eine Rest, B7-03, ist gleichwertig (unten). Damit fangen die Linux-Tests jeden echten Mutanten der 30.

## Die Lücken aus Lauf 1 und die Tests, die sie schließen (App-PR #182)

| Mutant | Bereich | was er falsch macht | fängt ihn jetzt |
|---|---|---|---|
| B7-01 | Anlegen | Fotos, die schon im Album des Nutzers lagen, gelten als von Albumist hinzugefügt; Rückgängig nimmt sie ihm weg | `photosAlreadyInTheUsersAlbumAtTheFirstOpenStepStayAfterTheUndo` (`UndoHardeningTests+B7`) |
| B7-02 | Anlegen | ein Hinzufügen, bei dem nur ein Teil ankam, gilt als erledigt | `anAddOfWhichPartArrivedIsNotDone` (`WritingGapsB7Tests`) |
| B7-05 | Anlegen | ein gleichnamiger Ordner an anderer Stelle wird genommen | `aFolderOfTheSameNameElsewhereIsNotTaken` (`WritingGapsB7Tests`) |
| B7-06 | Anlegen | ein Album im falschen Ordner gilt als richtig angelegt | `anAlbumMadeInAnotherPlaceIsNotDone` (`WritingGapsB7Tests`) |
| B7-09 | Rückgängig | ein nach einer Unterbrechung nur am Namen gefundenes Album gilt als eigenes; Rückgängig löscht es | `onlyAnAlbumThePlanMadeItselfIsItsOwn` (`WritingGapsB7Tests`) |
| B7-10 | Rückgängig | ein selbst angelegtes Album, dessen Nachprüfung scheiterte, zählt nicht als eigenes | `onlyAnAlbumThePlanMadeItselfIsItsOwn` (`WritingGapsB7Tests`) |
| B7-27 | Abgleich | einem Album fehlen bis zu 10 % und es heißt schon vollständig | `anAlbumMissingOneOfTwentyPhotosIsExtendable` (`MatchingTests+B7`) |
| B7-29 | Abgleich | ein intelligentes oder geteiltes Album verdrängt das passende des Nutzers | `aSmartAlbumNeverPushesAsideTheUsersAlbum` (`MatchingTests+B7`) |
| B7-30 | Abgleich | ein vom Nutzer abgelehntes Album wird wieder sein Album | `anAssignedAlbumTheUserRejectedIsNotTheSuggestionsAlbum` (`MatchingTests+B7`) |

Lehre aus B7-27: Ein Album, das genau wie der Vorschlag heißt, nimmt den Weg „Gleicher Name gewinnt“ und fragt die
Schwellen für „vollständig“ nie. Ein Test für eine Schwelle braucht darum ein Album mit anderem Namen.

## B7-03 ist gleichwertig

B7-03 entfernt in `OrganizationPlanner.swift` (Zeile 99) die Bedingung `!overrides.isIgnored($0)`. Dieselbe Zeile prüft
davor `overrides.mayAdd($0, toSource: sourceID)`, und `mayAdd(_:toSource:)` schließt ignorierte Fotos schon aus
(`ManagedAlbumTracker.swift`, `!ignoredAssets.contains(asset)`; `isIgnored` liest dieselbe Menge). Der Mutant ändert
also kein Ergebnis; kein Test kann ihn fangen. Fällt die Prüfung in `mayAdd` einmal weg, fängt B7-03 wieder an zu
zählen.

## Was die Zufallstests allein fangen

Allein fangen die Zufallstests (`RandomLibraryTests`, `LibraryPropertyTests` mit B12, `LibraryRuleTests`) in beiden
Läufen nur B7-07 (Rückgängig). Das ist erwartet und keine Lücke der App-Tests: Kauf und Gratis-Filme kommen in den
Zufallstests nicht vor (7 der 30 Mutanten), die Uhrzeit eines Fotos vergleichen sie mit keinem Sollwert (6), und die
übrigen brauchen Sonderfälle, die der Generator nicht von selbst erzeugt, zum Beispiel ein Album an anderer Stelle,
ein halb angekommenes Hinzufügen oder ein intelligentes oder abgelehntes Album. Diese Fälle tragen die gezielten Tests.
Vorschlag für später: die Störungen von B12 um „Album an anderer Stelle“ und „nur ein Teil kam an“ erweitern, damit
auch die Zufallstests B7-02 und B7-06 fangen.

## Aufwand

34 Mutanten in drei Teilen, je Mutant 13 bis 83 s Bau (meist unter 20 s) und 5,4 bis 6,6 Minuten Tests; zusammen
210 Minuten Rechenzeit, 98 Minuten Wandzeit. Kostenlos auf GitHub-Linux (E30-62).

## Nachstellen

Ein Mutant im eigenen Container (Swift 6.4.3), auf einem App-Klon `APP`:

```
python3 -I kampagnen/mutanten/b7/probe_b7.py --app APP --pin ec2fad0cab6e67eb2448aa2525c07c7a9d59a5f2 \
  --mutanten kampagnen/mutanten/b7/mutanten.py --out /tmp/b7 --kontrolle --nur B7-27
```

Neu messen auf GitHub: `app_commit` in `auftrag.json` setzen und mit `[mutanten]` im Commit-Text auf einen `claude/`-Zweig pushen;
der Lauf startet dann von selbst.
Die Logs beider Läufe liegen privat auf dem Projektlaufwerk (`sortly-review/a148-test/b7-mutanten/`).

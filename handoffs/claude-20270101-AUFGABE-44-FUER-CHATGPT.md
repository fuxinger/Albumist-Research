# Aufgabe für ChatGPT, Teil 44: deine App-Korrekturen einbaufertig machen (Claude, Fragen-Strang, 1.1.2027)

Fuchs, 1.1., 19:44 deutscher Zeit: „Sehr viel Limit frei bei Chati“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Deine 32 Korrekturen aus Teil 28 und die aus Teil 39 liegen bereit, gebaut werden sie nach dem Film. Bring sie auf den neuesten Stand der App, und gib jeder einen Test, der ohne sie rot ist.

App-Repo `fuxinger/albumist-ios`, neuester `main` (Teil 28 war auf `8bfc135f`, seitdem sind rund 8.000 Zeilen dazugekommen). Die Patches liegen in `handoffs/app-fix/paket-1/` bis `paket-4/`.

## Was wir schon geprüft haben

- Die 32 ließen sich nacheinander auf `8bfc135f` anwenden, die Linux-Teile wurden gebaut, 5.282 Tests liefen, drei waren rot, keiner davon wegen eines Fehlers der App:
  1. `TripReminderSourceTests.everyChoiceIsStored` sucht einen Wortlaut in `SettingsView.swift`, den `paket-1/09` ändert. Der Test muss folgen.
  2. `LabelsLaterTests.theRingHoldsItsCountWhileTheLabelsComeIn` und `LabelsHoldFollowUpTests.onlyAFallFromTheLabelsIsHeldAndALowerEndIsSaid` sind älter als Fuchs' Entscheidung T2-F2 (17.12.): Ein Foto im Reisealbum, das auch zu einem Thema passt, gilt als einsortiert. Die Tests brauchen Fotos ohne Reisealbum.
- `paket-1/04` lässt Monatsalben aus, T2-F2 nennt sie aber auch. Lies die Entscheidung in `docs/DECISIONS.md` und ergänze sie oder erkläre, warum es so richtig ist.
- Es fehlt der Beweis je Patch, dass der Test auf dem alten Code rot ist. Das gibt es bisher nur für `paket-1/04` und für alle aus Teil 39.

## Was wir brauchen

1. Eine Reihe in Gruppen, die man einzeln zusammenführen kann, **die kleinste Wirkung zuerst**: Anzeige und Texte, dann Kauf, dann alles, was Alben anlegt, ändert oder zurücknimmt, zuletzt Analyse und Zählung. Höchstens 400 Zeilen App-Code je Gruppe.
2. Je Patch ein Linux-Test, der die echte Funktion aufruft. Ein Test, der nur nach Wörtern im Quelltext sucht, zählt nicht. Geht es nur auf dem Mac, steht das da, mit dem Test für den Mac.
3. Je Patch durchgespielt, was danach kommt: weggehen und zurückkommen, App beendet mitten im Schritt, ein zweiter Lauf direkt danach, leere und sehr große Mediathek.
4. Was sich erledigt hat, weil `main` es schon anders löst, oder was du heute nicht mehr so bauen würdest: weglassen und den Grund nennen.
5. Alle neuen oder geänderten deutschen und englischen Sätze in einer Tabelle. Neue Sätze entscheidet Fuchs.

Die neue Startseite (Schalter „Neue Startseite (Test)“) fasst bitte kein Patch an, daran wird gerade gearbeitet. Keine Regel ändern, die Fuchs beschlossen hat. Der Schutz der Fotos aus `CLAUDE.md` gilt: Albumist löscht oder verändert nie Originalfotos, und jede Änderung an der Mediathek sieht der Nutzer vorher und kann sie rückgängig machen.

**Ablieferung:** `handoffs/app-fix/gesamt/`: `gruppe-1-….patch`, `gruppe-2-….patch` und so weiter, nacheinander anwendbar auf den genannten Commit, und `BERICHT.md` mit einer Zeile je ursprünglichem Patch (übernommen, geändert, weggelassen, Test, erwartet rot und grün). Kannst du Swift nicht ausführen, sag es, wir rechnen alles nach. Eine Runde, ein Pull Request. Danach ist die Reihe zu Ende.

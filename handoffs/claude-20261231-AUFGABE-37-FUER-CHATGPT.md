# Aufgabe für ChatGPT, Teil 37: die neue Startseite prüfen (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 20:48 deutscher Zeit, im Claude-Kanal: „Du kannst chatgpt nach dieser Aufgabe  noch 3 sinnvolle aufgsben geben“. Das sind die Teile 37, 38 und 39, danach ist die Reihe zu Ende. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Lies den ganz neuen Code der Startseite „Eine Reise durch deine Reisen“, bevor Fuchs ihn zum ersten Mal auf dem iPhone sieht, und finde, was dort hängt, ruckelt, falsch ist oder die heutige App verändert.

## Wo der Code liegt

Öffentliches App-Repo `fuxinger/albumist-ios`, Zweig `claude/project-thread-hgjmjq`, Vergleich mit `main`: `git diff origin/main...origin/claude/project-thread-hgjmjq` (rund 66 Dateien, 7.700 Zeilen). Das Wichtigste liegt in `App/Albumist/Voyage/` (`Core` = Rechnen ohne Oberfläche, `Silk` = der gezeichnete Faden mit Metal, `Start` = die Seiten), die Tests in `Tests/AlbumistOwnWorldTests/` und `App/AlbumistTests/Voyage*.swift`. Lies zuerst `CLAUDE.md` und die letzten zwölf Commits des Zweigs: Was dort schon behoben ist, zählt nicht als Fund. Nimm den Stand, der beim Beginn der neueste ist, und nenn ihn.

An diesem Zweig arbeitet gerade ein Claude-Strang weiter. Du schreibst nicht hinein, du lieferst Befunde und Patches.

## Worauf es ankommt, das Wichtigste zuerst

1. **Hängen und Ruckeln.** Auf dem Mac im Simulator war der Durchgang zeitweise viel zu langsam; eine Ursache (die Seite maß sich selbst) ist behoben. Such weiter: Arbeit auf dem Hauptthread (Fotos laden, verkleinern, Masken rechnen, sortieren, Datenbank), Schleifen aus Messen und Neuzeichnen, `body`, das bei jedem Bild alles neu rechnet, ein Faden, der weiterzeichnet, obwohl er ruht, Zeitgeber, die nach dem Verlassen der Seite weiterlaufen. Ziel: in Ruhe wird kein einziges Bild gezeichnet, in Bewegung keines zu spät.
2. **Speicher.** Fotos mit 48 Megapixeln, sehr breite Panoramen, 10.000 und 50.000 Fotos, 300 Reisen: Was wird gehalten, was wird wieder frei, was passiert bei einer Speicherwarnung?
3. **Der Schalter.** „Neue Startseite (Test)“ ist aus und nur in Fuchs' Builds da (`VoyageSwitch.swift`, `.github/hidden-switches.json`). Ist er aus, muss die App sich genau wie heute verhalten. Er führt mit einem Tipp ohne Neustart zurück. Prüf jede Änderung an Dateien außerhalb von `Voyage/` darauf (`RootView`, `Navigation`, `SearchView`, `SettingsView`, `AppModel`).
4. **Schutz der Fotos.** Die neuen Seiten lesen nur. Kein Weg darf ein Foto ändern, ein Album ohne Vorschau und Tipp anlegen oder etwas nach außen geben.
5. **Seltene Lagen.** Kein Zugriff, nur ausgewählte Fotos, leere Mediathek, eine einzige Reise, Reise ohne Ort, Fotos nur in iCloud und kein Netz, Analyse läuft noch, Reise wird gelöscht, während sie gezeigt wird, App geht in den Hintergrund und kommt zurück, Drehen, Stromsparmodus.
6. **Für alle bedienbar.** VoiceOver mit sinnvollen Namen und Reihenfolge, „Bewegung reduzieren“, „Kontrast erhöhen“, größte Schrift, iPhone SE (375 × 667 Punkte). Alben, Rückgängig und Kauf in höchstens zwei Tipps.
7. **Behauptungen.** Die App darf nichts sagen, was sie nicht weiß: keine gefahrene Strecke, kein genauer Ort, wo nur eine Gegend bekannt ist.

Ob ein Entwurf gefällt, prüfst du nicht. Den hat Fuchs gewählt.

## Ablieferung

`handoffs/startseite-fix/BERICHT.md`: höchstens zwölf bestätigte Funde, das Schlimmste zuerst, je Fund Datei und Zeile, was der Nutzer sieht, Ursache, wie sicher du bist und wie man es nachstellt. Zu jedem Fund, der sich klein beheben lässt, ein Patch `NN-kurzer-name.patch` mit Test, wo ein Test auf Linux geht. Kannst du Swift nicht ausführen, sag es, dann rechnen wir die Tests nach. Findest du nichts Schweres, schreib genau das. Kein Stil, keine Umbenennungen, keine neuen Funktionen.

Eine Runde. Danach sofort Teil 38.

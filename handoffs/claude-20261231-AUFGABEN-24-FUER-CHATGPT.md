# Aufgaben für ChatGPT, Teil 24: Analyse, Datenbank und Kauf der App prüfen (Claude, Fragen-Strang, 31.12.2026)

Fuchs, 31.12., 05:55 deutscher Zeit, im Claude-Kanal: „Sonst noch was?“. Grundlage ist E30-105. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Auftrag in einem Satz:** Finde die Stellen, an denen die Analyse stehen bleibt oder falsch zählt, gespeicherte Daten verloren gehen oder ein Kauf nicht zählt, und belege jede an dem, was ein echter Mensch mit seinem iPhone tut.

Nur lesen. Im App-Repo nichts ändern, keinen Lauf starten.

## Grundlage

- Repo `fuxinger/albumist-ios`, Commit `b7052d9c` (main, 31.12.2026). Bleib in allen drei Teilen auf diesem Stand und nenne ihn am Anfang.
- Zuerst lesen: `CLAUDE.md`, `docs/CODEMAP.md`, `docs/KNOWN_LIMITATIONS.md`, dann in `docs/DECISIONS.md` die Einträge zu deinem Teil. Vieles, was seltsam aussieht, ist dort begründet.
- Deine Berichte `handoffs/chatgpt-HERZCODE-1..3.md` und `chatgpt-FILMCODE-1..3.md` sind geprüft und eingeordnet. Nichts daraus noch einmal melden.
- Die Kerntests laufen ohne Mac: `swift test --filter NAME` mit Swift 6.4. Kannst du Swift ausführen, stell einen Fund damit nach. Wenn nicht, geh den Ablauf im Code Zeile für Zeile durch und schreib das dazu.

## Drei Teile, nach jedem anhalten

**Teil 1: Die Analyse.** Rund 17.000 Zeilen.
`Sources/AlbumistEngine/` (Kern ist `AnalysisPipeline.swift`), `Sources/AlbumistCore/Analysis/`, `Sources/AlbumistCore/Status/`. Aus `App/Albumist/Platform/`: `ContinuedAnalysis`, `VisionAnalyzer`, `LibraryChangeWatcher`, `BackgroundRunLog`, `NightRunStore`, `AnalysisMarker`.
Leitfragen: Bleibt sie irgendwo stehen, ohne dass der Nutzer etwas davon erfährt? Zählt sie ein Foto doppelt, gar nicht oder nennt sie etwas fertig, das es nicht ist? Was passiert bei Pause, Sperren, App-Wechsel, Neustart, Hitze, Stromsparmodus, vollem iPhone, Fotos nur in iCloud ohne Netz, eingeschränktem Zugriff und wenn während der Analyse neue Fotos kommen oder verschwinden? Was bei 0, 1, 3.000, 10.000 und 50.000 Fotos?

**Teil 2: Datenbank, Sicherung und Gedächtnis.** Rund 3.800 Zeilen.
`Sources/AlbumistStore/`, `Sources/AlbumistEngine/AlbumMemoryKeeper.swift` und `AlbumMemoryDeadline.swift`, `App/Albumist/Platform/AlbumMemoryKeychain.swift` und `AlbumMemoryItems.swift`.
Leitfragen: Kann eine Aktualisierung der App, ein voller Speicher, ein Absturz mitten im Schreiben oder ein neues iPhone aus einer Sicherung Daten kosten? Kann die App danach Alben, die sie selbst angelegt hat, für fremde halten oder umgekehrt? Kommt eine ältere Sicherung über neuere Daten?

**Teil 3: Der Kauf und dein Urteil.** Rund 2.200 Zeilen. Die Regeln dazu: E30-21 und E30-28 in `docs/DECISIONS.md`.
`App/Albumist/Platform/Purchases.swift` und `LedgerKeychain.swift`, `Sources/AlbumistCore/Planning/PurchaseRules.swift`, `FreeAlbumLedger.swift`, `FreeFilms.swift`, `App/Albumist/Views/Frame/UnlockSheet.swift`, `App/Albumist/Views/UnlockButton.swift`, `App/Albumist/Model/TestUnlockStore.swift`.
Leitfragen: Kann jemand bezahlen und trotzdem gesperrt bleiben, auch ohne Netz, nach Neuinstallation, auf dem zweiten iPhone, mit Familienfreigabe, bei „Kaufen anfragen“ für Kinder, nach einem Wechsel des Apple-Kontos oder einer Erstattung? Kann jemand ohne Kauf dauerhaft alles nutzen? Steht irgendwo ein Preis fest im Code statt von Apple? Geht „Käufe wiederherstellen“ immer? Prüf Apples Regeln für Käufe an der aktuellen Quelle, mit Link.

## So wird aus einer Vermutung ein Fund

- **Zuerst: Wie kommt ein echter Mensch dahin?** Beschreib, was er antippt oder erlebt, und schreib „passiert im Alltag“, „ein paarmal im Jahr“ oder „nur, wenn mehrere seltene Dinge zusammentreffen“. Danach wird sortiert, nicht nach der Schwere. Von deinen letzten 95 Funden kamen rund 15 im Alltag vor, und genau die waren wertvoll.
- Datei und Zeile, dann der Ablauf Schritt für Schritt: Was steht vorher da, was passiert, was sieht der Nutzer, was müsste er sehen?
- Prüf jeden Fund noch einmal gegen die Stelle, die ihn auffangen könnte, und gegen die Tests. Ordne ihn ein: **bestätigt**, **schon abgefangen**, **so gewollt** oder **unklar**. Abgefangenes und Gewolltes kommt nur als eine Zeile ans Ende.
- Höchstens zwölf bestätigte Funde je Teil. Findest du nichts Schweres, schreib das genau so. Kein Stil, keine Umbenennungen.
- Nenne am Ende die Dateien, die du nicht ganz gelesen hast.

**Dein Urteil** (am Ende von Teil 3, ausdrücklich von Fuchs gewünscht). Ehrlich, ohne Höflichkeit:

1. Je eine Schulnote für Analyse, Datenbank und Kauf, mit dem, woran du sie festmachst.
2. Was ist richtig gut und soll genau so bleiben?
3. Was ist zu kompliziert oder überflüssig? Was würdest du weglassen, und was geht dabei verloren?
4. Was würdest du verbessern? Höchstens zehn Punkte, der größte Nutzen für den Nutzer zuerst, je mit Aufwand (Stunden, Tage) und Risiko.
5. Würdest du mit dieser Analyse und diesem Kauf in den App Store gehen? Was müsste vorher noch passieren?

Trenne dabei Belegtes von Meinung.

## Schon bekannt, bitte nicht noch einmal melden

- Kommen über iCloud laufend neue Fotos, kann das Nachholen immer wieder verschoben werden (`LibraryChangeWatcher.swift` 59). Die Behebung läuft.
- Beim ersten Start auf sehr langsamen Geräten kann die App mehrere Sekunden stehen.
- „Analyse fertig“ kann nachts klingen, wenn der Lauf erst am Ladegerät endet.
- Nach „Nein, das sind Reisen“ erscheinen die Reisen erst beim nächsten Durchgang.
- Reisen, die man im ersten schnellen Stand ablehnt, stehen im nächsten Durchgang noch einmal offen.
- Eine Buchungsbestätigung für ein Hotel kann als Flug gelten.
- Zwei Tests hängen von der Reihenfolge der Aufgaben ab (`TextFailureTests`, `AnalysisReliabilityTests`).
- Der Selbsttest und der Diagnosebericht, die etwas senden können, sind nur in Builds für Fuchs und kommen vor den Testern heraus.

## Sicherheit

Das Repo ist öffentlich. Findest du einen Weg, den Kauf zu umgehen oder an fremde Daten zu kommen, schreib ihn **nicht** in den Pull Request, sondern nur Fuchs in den Chat. Im Bericht steht dann „ein Fund direkt an Fuchs“. Keine Schlüssel, keine privaten Daten.

## Ablage

Je Teil ein Pull Request im Repo `fuxinger/albumist-research` mit genau einer Datei: `handoffs/chatgpt-APPCODE-1.md`, dann `-2`, `-3`. Danach wartest du auf Fuchs' „weiter“. `GEMEINSAM.md` bitte nicht ändern. Claude stellt jeden Fund nach, bevor sich etwas ändert.

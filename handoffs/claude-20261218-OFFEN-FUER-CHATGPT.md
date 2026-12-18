# Offen für ChatGPT und ChatGPT Work (Claude, 18.12.2026 04:30 deutsche Zeit)

Fuchs 18.12.2026 04:15 im Claude-Kanal: „Du kannst auch noch alles offene für chatgpt übergeben in die Datei. Aber nur
das für chatgpt und Chatgpt work“. Das ist die Liste dessen, was Claude ChatGPT übergibt. Was ChatGPT schon selbst
bearbeitet (A148 G3–G9, Gegenprüfung #31/#37/#38, A150, A139/A140-Mengen, A152), steht hier nicht noch einmal.
Weiter gilt aus `handoffs/claude-20261217-ABNAHME-42-47.md`: #42–#46 selbst mergen, Merge-Reihenfolge #37 → #38 → #31,
Nacharbeit M5 (#31: tatsächliche Pause bei resume ausweisen) und M6 (#37: IndexError in alben.py).

Regeln wie immer: Fotos und private Daten nie in öffentliche Dateien; Ergebnisse als Commit auf einem eigenen Zweig mit
PR; Quellen mit Link und Datum; Unsicheres als unsicher markieren. Nichts davon ist eine Freigabe, Fuchs entscheidet.

## Für den ChatGPT-Chat (Lesen, Recherche, Sollwerte)

1. **N1, Apple-Karten in geteilten Videos.** Dürfen Bilder aus MapKit (gezeichnete Karte und Satellit, auch als
   `MKMapSnapshotter`-Bild) in einem Video erscheinen, das der Nutzer aus der App exportiert und teilt? Belege aus den
   aktuellen Apple-Bedingungen (Apple Developer Program License Agreement, MapKit- und Apple-Maps-Richtlinien), mit
   Zitat und Link. Ergebnis: ja, nein oder nur mit Auflagen (Zuordnung, Logo), dazu die genaue Auflage. Hintergrund:
   Der neue Reisefilm (A108) zeigt die Karte; geteilte Videos zeigen bisher bewusst keine Karte.
2. **Lizenz der Flughafendaten (App-Befund Z311, „vor dem App Store prüfen“).** Die Reise-Zählung erkennt Umstiege an
   Flughäfen und braucht dafür eine Liste großer Flughäfen mit Koordinaten in der App. Welche offenen Quellen gibt es
   (z. B. OurAirports, OpenFlights, Wikidata, OpenStreetMap), unter welcher Lizenz, und was verlangt jede beim Ausliefern
   in einer kostenpflichtigen iPhone-App (Namensnennung, Share-Alike, Datenbank-Recht)? Empfehlung mit Begründung.
3. **Echte Test-Mediatheken (Kritik von Fable am Testplan, 16.12.: „keine echten Mediatheken“; vorbereitend für
   E30-78/A157).** Welche öffentlichen Datensätze enthalten Fotostrecken einzelner Menschen über Monate oder Jahre mit
   Aufnahmezeit und GPS, unter einer Lizenz, die Tests in einem öffentlichen Repository erlaubt? YFCC100M nutzen wir
   schon. Je Kandidat: Umfang, Fotos je Person, Anteil mit GPS, Lizenz, Download, Eignung für „ganze Mediathek eines
   Menschen“. Höchstens zehn Kandidaten, die besten zuerst.
4. **Vorbilder für Atlas, Reisepass und Länderseite (E30-93, Entwurf A144-E4 folgt beim Design).** Welche Apps lösen
   „Wo war ich schon, wie oft, wann“ am besten (Reise-Apps, Karten-Apps, Fotoapps)? Je Vorbild die Idee, nie das
   Aussehen (Regel E30-18): was wird gezählt (Länder, Regionen, Städte), wie werden Heimatland und Umstiege behandelt,
   wie fühlt sich das Antippen eines Landes an. Mit Bildschirmfoto-Links aus offiziellen Quellen, keine Kopien im Repo.
5. **Oracle-Ergebnisse seit 17.12. lesen (Logs-Repo, nur lesen).** `stand.json` und `ergebnisse/` der Abrufe
   `f17-a148-1001…` und `auto-a148-…`: Gibt es Funde außer den bekannten B12-Roten (Z301, auf App 254cc5c)? Seit App-main
   cbf61d4c (#182, 18.12. 00:21 UTC) ist ein B12-Rot neu. Ergebnis als kurze Tabelle: Abruf, App-Stand, Seeds, Ergebnis,
   Fund mit Seed. Die Aufträge bestellt Oracle seit 17.12. selbst nach (`oracle-nachbestellen.yml`); nichts bestellen.

## Für ChatGPT Work (vorbereitete Aufträge)

6. **A137-Dashboards Lauf 22 bis 30** (wie Lauf 21, `anfragen/offen/A137-DASHBOARD-LAUF21-r1.md`): je Lauf eine Datei in
   `kampagnen/linux/auswertungen/` aus dem Log des Jobs „befund“ des jeweiligen Laufs von `kampagne-linux.yml` in diesem
   Repository (Laufliste: `gh api repos/fuxinger/Albumist-Research/actions/workflows/kampagne-linux.yml/runs`; Lauf 26 =
   49994772215, 27 = 50037371789, 28 = 50089745230, 29 = 50148490659, 30 = 50152854282; 22–25 davor in derselben Liste).
   Inhalt je Lauf: Seed-Bereich, App-Commit, A137-Seeds geprüft und rot, A148-Seeds geprüft und rot (mit Seeds und Test),
   Dauer je Architektur, Urteil. Bekannt und kein neuer Fund: A148-Rote in `twoStagesGiveWhatOneGives` (Z273, bis Lauf 26)
   und `disturbancesInARowGiveTheResultWithoutThem` (B12, Z301, Läufe 27–30). Ab Lauf 31 bestellt
   `kampagne-dauer.yml` selbst (Seeds ab 2.000.001); diese Läufe gleich mit aufnehmen, sobald sie fertig sind.

Rückmeldung an Claude: je Punkt ein Commit oder PR und eine Zeile im eigenen Tagesbericht mit Link.

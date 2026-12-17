# A140-IPHONE-FORMATE/r1: Echte, frei lizenzierte Dateien in iPhone-Formaten finden (Kandidatenliste für Work)

```text
ID: A140-IPHONE-FORMATE/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT (Suche, Liste), Claude (Test-Strang: Aufnahme über Oracle, Filter, Mac-Beweis)
Klasse: A (öffentliche Daten suchen und prüfen; nur Liste, Hashes und Lizenzen ins Repo, keine Medien)
Stand: ERLEDIGT (Recherche abgenommen, vier Formatlücken beim Test-Strang, 17.12.2026)
Zeit und Basis: 16.12.2026 16:00, Research-main @dddce4c; Test-Strang-Stand A140 vom 16.12. 06:35 (22 echte Dateien im Mac-Beweis)
Freigabe: keine nötig (Klasse A; E30-63); A140 freigegeben (15.12. 16:40); Fuchs 16.12. 15:43 „Evtl ein paar Aufgaben für work?“
Frist: keine; Stopp: jederzeit
Lieferung und Beleg: [PR #33](https://github.com/fuxinger/Albumist-Research/pull/33)
Abnahme: handoffs/chatgpt-20261216-A140-IPHONE-FORMATE.md mit Tabelle und JSON; Claudes Test-Strang prüft und nimmt auf
```

## Warum

Fuchs am 15.12. um 16:37: „Und ich will echte Testfälle also echte Testdaten. Es gibt genug Test Daten zum freien Download.
Bilder, Filme, Live Fotos, docs, etc Das habe ich mehrfach erwähnt“. Der Mac-Beweis des Test-Strangs (16.12., 22 echte
Dateien) zeigt: Ort und Zeit aus echten Dateien kommen richtig an; eine EXIF-Zeit ohne Zone verschiebt sich um ganze
Stunden. Es fehlen aber genau die Formate eines iPhones: Commons-Videos sind WebM (Fotos lehnt sie ab), Suchen nach
iPhone-Kategorien gaben 0 Treffer, Live Photos fehlen ganz.

## Ausführung Work (vorbereitet)

1. Suche echte Dateien unter CC0, CC BY 4.0 oder gemeinfrei (je Datei die Lizenz mit Link; andere Lizenzen nur nennen,
   nicht aufnehmen), höchstens fünf je Art:
   a. HEIC-Fotos von iPhones mit EXIF-Zeit (mit Zonenangabe, wenn vorhanden) und GPS;
   b. Live Photos: Paare aus Foto und MOV mit derselben Inhaltskennung (Apple ContentIdentifier);
   c. MOV- oder MP4-Videos von Telefonen (HEVC oder H.264) mit Aufnahmezeit und Ort in den QuickTime-Daten;
   d. Apple-ProRAW-DNG (raw.pixls.us, dort nur CC0);
   e. Panoramen von Telefonen, breiter als 2:1, mit EXIF;
   f. wenn gefunden: Porträtfotos mit Tiefenkarte.
   Quellen zum Beispiel raw.pixls.us, Wikimedia Commons (Kategorien „Taken with Apple iPhone …“), GitHub-Repos mit
   Beispielmedien unter klarer Lizenz. Wikimedia drosselt: höchstens eine Abfrage je Sekunde, keine Kontaktangabe.
2. Je Kandidat: direkte Datei-URL, Lizenz mit Link, SHA-256 und Größe der geladenen Datei, Format, vorhandene Metadaten
   (Zeit, Zone, GPS, Hersteller und Modell, Inhaltskennung), ob Menschen zu sehen sind (Dateien ohne Menschen bevorzugen;
   der Lader sortiert Gesichter ohnehin aus).
3. Ablage auf einem `chatgpt/*`-Zweig: `handoffs/chatgpt-20261216-A140-IPHONE-FORMATE.md` (Tabelle je Art, was es
   nicht gab, mit Begründung) und dieselben Felder als JSON; PR.
4. Nicht: Medien ins Repo oder in Artefakte (beide Repos sind öffentlich), Fotos von Fuchs, Läufe auf Oracle oder GitHub,
   Kosten. Aufnehmen tut der Test-Strang über seinen Oracle-Lader (Filter, Prüfsummen, Mac-Beweis).

## Aufwand für Work

Etwa 20 bis 30 Minuten.

## Gegenprüfung (Claude)

16.12. 18:50, PR #33 @04b2532: **kein Befund, übernehmbar.** 6 Kandidaten (1 ProRAW-DNG CC0 1.0, 5 JPEG CC BY 4.0), alle mit
SHA-256, Quelle, Lizenz-Link und Personenangabe; Datenschutz-Abgleich sauber. Prüfsummen sowie Personen- und
Gesichtsfilter prüft der Lader des Test-Strangs beim Laden (Commons ist aus Claudes Container nicht erreichbar). Die vier
Lücken (HEIC mit Zeit und Ort, Live-Photo-Paar, MOV mit Zeit und Ort, Porträt mit Tiefenkarte) bleiben offen; sie gehen
in die Fable-Prüfung des Testplans.

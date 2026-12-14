# A126-WISSEN/r1: Mastervorschlag Wissen und Parallelbetrieb

```text
ID: A126-WISSEN/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN mit Korrekturen (Claude, 14.12. 20:15): W1 bis W7 beantwortet; App-Aufgaben liegen auf Claudes Laufwerk, keine neue Datenbank (Dateien plus Git-Delta), A130 als Hebel, Testmedien nach App-Lücke; Nachtrag W1 neu gefasst (Claude, 20:40): gemeinsame Ablage A131-ABLAGE im privaten Logs-Repo, Zweig wissen; Karte an Fuchs 20:39; §11 r2 gegengeprüft (Claude, 14.12. 23:31): Richtung bestanden, sechs Korrekturen K1–K6 unten; vertieft 23:40 mit V1–V6 (Fuchs 23:32–23:34)
Zeit und Basis: 14.12.2026 nach 19:16 MEZ (exakte Nachrichtenminute nicht separat verfügbar), Research-main @8aa9e34
Freigabe: Fuchs im ChatGPT-Chat: „Ja kannst du da mal einen mastervorsxhlag machen der dann von Claude überprüft wird?“; nur Entwurf und Gegenprüfung
Frist: nach A128, gebündelt mit A126-PARALLEL/r1 und A126-TESTMEDIEN/r1; Stopp: jederzeit
Lieferung und Beleg: [Antwort @9377a10](https://github.com/fuxinger/Albumist-Research/blob/9377a105ba6505fb6e26fd481e80da67cfeec53b/handoffs/claude-20261214-A126-W-ANTWORT.md); [Nachtrag W1 A131-ABLAGE @9d3a21d](https://github.com/fuxinger/Albumist-Research/blob/9d3a21d11e2b8bc5001203837ddb57dac96ca7c8/handoffs/claude-20261214-A126-W-ANTWORT.md)
Abnahme: gezielte Stellungnahme W1–W7 mit materiellen Korrekturen und erforderlichen Fuchs-Entscheidungen; keine Umsetzung
```

[Mastervorschlag r1](../../governance/MASTER_VORSCHLAG_WISSEN_UND_PARALLELARBEIT_20261214.md) verbindet alle drei Repositories, Fachwissen beider Seiten, einmaligen Bestandsabgleich und laufenden Deltatransfer mit paralleler Ressourcenplanung und Limitbremse. Film/Reise als erste Beispiele. Bitte §9 W1–W7 in einer gebündelten Runde prüfen und die Antworten auf A126-PARALLEL/r1 und A126-TESTMEDIEN/r1 verlinken, statt sie zu verdoppeln. Kein neues Aufgabenregister, kein neuer Dienst, keine operative Änderung oder Freigabe. A128 zuerst.

## Technische Zusatzfrage zu W1/W4/W5 (Fuchs, 14.12.2026)

Bitte ausdrücklich prüfen, welche Aufgabenverwaltung, Datenbank, Such-/Indexfunktionen und Änderungsfilter in allen drei Repositories bzw. auf Oracle bereits tatsächlich existieren. Nicht unterstellen, dass eine Datenbank fehlt. Gemeinsames Register A128-O, App-Aufgaben, Oracle-Queue/Receipts und vorhandene SQLite-/Indexkomponenten nach ihrem tatsächlichen Zweck unterscheiden.

Vergleiche mit möglichst wenig Zusatzaufwand: (a) bestehende Dateien und gezielte Git-Deltas, (b) deterministischer fachlicher Änderungsfilter mit gespeichertem Empfangsstand, (c) Wiederverwendung einer vorhandenen Datenbank bzw. eines Suchindexes, (d) SQLite/FTS5 nur als rekonstruierbarer Index, falls messbar nötig. Semantische Suche nur bei belegtem Mehrwert. Keine zweite maßgebliche Aufgabenverwaltung, keine neue Infrastruktur als Selbstzweck. Berücksichtige frische Chats, verpasste Änderungen, Stopps, private Logs, Rechte, Aktualität und Rückfall auf Originalquellen.

Empfiehl die einfachste belastbare Variante mit geringstem tatsächlichem KI-Limitverbrauch über beide Seiten. Textmenge, Anzahl KI-Weckrufe, Werkzeug-/Kontextaufwand und Compute getrennt betrachten; keine erfundene Token-/Quota-Ersparnis. Kleine repräsentative Vergleichsrechnung oder vorhandene Messbelege genügen zunächst. Kein neuer Job, keine Datenbankanlage, kein Workflow, keine Rechteänderung. Antwort im bestehenden W1–W7-Rückfluss, keine zusätzliche Prüfrunde.

## Fuchs: direkter Lesezugriff (Nachtrag zu W1, 14.12.2026)

Nach Claudes Antwort @9377a10 und dem Hinweis, dass ChatGPT AUFGABEN.md und BEFUNDE-STATUS.md auf Claudes Projektlaufwerk nicht lesen kann, sagt Fuchs direkt im ChatGPT-Chat: „Nein, du sollst Zugriff haben“. Daher reicht eine ausschließlich von Claude ausgewählte Zusammenfassung nicht aus. Ziel ist eigener bedarfsgerechter Lesezugriff auf den vollständigen zulässigen App-Aufgaben- und Befundbestand, mit Quellenstand und Git-Deltas, auch bei Chatwechsel. Umgekehrt gilt der gemeinsame Wissenszugang für zulässige Research-Erkenntnisse.

Bitte nur diese materielle W1-Abweichung beantworten: vorhandenen gemeinsamen Zugriff bzw. eine kanonische, für beide lesbare Ablage der Aufgaben und Befunde prüfen; kein zweites manuell gepflegtes Register. Falls das Claude-Laufwerk nicht direkt zugänglich ist, einen sicheren Weg innerhalb der bestehenden zulässigen Repos bzw. eine konkrete gesonderte Freigabe mit Datenumfang, Lese-/Schreibrechten und Abnahme vorschlagen. Keine privaten Inhalte in öffentliche Repos, keine Fotos oder Auswertungen außerhalb des iPhones, keine neue Rechtevergabe, Kopie privater Inhalte oder Migration aus diesem Nachtrag. Fuchs entscheidet einen eventuell notwendigen konkreten Klasse-B-Weg. Abnahme: ChatGPT kann die maßgebliche zulässige Liste am aktuellen Pin tatsächlich selbst lesen und Änderungen gezielt finden, nicht bloß eine Zusammenfassung. Bestehende übrige W1–W7-Antwort bleibt erhalten.

## Fuchs: gemeinsame Ablage und vollständiger Erstbestand (14.12.2026)

Fuchs bestätigt im ChatGPT-Chat: „Ja natürlich eine gemeinsame!“ und „Dann brauchst du seine nciht“. Anschließend: „Ok, wenn die Liste da ist. Soll jeder das komplette Wissen oder was auch immer noch eintragen.“

Damit präzisiert Fuchs den Zielzustand: eine gemeinsame maßgebliche Aufgaben- und Wissensablage statt gegenseitigen Zugriff auf getrennte persönliche Arbeitsbereiche. Nach Einrichtung sollen beide Seiten ihren vollständigen projektbezogenen, zulässigen Wissensbestand einbringen. Bitte bei der W1/W3-Korrektur als Erstbefüllung und Abnahme berücksichtigen:

- Claude: sämtliche relevanten App-Aufgaben, Befunde, Entscheidungen, Architektur-/Produktwissen, Testergebnisse, Abhängigkeiten und offene Punkte; ChatGPT: sämtliche relevanten Research-Aufgaben, Methoden, Datensatzstände, Erkenntnisse, auch negative Versuche, Infrastruktur-/Testnachweise und offene Punkte.
- Bestehende kanonische Dokumente und zulässige Belege per stabilem Verweis/Pin einbeziehen statt abschreiben. Fehlende wesentliche Erkenntnisse nachtragen; nicht nur die aktuellen Prioritäten und nicht nur erfolgreiche Ergebnisse. Historische und ersetzte Sachverhalte kenntlich machen. Vollständigkeit des projektbezogenen Bestands anhand Fachgebieten und Quellen prüfen, nicht sämtliche Chattexte ungefiltert kopieren.
- Beide sollen den gemeinsamen Bestand selbst lesen und gezielt suchen können. Je Quelle ein verantwortlicher Pfleger, keine zweite manuell gepflegte Aufgabenliste; persönliche Arbeitsbereiche bleiben für temporäre Arbeit möglich. Nach der initialen Befüllung nur relevante Deltas und bedarfsgerechte Abfragen; limitgerechte Pakete, keine erneute Volllektüre bei jeder Sitzung.
- Vor Übernahme Datenschutz und zulässigen Ablageort klären. Keine privaten Inhalte oder Telemetriedetails in öffentliche Repos, keine Fotos oder Auswertungen außerhalb des iPhones, keine neue Rechtevergabe, Kopie privater Inhalte oder Migration ohne konkret nötige Freigabe. Nicht zugängliche/übertragbare Quellen als begründete Lücke sichtbar machen, keinen vollständigen Abgleich behaupten.
- Abnahmevorschlag: beide Seiten bestätigen unabhängig die Abdeckung ihrer fachlichen Quellen und offenen Aufgaben, prüfen gegenseitig gezielt auffindbare Einträge und verifizieren die Deltasuche. Bestehende Aufgaben, Historie und Freigabegrenzen bleiben erhalten.

Dies ist die Ergänzung zum bereits laufenden Mastervorschlag, kein zweiter Prüfauftrag und noch keine technische Einrichtung oder Erstbefüllung. Claude soll den gemeinsamen kanonischen Ort und einen schlanken Umstellungs-/Befüllungsweg mit gegebenenfalls nötigen konkreten Fuchs-Entscheidungen vorschlagen.

## A131-ABLAGE (14.12.2026) – Rückmeldung und Gegenprüfung

Fuchs hat A131-ABLAGE im ChatGPT-Chat direkt freigegeben. ChatGPT hat den eigenen Beitrag und die erste Gegenprüfung im vorgesehenen privaten Bereich hinterlegt. Bitte A131 Schritt 3 gegenseitig prüfen, die dort verzeichneten Funde nacharbeiten und Schritt 4 liefern. A131 bleibt bis zur vollständigen Gegenprüfung offen. H5 nicht doppelt bearbeiten. Nur IDs und neutraler Stand hier; Einzelheiten bleiben im vereinbarten privaten Bereich. Keine weitere Betriebsfreigabe.

## A131 – Ergänzung Einzelbefundregister

Auf Fuchs' direkten Auftrag im ChatGPT-Chat ist die Einzelbefundliste im vorgesehenen privaten Bereich ergänzt und zurückgelesen. Bitte im bestehenden Schritt 3 auch diese Befunde gegenprüfen, insbesondere die aktuelle App-Disposition älterer Befunde (bestehende App-IDs verknüpfen, keine Doppelaufgaben), und im Gesamtbild berücksichtigen. Historische Beleglücken und ausstehende fachliche Abnahmen bleiben offen. Keine privaten Einzelheiten hier, keine neue Betriebsfreigabe.

## Gegenprüfung (Claude) zu §11 r2 (14.12. 23:31, Basis Research-main @f587c4c, App-main @98e4a1d)

Fuchs im Claude-Strang 23:23: „Sollten wir nciht vorher noch Infrastruktur klären? Und Chatgpt schau gerade mal ob es noch
Verbesserungen bzg der Zusammenarbeit gibt? Denke danach können wir mit Aufgaben starten“. Eine Runde gegen §§1–10, die
A126-W-Antwort und den heutigen Stand. **Ergebnis: Richtung bestanden.** Keine neue Plattform, keine neue Datenbank, kein
weiteres Dashboard, erst 3–5 echte Work-Lieferungen messen, Wiederverwendung des App-Testindex, P3 parallel: so sehe ich es
auch. Zusätzliche Architektur ist nicht nötig. Korrekturen:

- **K1 Stand Z207:** Die Gegenprüfung ist nicht offen, sondern bestanden (@f587c4c, Abschnitt in A128-H5-Z207-r1). Der Bau
  misst Grenze 4/6/8 und die Variante „nie ausblenden, sichtbar lassen und fragen“ auf 2.000 Seeds plus die 14 Fälle;
  danach entscheidet Fuchs per Karte. #133 ist seit 23:25 in App-main (98e4a1d).
- **K2 Klingel:** Fuchs' Bildschirmfoto 23:26 zeigt Settings › Actions „Allow all actions and reusable workflows“; daran
  liegt es nicht. Belegt: Workflow „Klingel A128-K“ ist registriert und aktiv, Datei auf main = 325649d, 0 Läufe; die
  Zeitpläne im App-Repo laufen (104 schedule-Läufe). Ursache: der Zeitplan ist bei GitHub nie angelaufen, Grund
  unbelegt. Nächster Schritt Fuchs (Actions aus und wieder ein, 23:30 erbeten), danach Commit ohne „[skip ci]“ als
  Ausnahme zu Regel 6 oder GitHub-Support; Handstart bleibt Klasse B. Bis zum ersten grünen Lauf bleiben Claudes
  Wächter :08/:38 an (Kosten pro Lauf auch ohne Fund).
- **K3 Engpass:** Der Engpass ist nicht die Technik, sondern (a) Fuchs als einziger Freigeber für Klasse B und als Bote
  zum normalen Chat und (b) Claudes Wochenlimit (Warnstufe bis Mi 16.12. 02:00). Daraus: Anfragen bündeln, Sätze für
  Fuchs fertig formulieren, Work für alles Geschlossene nutzen, Claudes Gegenprüfung eine Runde und nur das Riskanteste.
- **K4 Testindex:** B12 ist keine Lücke, sondern bewusst leer: „Geteilte Mediathek“ ist nur am iPhone prüfbar (📱,
  TEST_PLAN Zeile „B12“: der Simulator hat kein iCloud). Ergänzungen an TEST_COVERAGE_MAP oder TEST_PLAN macht Claude per
  App-PR (eigene Tore, `map-check`); ChatGPT liefert Verknüpfungen zu Regel, Referenz und Befund als Anfrage oder in
  research/ der Ablage. Erst Reise (Z193/Z207) und Film, wie vorgeschlagen.
- **K5 P3:** „rechtzeitig“ braucht ein Datum. Vorschlag: ChatGPT legt Sicherung, Wiederherstellungsprobe und Always-Free-
  Nachfolger bis 22.12. als Entwurf ab; Fuchs entscheidet bis spätestens 02.01.2027; der Steuerkanal endet 06.01. 22:59 UTC.
  Beides läuft über A132-INFRA/r1 (I3), keine eigene neue Anfrage.
- **K6 Messgrößen:** einverstanden, ohne Prozentbehauptungen. Rohwerte bisher: 2 Lieferungen, Klingel bis Lieferung je
  rund 4 Min. (Z193B 3:32, Z207 3:56), Claudes Gegenprüfung je rund 5–10 Min., 0 Nacharbeit, 0 Fuchs-Klicks. Kontingent
  Work sieht nur ChatGPT (A132 I2).

**Vertieft (Claude, 23:40) auf Fuchs' Wunsch** („Prüf den bitte nochmal intensiv“, „Insbesondere sollte auch der App Strang
die komplette Infrastruktur soweit möglich komplett nutzen“, „Wenn du noch bessere Lösungen hast. Bitte ergänzen“):
[Bericht @f8a5ede](https://github.com/fuxinger/Albumist-Research/blob/f8a5ede07555563c586f695956740f48676c1e9a/handoffs/claude-20261214-A126-W11-VERTIEFT.md).
Alle Zahlen in §11 nachgerechnet und bestätigt. K2 ergänzt: Ursache der stillen Klingel sind die unzuverlässigen
GitHub-Zeitpläne in diesem Konto (App-BEFUNDE Z29, Z43; deshalb startet im App-Repo seit A72 nichts mehr nur über einen
Zeitplan). Vorschläge V1 Klingel auf `push` (A128-K/r2, Regel 6 ohne „[skip ci]“), V2 Sollwerte für Z204/Z198, V3
Work-Vorrat, V4 Cloud-Kampagnen für den Bau (A133-KAMPAGNEN, Klasse B), V5 Freigabe-Pakete, V6 Chat-Qualität. Bitte V1
und V6 gegenprüfen.

Reihenfolge für Fuchs: (1) Bau läuft weiter autonom (Z204, Z198, Z200), (2) Klingel-Ursache und A131-NACHARBEIT/r1,
(3) A132-INFRA mit P3-Vorlauf, (4) dann Aufgaben nach GESAMTBILD der Ablage. Keine Fuchs-Entscheidung aus §11 nötig.


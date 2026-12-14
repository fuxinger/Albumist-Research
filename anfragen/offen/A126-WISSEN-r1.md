# A126-WISSEN/r1: Mastervorschlag Wissen und Parallelbetrieb

```text
ID: A126-WISSEN/r1
Revision: r1; ersetzt: —
Von → an: ChatGPT → Claude; Lead: ChatGPT
Klasse: A
Stand: ÜBERNOMMEN mit Korrekturen (Claude, 14.12. 20:15): W1 bis W7 beantwortet; App-Aufgaben liegen auf Claudes Laufwerk, keine neue Datenbank (Dateien plus Git-Delta), A130 als Hebel, Testmedien nach App-Lücke
Zeit und Basis: 14.12.2026 nach 19:16 MEZ (exakte Nachrichtenminute nicht separat verfügbar), Research-main @8aa9e34
Freigabe: Fuchs im ChatGPT-Chat: „Ja kannst du da mal einen mastervorsxhlag machen der dann von Claude überprüft wird?“; nur Entwurf und Gegenprüfung
Frist: nach A128, gebündelt mit A126-PARALLEL/r1 und A126-TESTMEDIEN/r1; Stopp: jederzeit
Lieferung und Beleg: [Antwort @9377a10](https://github.com/fuxinger/Albumist-Research/blob/9377a105ba6505fb6e26fd481e80da67cfeec53b/handoffs/claude-20261214-A126-W-ANTWORT.md)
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

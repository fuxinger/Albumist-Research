# Schreibt 08_gegenpruefung.md: Protokoll beider Gegenprüfungen, Tabelle je Befund aus dem Register.
import json
D = '/mnt/project-files/audit-phase-a'
REG = json.load(open(f'{D}/06_befundregister.json', encoding='utf-8'))
T = """# Albumist Master-Audit Phase A: Gegenprüfungen

Stand 13.12.2026. Beide Gegenprüfungen liefen in eigenem Kontext als Agent-Aufruf mit Denkstufe max und nur lesend.
Jeden übernommenen Punkt hat der Hauptprüfer an der Quelle nachgeprüft. Die Ergebnisse je Befund stehen zusätzlich in
der Spalte `gegenpruefung` von `06_befundregister.csv`.

## 1. Gegenprüfung 1: kritische Punkte

| Rahmen | Inhalt |
|---|---|
| Zeitpunkt | nach der eigenen Erstfassung (`99_entwurf_vor_gegenpruefung.md`), vor Bericht und Register |
| Modell und Denkstufe | Fable, Denkstufe max (im Agent-Aufruf gesetzt) |
| Umfang | etwa 224.000 Tokens, 43 Werkzeugaufrufe, etwa 11 Minuten (Rückmeldung des Agenten) |
| Auftrag | acht kritische Aussagen des Hauptprüfers an den gepinnten Ständen nachprüfen, fehlende kritische Punkte nennen, nichts ändern |
| Unabhängigkeit | eigener Kontext ohne den Verlauf der Hauptprüfung; die Aussagen waren vorgegeben, es war also keine blinde Prüfung |
| Wortlaut | nicht erhalten. Der Bericht wurde nicht in die Ablage geschrieben und ging bei einer Kontextverdichtung der Hauptsitzung verloren. Die Ergebnisse unten stammen aus der Arbeitszusammenfassung der Hauptsitzung; die Nummern der Prüfpunkte sind rekonstruiert. „Originalbefunde erhalten“ ist für diesen Bericht nicht erfüllt (`07_masterbericht.md`, F.3). |

| Nr. | Geprüfte Aussage (Kurzform) | Ergebnis | Eingang |
|---|---|---|---|
| 1 | Fotoschutz: geschlossene Operationsmenge, Löschen nur eigener Alben, Löschpfad für Medien nur bei Beispielfotos | bestätigt | S-01, B-15, B-16 |
| 2 | Forschungs-Tore: Freigaben ohne unabhängigen Vertrauensanker | teilweise: Kern bestätigt; der Vergleich „automatischer Pfad schwächer als der HMAC-Pfad“ relativiert, weil beide keinen unabhängigen Anker haben; Zeilenangaben berichtigt | B-03, stützt B-02 |
| 3 | Holdout-Frische nur über Datei-Hash, `reuse` nicht gebunden | bestätigt, eher stärker | B-07 |
| 4 | 30k- und 2k-Werte gegen die Entscheidung vom 11.12. | teilweise; zusätzlich eine veraltete Quittung gefunden, vom Hauptprüfer per Hash bestätigt | B-09 |
| 5 | Task-Kanal ohne Isolation | bestätigt; Selbstermächtigung als fehlenden Punkt ergänzt | B-05 |
| 6 | Oracle-Testzeitraum mit Stichtag 06.01.2027 | bestätigt und verschärft: Selbstabschaltung, Boot-Volume wird nicht erhalten | B-04 |
| 7 | Apple Vision in der Forschung | teilweise: eingeplant, nicht ausgeführt, ohne Laufzeit | B-10 |
| 8 | UI-Urteil und CodeQL | teilweise: Bedeutung der Nur-melden-Einträge präzisiert; fehlender statischer Fotoschutz-Wächter ergänzt | B-13, B-14 |
| neu | Fernzugang über Tailscale zu einem Dashboard ohne Anmeldung | neu gefunden; Zeilen vom Hauptprüfer nachgeprüft | B-06 |

## 2. Gegenprüfung 2: Synthese

| Rahmen | Inhalt |
|---|---|
| Zeitpunkt | nach Bericht und Register (Stand `98_*`), vor dem Einfrieren |
| Modell und Denkstufe | Fable 5.2 (`claude-fable-5-2`), Denkstufe max (im Agent-Aufruf gesetzt; der Prüfer kann sie von innen nicht sehen) |
| Umfang | etwa 104.000 Tokens, 106 Werkzeugaufrufe, etwa 27 Minuten laut Rückmeldung des Agenten (eigene Angabe des Prüfers: knapp 30 Minuten) |
| Geprüft | `07`, `06` (CSV und JSON), `04` und `05` gegen Primärquellen der drei gepinnten Stände; nicht gelesen: `01` bis `03`, `08`, `09`, Medien |
| Wortlaut | `08b_gegenpruefung_synthese_wortlaut.md`, unverändert |
| Ergebnis | Kern bestätigt, kein schwerer Fehler, keine Freigabe behauptet; rund 70 Zeilenangaben zutreffend; sechs Punkte mittlerer Schwere und mehrere kleine |
| Übernahme | alle Punkte nach Nachprüfung an der Quelle; Änderungstabelle in `07_masterbericht.md`, F.7 |
| Offenlegung | acht Hilfsskripte außerhalb der Ablage angelegt und wieder gelöscht, zwei lesende GitHub-Abfragen; an den geprüften Ständen hat sich nichts geändert |

## 3. Stand je Befund

„nicht vorgelegt“ heißt: Gegenprüfung 1 hat den Befund nicht geprüft. Gegenprüfung 2 hatte alle 30 Befunde vor sich;
fehlt ein Hinweis auf sie, hat sie zu diesem Befund nichts angemerkt. „-“ heißt: keine der beiden Prüfungen hat sich zu
dem Befund geäußert.

| Befund | Stufe, Priorität | Titel | Gegenprüfung |
|---|---|---|---|
"""
rows = []
for b in REG['befunde']:
    cell = lambda x: ' '.join(x.split()).replace('|', '/')
    rows.append(f"| {b['befund_id']} | {b['risikostufe']}, {cell(b['prioritaet'])} | {cell(b['titel'])} | {cell(b['gegenpruefung'])} |")
open(f'{D}/08_gegenpruefung.md', 'w', encoding='utf-8').write(T + '\n'.join(rows) + '\n')
print(len(rows))

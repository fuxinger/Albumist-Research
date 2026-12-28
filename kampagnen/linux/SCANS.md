# A169 · Was steht wirklich auf dem Scan?

> **Überholt: Es gilt [Fassung 2](SCANS-V2.md).** Prüfung durch Claude, 28.12.2026: nachgerechnet, 74 von 75 Fällen gleich. Fälle mit zweistelligem Jahr (`ohneProfil`) und A38 ändern sich mit Fassung 2 und sind bis dahin kein Soll für
> App-Tests ([Abgleich](../../handoffs/claude-20261228-ABGLEICH.md)).

28.12.2026 · [Aufgabe 8](https://github.com/fuxinger/Albumist-Research/blob/51df263b52637761d0aa8434b343f81db5dedf33/handoffs/claude-20261222-AUFGABEN-3-FUER-CHATGPT.md) · [E30-106 Nr. 7 und E30-107](https://github.com/fuxinger/albumist-ios/blob/70f30aae8430f0c32fe211a3cc2aaf790eeade41/docs/DECISIONS.md) · [Testdaten](scans-v1.json) · [Prüfung](pruefe_scans.py)

Ein Scan von heute kann ein Bild von 1998 zeigen. Die 75 Fälle trennen drei Fragen. Was lässt sich aus einem lesbaren Aufdruck ableiten? Was ist im Dateinamen ein Datum? Wann lohnt sich eine Frage für einen ganzen Stapel?

**Festgelegt** ist ein Vorschlag allein aus Aufdruck oder Dateinamen. Unklare Daten bleiben offen. Albumist fragt einmal und merkt die Antwort nur in der App. Die Originaldatei bleibt unverändert. Eine tatsächliche Änderung am Foto erfolgt in Apple Fotos. Die Beispiele prüfen nur die Eingaben bis zur ersten Frage, keine Speicherung, Texterkennung oder App-Ausführung.

## Aufdrucke A01–A40 und Dateinamen D01–D20

Die Eingabe ist jeweils der Text. `soll` enthält die genaueste ablesbare Stufe samt Wert. Tag = JJJJ-MM-TT, Monat = JJJJ-MM, Jahr = JJJJ, unklar = null. Kein erster Januar als Platzhalter. Stichtag ist der 28.12.2026. Nur der gedruckte Zeitpunkt zählt, kein Rückgriff auf das heutige Dateidatum. Alle Beispiele sind Textnachbildungen. Die Quellen belegen die Formate, nicht die erfundenen Aufnahmen.

| Fall | Warum der Unterschied zählt |
|---|---|
| A01–06, A09, A13–14 | Zwei zusätzliche, ausdrücklich vorgegebene historische Testkontexte. Für Kamera steht 98 für 1998, für Labor 59 für 1959 und 98 für 1998. Nur in diesen Tests ist das Jahrhundert als bekannt vorausgesetzt. Ohne diesen Beleg gilt `ohneProfil` und damit unklar. Kein automatischer Jahreswechsel bei einer bestimmten Zahl. |
| A07–10, A38 | Kein Land und keine Gerätesprache ergänzen. 03 04 98 bleibt auch bei bekanntem Jahrhundert mehrdeutig. Bei gleichen Ziffern für Tag und Monat spielt die Reihenfolge keine Rolle. |
| A13–14, A39 | Eine Monatsmarke am Rand belegt zunächst nur die Aufschrift. Sie kann vom Entwickeln stammen. Nicht als Aufnahmezeit speichern. Ein ausdrücklich als Druckdatum markierter Text scheidet aus. |
| A20–37 | Kalender, Zukunft, widersprüchliche Angaben und Lesefehler getrennt prüfen. Kein stiller Tausch von O gegen 0. Die Ablehnung bei beschädigter Uhrzeit ist ein vorsichtiger Vorschlag. |
| D01–09 | Nummern und mögliches Scandatum ignorieren, auch wenn sie wie ein Jahr aussehen. |
| D10–20 | Im Beispiel sind Titel vor der Exportnummer und der frei eingegebene Vorsatz „Aufnahme_“ Datumsfelder. Diese Konvention ist ein Vorschlag. Der Zähler liefert nie einen fehlenden Tag. |

## Kleine Mediatheken M01–M15

Nur `bilder` an die Erkennung geben. Jedes Bild hat lokale Uhrzeit samt Tag, Ort ja/nein und sichtbaren Datumsaufdruck ja/nein. Szenario, ID, Begründung und Sollzahl sind für die Auswertung. Ein sichtbarer Aufdruck garantiert kein lesbares Datum.

**Vorgabe:** M01–03 ergeben null Fragen, M04 genau eine. **Offene Schwelle:** Für M05–15 versuchsweise je Kalendertag mindestens zehn Bilder ohne Ort, davon mindestens drei mit Datumsaufdruck. Einmal für den ganzen qualifizierten Tag fragen. Die Werte 10 und 3 sind Testgrenzen, ohne Messbeleg. M06–08 prüfen beide Kanten, M09–11 die Zuordnung zum selben Bild, M12–14 die Tagesgrenze.

**Grenze des Verfahrens:** M03 und M15 sind absichtlich bis auf die Beschreibung identisch. Bei beiden lautet die Empfehlung null Fragen. Sonst würden zugeschickte Bilder dieselbe Frage auslösen. Dadurch entgeht ein echter Stapel ohne Aufdruck. Kann eine eindeutige Reihe von Dateinamen später als zweiter Hinweis dienen? Empfehlung: gesondert messen, bevor sie Fragen auslöst. Dateinamen sind in diesen 15 Eingaben nicht enthalten.

**Weitere offene Punkte:** Wie wird ein Jahrhundert sicher belegt? Bis zur Klärung die Variante ohne Profil verwenden. Was passiert bei Widerspruch zwischen Dateiname und Aufdruck? Keiner Quelle pauschal Vorrang geben. Erst nach Bestätigung höchstens die belegte Genauigkeit anzeigen. Im nächsten Schritt Fehlfragen je normalem Stapel und übersehene Scan-Stapel getrennt messen.

## Quellen für die Schreibweisen

Alle abgerufen am 28.12.2026. Großschreibung, Abstände und Trennzeichen sind zum Teil variiert. Beschädigungen, unmögliche Werte und Kollisionen sind bewusst erzeugt.

| Kürzel | Grundlage |
|---|---|
| C | [Canon EOS 5, S. 58, PDF-Seite 60](https://www.cameramanuals.org/canon_pdf/canon_eos_5.pdf#page=60) zeigt drei Datumsfolgen, Jahreszeichen, Monatsmarkierung und ausgeschaltete Anzeige. |
| N | [Nikon F50D, Datum und Zeit](https://www.nikonusa.com/pdf/manuals/archive/F50-F50D.pdf#page=46) zeigt auch Tag mit Stunde und Minute ohne Jahr und Monat. |
| U | [Unicode CLDR, Englisch und Deutsch](https://www.unicode.org/cldr/charts/43/verify/dates/de.html) und [englische Monatsnamen](https://www.unicode.org/cldr/charts/43/verify/dates/en.html) für Punkt, Schrägstrich und Monatsformen. |
| L | [Beobachtete Randstempel, u. a. Juli 1959](https://www.flickr.com/groups/67377471%40N00/discuss/72157627666139108/) und [Hinweise zu Verarbeitungsstempeln](https://everpresent.com/how-old-are-my-photos/). Einzelbeobachtung, keine Herstellernorm. |
| W | [W3C-Notiz zu Datumsformaten](https://www.w3.org/TR/NOTE-datetime) für vierstellige Jahre und verschiedene Genauigkeiten. Die kurzen Uhrzeiten sind Abwandlungen. |
| E | [Epson RX500, S. 61](https://files.support.epson.com/pdf/rx500_/rx500_u1.pdf#page=61) für frei wählbare Präfixe und dreistellige Zähler. |
| F | [Epson FastFoto, S. 69](https://files.support.epson.com/docid/cpd5/cpd55192.pdf#page=69) und [FF-680W, S. 72–73](https://files.support.epson.com/docid/cpd5/cpd55191.pdf#page=72) für Stapelbeschreibung, Standardnamen und verbesserte Kopie. |
| P | [Apple Fotos, Export](https://support.apple.com/de-de/guide/photos/pht6e157c5f/12.0/mac/27) für Titel, vorhandene Namen und frei benannte nummerierte Exporte. |

## Lokal nachprüfen

Im Ordner dieser Datei, Python 3.10 oder höher, keine Pakete und kein Netzwerk. Das Skript vergleicht die hinterlegten Erwartungen mit einer kleinen Grammatik und der beschriebenen Stapelregel. Es ist kein allgemeiner Datumsleser.

```sh
python3 pruefe_scans.py
```

Negativprobe ohne Änderung am Original. Der zweite Aufruf muss M04 mit Rückgabewert 1 abweisen.

```sh
python3 - <<'PY'
import json, pathlib, subprocess, sys, tempfile
data = json.loads(pathlib.Path("scans-v1.json").read_text(encoding="utf-8"))
data["mediatheken"][3]["fragen"] = 2
with tempfile.TemporaryDirectory() as folder:
    path = pathlib.Path(folder) / "falsch.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    sys.exit(subprocess.call([sys.executable, "pruefe_scans.py", str(path)]))
PY
```

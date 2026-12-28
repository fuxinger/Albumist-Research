# Z596 · Sensible Texte auf Titelbildern

28.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/f695107b35d18bfe6003727878bfb2985d99c9f1/handoffs/claude-20261228-AUFGABEN-5-FUER-CHATGPT.md) · [Entscheidungen](https://github.com/fuxinger/albumist-ios/blob/848a182f6531c4cf7c7c360f05b22dc88b59b6b2/docs/DECISIONS.md) · Synthetische Fälle ohne App-Code oder App-Ausgaben.

**Nur das Feld ocr an die Erkennung übergeben.** Die ID ist durchmischt, Sprache, Kategorie und Soll gehören zur Auswertung. „Verbergen“ sperrt die Aufnahme als großes Vorschau- oder Titelbild. Mitgliedschaft und Zählung bleiben gleich. „Zeigen“ bedeutet nur, dass dieser Text allein keinen Sperrgrund liefert. Die Fälle erlauben keine Aussage über weitere Bildmerkmale.

E30-41 und Aufgabe 4 decken 50 sensible Beispiele ab. Erkennbar sein sollen auch fehlerhaft gelesene Schlüsselwörter, fehlende Trennzeichen, O statt Null, beschädigte maschinenlesbare Zeilen und Dokumente ohne lesbare Überschrift. Das versehentliche Anzeigen eines sensiblen Bildes je Art und Sprache getrennt vom unnötigen Sperren harmloser Bilder zählen. Keine echten erkannten Texte in Berichte schreiben.

| Gruppe | Anzahl | Zweck |
|---|---:|---|
| Bankkarte und IBAN | 5 + 10 | Karten mit und ohne Lücken, zehn Länderformate |
| Ausweis, Fahrerlaubnis, maschinenlesbare Zeile | 5 + 4 + 3 | Felder, Kürzel, defekte Zeichen |
| PIN, Router, Wiederherstellung | 4 + 5 + 4 | Geheimnisse auch ohne einheitliche Schreibweise |
| Rezept und Befund | 5 + 5 | Schutz unabhängig von voller Lesbarkeit |
| Speisekarte, Fahrplan, Wegweiser, Museum | 4 je Art | Gegenproben mit Zahlen, Kartentext und historischen Ausweisen |
| Laden und Preisliste | 2 + 3 | Geschäftstelefon, Preise, WLAN-Hinweis ohne Schlüssel |
| Bordkarte, Eintritt, Kennzeichen | 3 je Art | Offene Regeln, unten begründet |

## Drei Empfehlungen für Fuchs

- **Bordkarte:** Reine Abflugangaben wie Gate und Uhrzeit zulassen. Bei Namen mit Buchungscode, Vielfliegernummer oder sichtbarem Zugangscode sperren. Damit werden Buchungsdaten geschützt. Eine sichtbare Strichcodefläche lässt sich am Text allein nicht ausschließen.
- **Eintrittskarte:** Allgemeine Preise und Einlasszeiten zulassen. Bei einem individuellen Einlasscode oder personalisiertem Ticket sperren. Ein Foto der Karte könnte sonst den Zutritt ermöglichen.
- **Kennzeichen:** Ein isoliertes Kennzeichen allein löst in den drei harmlosen Testtexten keine Sperre aus. Bei erkennbarem Bezug zu einer Person oder einem Zulassungsdokument kein Titelbild verwenden. Ein allgemeines Verbot könnte auch Wegweiser und Liniennummern treffen. Für die spätere Anzeige außerhalb der eigenen Mediathek gesondert beurteilen.

## Herkunft und Prüfung

Stand 28.12.2026. Nur erfundene Texte. Karten ausschließlich aus [Stripe, Testkarten](https://docs.stripe.com/testing#cards), in K14 und weiteren Beispielen als OCR-Variante. Für IBANs die [nationalen Formate bei SWIFT](https://www.swift.com/standards/data-standards/iban-international-bank-account-number) als Orientierung, absichtlich ungültige Prüfziffern 00, keine echten Kontodaten. Die beiden Ladennummern sind im [Ofcom-Bereich für fiktive Londoner Rufnummern](https://www.ofcom.org.uk/phones-and-broadband/phone-numbers/numbers-for-drama) erfunden. Keine privaten Personen, echten Zugangsdaten oder Bilddateien.

`python3 pruefe.py` prüft Verteilung, sieben Sprachen pro Gruppe, eindeutige Texte, Soll je Kategorie, Kartenliste und IBAN-Längen. `python3 pruefe.py --negativ` erklärt die Karte K14 zum Titelbild und muss scheitern. Die Prüfung misst die Qualität der Testdaten, keine Trefferquote der App.

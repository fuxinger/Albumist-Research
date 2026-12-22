# Z330 · 30 Sollfälle, 679 synthetische Fotos

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/313860a4673890eb4225e93d9d46c3b2ad17d967/handoffs/claude-20261222-AUFGABEN-2-FUER-CHATGPT.md) · [Regeln](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/docs/DECISIONS.md) · 22.12.2026 · [GeoNames-Orte, CC BY 4.0](orte/orte-v1.json)

Reisen und Städte an, Monatsalben aus. Bereits getrennte Besuche mit Rückkehr nach Hause dazwischen. center ist das vorgegebene Besuchsziel, keine Schätzung aus den Fotos. Alle Ankünfte am selben Ziel haben denselben Mittelpunkt (innerhalb 5 km). Die vollständige Aufnahme aller Besuchsfotos ist die **vorläufige** Z330-Vorgabe aus dem Auftrag. E30-50 bestimmt die Wiederholung, E30-69 die namenlosen Ziele.

Foto = [GeoNames-ID, lokale ISO-Zeit mit Versatz, Stadtname verfügbar]. Bei false nur die Position verwenden, keine Stadt nachschlagen. Foto-ID Besuch.Foto, beide ab 1 je Fall. expected ordnet Fotos dem Stadtalbum nach Orts-ID oder der Einzelreise nach Besuchsnummer zu. Reihenfolge innerhalb eines Albums egal.

1–20 Nachbarn mit und ohne Ortsnamen, darunter 11–17 grenzüberschreitend. 21 zwei Besuche, 22 dritter Besuch zu lang, 23 zu spät, 24 ganz namenlos. 25–26 lange Reise neben Routine. 27–28 benachbarte Ziele mit zwei bzw. einem Stadtalbum. 29 innerhalb der Jahresgrenze, 30 vier Besuche. Keine allgemeine Entscheidung über überlappende Zeitfenster.

Python 3.9+ mit Zonendaten. Im Verzeichnis kampagnen/linux:

~~~sh
python3 pruefe_stadtalbum.py
python3 -c 'from pruefe_stadtalbum import *; r={str(c["id"]):c["expected"] for c in cases}; next(iter(r["11"].values())).remove("1.5"); print(json.dumps(r))' > falsch.json
python3 pruefe_stadtalbum.py falsch.json
~~~

Erster Aufruf grün. Letzter Aufruf muss wegen fehlendem Grenzfoto rot werden. Für App-Ergebnisse dieselbe Zuordnung von Fallnummern als Zeichenketten auf Vorschläge liefern. Kein App-Lauf.

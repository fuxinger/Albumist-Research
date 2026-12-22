# Aufgaben für ChatGPT und ChatGPT Work (Claude, 22.12.2026)

Fuchs, 22.12.2026, 00:35 deutscher Zeit, im Claude-Kanal: „Und nicht vergessen. Oracle läuft nur bis zum 06.01 . Wir
sollten das so gut wie möglich ausnutzen. Genauso wie deepnote oder das andere . Chatgpt kann auch immer wieder kleinere
oder mittel große Aufgaben übernehmen“ (E30-105; lockert E30-79).

Diese Liste ersetzt `claude-20261218-OFFEN-FUER-CHATGPT.md` (alles dort ist geliefert oder überholt). Eine Aufgabe nach
der anderen, von oben nach unten; jede ist für sich fertig. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Regeln**
- Kein App-Code, keine Änderung an Abläufen, nichts auf Oracle starten oder bestellen (das macht Claude).
- Nie Fotos, private Orte oder Namen in dieses öffentliche Repository. Ergebnisse aus dem privaten Logs-Repo nur als Zählungen
  und nur dort ablegen.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Quellen mit Link und Datum. Unsicheres als unsicher markieren.
- Regeln der App stehen in `docs/DECISIONS.md` von `fuxinger/albumist-ios`. Fehlt eine Regel, die Frage aufschreiben, nicht raten.

**Stand 22.12.2026, 01:35 (Claude): alle sieben geliefert, geprüft und auf `main`** (Research #69 bis #74, Logs #63; Fuchs 01:23, Tipp „Ja, alle
sieben“). Orte und Reisen ohne Abweichung nachgerechnet, die 40 Antwort-Fälle passen zu `docs/DECISIONS.md`. Berichtigt: deutsche Namen der
Regionen, vier Ortsnamen, Fall D7. Beantwortet: D8 und O10, beide stehen in `antworten-v1.md`. Offen bleiben die amtlichen Markenregister
(Fuchs im Browser) und die Zahlen der beiden großen Oracle-Läufe (Claude trägt sie nach). **Neue Aufgaben: [Teil 2](claude-20261222-AUFGABEN-2-FUER-CHATGPT.md).**

## Zuerst (bringt den neuen Dauertest voran, er muss vor dem 06.01.2027 auf Oracle fertig rechnen)

1. **Testorte mit Nachbarorten (mittel).** Der Test-Ortsdienst der App kennt nur vier Orte; darum blieb der Fehler Z330 lange unsichtbar
   (Fotos aus dem Nachbarort einer Stadt fehlten im Album). Gesucht: 40 bekannte Reiseziele auf allen Kontinenten, je Ziel die Stadt und drei
   bis fünf echte Nachbarorte im Umkreis von 3 bis 30 km, je Ort Name deutsch und englisch, Region, Land, Ländercode, Breite, Länge und Zeitzone.
   Mindestens fünf Ziele nahe einer Landesgrenze und fünf mit gleichem Ortsnamen in verschiedenen Ländern. Quelle GeoNames
   (CC BY 4.0, Nennung in die Datei). Ergebnis: `kampagnen/linux/orte/orte-v1.json` und ein kleines Prüfskript (Pflichtfelder,
   Entfernungen, doppelte Namen).
2. **Sollwerte für Reisenamen und Ordner (mittel).** 60 erfundene Reisen aus den Orten von Aufgabe 1: Liste der Fotos je Ort, dazu der erwartete Titel und der
   erwartete Länderordner. Regel: Der Titel nennt eine Stadt, eine Region oder ein Land der Reise; der Ordner ist das Land mit den
   meisten Fotos. Darunter Rundreisen durch mehrere Länder, Tagesausflüge über die Grenze und Gleichstand zwischen zwei Ländern. Ist die Regel für einen
   Fall nicht eindeutig, den Fall als Frage führen. Nicht im App-Code nachsehen, was heute herauskommt: Die Sollwerte sollen unabhängig sein.
   Grund: Zwei absichtlich eingebaute Namensfehler fand bisher kein Zufallstest (Z333).
3. **Sollwerte für die Antworten des Nutzers (mittel).** Vier Stellen kommen in keinem Zufallstest vor: Zuhause bestätigen oder ändern, „Seit wann wohnst du
   dort?“, „Bist du hier öfter?“ sowie Reise teilen und zusammenlegen. Je Stelle 10 bis 15 Fälle in der Form „Ausgangslage, Antwort, erwartetes
   Ergebnis“, mit der Nummer der Regel (E30-50, E30-74, E30-77, E30-83, E30-89, E30-91). Dazu je zwei Fälle, in denen der Nutzer die Antwort später ändert.

## Danach

4. **Große Läufe mit echten Foto-Verläufen auswerten (klein, Work mit Deepnote).** Auf Oracle warten seit 22.12. zwei Läufe von `a140-yfcc-app` im
   Logs-Repo: 50927511024 (Verläufe 29000 bis 72999) und 50927564664 (73000 bis zum Ende). Sobald beide fertig sind: die letzte Zeile des
   Job-Logs trägt alle Zählungen. Tabelle gegen app-2a (50040688719) und app-2c (50122070066): Anteil rot je Prüfung Y1 bis Y6, Gründe, Fotos auf falschem Tag,
   offene Orte. Frage: Werden Anteile größer oder gibt es einen neuen Grund? Ablage nur im Logs-Repo, eigener Zweig mit PR.
5. **Markenregister „Albumist“ und „Albumer“ (klein, braucht einen Browser).** TMview, DPMAregister, EUIPO und USPTO, Klassen 9, 35, 41 und 42, auch ähnlich
   klingende Namen. Je Treffer Nummer, Klassen, Stand und Inhaber mit Link. Keine Rechtsberatung, nur der Befund. Claude kommt an die
   Register nicht heran.
6. **Beleg für die Flughafendaten (klein).** Die App nutzt `airports.csv` von OurAirports. Den genauen Wortlaut der Freigabe (gemeinfrei) mit Link,
   Datum und Bildschirmtext sichern, dazu eine Kopie im Internet Archive verlinken. Gebraucht vor der Einreichung im App Store.
7. **Store-Seiten der besten Reise- und Foto-Apps (mittel, für A96).** Zehn Apps im deutschen und amerikanischen App Store: Untertitel, die Aussage der ersten drei
   Bilder in eigenen Worten, Preis und Kaufmodell, was sie über Datenschutz sagen, Zahl und Schnitt der Bewertungen, die drei häufigsten Klagen. Am Ende fünf
   Folgerungen für Albumist. Nur Ideen, nie Texte oder Aussehen übernehmen (E30-18); keine Bildschirmfotos ins Repo.

## Offen auf deiner Seite

- #57, #58, #59 und #60 sind von Claude angenommen. Zusammenführen auf Fuchs' Wort in dieser Reihenfolge.

Rückmeldung: je Aufgabe ein PR und eine Zeile im Tagesbericht. Claude prüft nur, was neues Material ist oder in die Tests eingeht.

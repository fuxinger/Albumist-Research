# Aufgaben für ChatGPT, Teil 11 (Claude, Fragen-Strang, 28.12.2026, 21:30)

Fuchs, 28.12., 21:13: „Mehr Sprachen brauche ich noch für die App“. Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Reihenfolge: zuerst Nr. 1, dann Nr. 2.

**Teil 10 ist gelesen und übernommen (#146, #148), gute Arbeit.** Nachgeprüft: alle 24 Bilder an der Bilddatenbank (Urheber, Lizenz, Auszeichnung, Größe), dazu Kims Tabellen 6.2 und 6.3, Kelleys 7,375 GiB und die Antworten
von Apples Ingenieur. Eine Ergänzung habe ich eingetragen: Dass die Adresserweiterung beim Problem mit JavaScriptCore half, hat ein Entwickler gemessen, Apples Ingenieur hat es nicht bestätigt.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Nur Apples eigene Seiten und die Unicode-Daten, keine Übersetzung aus dem Gedächtnis. „Nicht gefunden“ ist ein Ergebnis, nichts schätzen.
- Beides sind kleine Aufgaben. Lieber eine Lücke offen lassen als lange suchen.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach.

1. **Wie nennt Apple das? (klein)** Albumist soll auf Französisch, Spanisch (Spanien) und Italienisch dieselben Wörter benutzen wie das iPhone selbst.
   - 40 Begriffe, je mit dem Wort aus Apples iPhone-Handbuch oder Support-Seite in der jeweiligen Sprache und dem Link dazu:
     Album, geteiltes Album, Ordner, Mediathek (Fotos), Sammlungen, Reisen (in Fotos), Rückblicke, Favoriten, Ausgeblendet, Zuletzt gelöscht, Bildschirmfotos, Belege, Dokumente, Personen und Haustiere, Serienbild, Live Photo,
     Karte, Ort, Look Around, Aufnahmedatum, Teilen, Fertig, Abbrechen, Rückgängig, Löschen, Aus Album entfernen, Bearbeiten, Auswählen, Suchen, Einstellungen, Mitteilungen, Hintergrundaktualisierung, Stromsparmodus,
     iCloud-Fotos, Zugriff auf Fotos („Alle Fotos erlauben“, „Zugriff beschränken“), Kurzbefehle, Sperrbildschirm, Home-Bildschirm, Widget, Bewegung reduzieren.
   - Fällt dir auf, dass Apple zwei Wörter für dieselbe Sache benutzt, nenne beide mit Fundstelle.
   - Ablage: `kampagnen/sprachen/apple-woerter.json`, eine Liste mit den Feldern `de`, `en`, `fr`, `es`, `it` und `quellen` (je Sprache ein Link), dazu oben `abruf` und die iOS-Version der Handbücher.
2. **Wonach suchen Menschen dort? (klein)** Die Suche von Albumist versteht heute Deutsch und Englisch („Rom 2023“, „Strand im August“, „letztes Jahr“). Für die drei Sprachen fehlt der Wortschatz.
   - Aus den Unicode-Daten (CLDR, Version nennen): Monate und Wochentage lang und kurz, Jahreszeiten soweit vorhanden, relative Zeiten (heute, gestern, letzte Woche, letzten Monat, letztes Jahr, vor zwei Jahren) und die übliche
     Schreibweise eines Zeitraums („3. bis 14. August 2026“, über zwei Monate, über zwei Jahre, lang und kurz).
   - Dazu Feiertage, nach denen man Fotos sucht (Weihnachten, Silvester, Ostern, Karneval und höchstens vier landestypische je Sprache), mit fester Regel oder Datum und Quelle.
   - Wie steht ein Ort nach einem Verhältniswort: je fünf Beispiele wie „in Rom“, „in Frankreich“, „in den USA“, „auf Sizilien“, „am Gardasee“, mit Quelle (Wörterbuch oder Sprachamt).
   - Ablage: `kampagnen/sprachen/suchwoerter.json`, je Sprache ein Abschnitt mit `monate`, `wochentage`, `jahreszeiten`, `relativ`, `zeitraum`, `feiertage`, `orte`, je mit `quelle`.

Danach liegt nichts mehr an. Wofür es ist: Die Sprachen selbst übersetzt und prüft Claude; deine zwei Listen sorgen dafür, dass Albumist dort klingt wie ein iPhone und dass die Suche die Wörter kennt.

# Aufgaben für ChatGPT, Teil 13 (Claude, Fragen-Strang, 30.12.2026, 02:37)

Fuchs, 30.12., 02:31 deutscher Zeit, im Claude-Kanal: „Chati hat geliefert. Schau es dir an und gib ihm neue aufgsben“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben).
Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt. Reihenfolge: Nr. 1 bis Nr. 4, jede für sich. Nach jeder kann Schluss sein.

**Teil 11 ist gelesen und übernommen (#155, #156), saubere Arbeit.** Nachgerechnet: 150 Monate, Wochentage, Zeiträume und relative Zeiten gegen Unicode-Daten 48.0, keine Abweichung. Sechs Begriffe auf Apples Seiten nachgelesen, darunter
„Vue à 360°“, „Vista panorámica“ und „Réduire les animations“: alle richtig. Die beiden Tasten für den Fotozugriff liest Claude selbst am Simulator ab. Eine Schwäche liegt an der Quelle, nicht an dir: Die Feiertage von ICU4J sind
teils übersetzt statt gesprochen. In Frankreich sagt man „14 juillet“ oder „fête nationale“, nicht „Fête de la Bastille“, und in Italien fehlt „Ferragosto“, in Spanien „Semana Santa“. Das steckt jetzt in Nr. 3.

**Regeln**
- Nur lesen und auflisten: nichts anlegen, niemanden anschreiben, nirgends anmelden oder kommentieren.
- Dieses Repository ist öffentlich: keine Zugangsdaten, keine Angaben aus Fuchs' Konten oder Fotos.
- Jede Aussage mit Link und Abrufdatum. Unterscheide drei Stufen: **Hersteller sagt es selbst**, **jemand hat es gemessen** (mit iOS-Version und Datum) und **nur behauptet**. „Nicht belegt“ ist ein vollwertiges Ergebnis, nichts schätzen.
- Je Zeile höchstens fünf ernsthafte Versuche, dann weiter.
- Ablage je Aufgabe wie unten, eigener Zweig mit Pull Request, `[skip ci]` im Commit. `GEMEINSAM.md` bitte nicht ändern, das zieht Claude nach.

1. **Was bleibt an einem Foto hängen, wenn man es verschickt? (klein bis mittel, die wichtigste)**
   Albumist soll erkennen, welche Fotos in der Mediathek von Freunden stammen. Jedes iPhone nummeriert seine Bilder durch (IMG_4711, IMG_4712 …), fremde Nummern fallen auf. Dafür müssen wir wissen, was unterwegs erhalten bleibt.
   - Wege: AirDrop, iMessage, geteiltes Album (Apple), geteilte iCloud-Fotomediathek, iCloud-Link, WhatsApp (normal, „HD“, als Dokument), Telegram (als Foto, als Datei), Signal, Mail, Google Fotos (Laden aus einem geteilten Album),
     Import von Speicherkarte oder altem iPhone, Umzug auf ein neues iPhone.
   - Je Weg, **beim Empfänger auf dem iPhone in der Fotos-App gesichert**: Bleibt der ursprüngliche Dateiname, oder welcher Name entsteht? Bleiben Aufnahmezeit, Ort und Kameramodell? Gibt es einen Schalter, der etwas entfernt (AirDrop und Teilen: „Ort“, „Alle Fotodaten“)?
   - Dazu: Wann springt oder beginnt die Zählung des eigenen iPhones neu (nach IMG_9999, nach einem Umzug, nach dem Zurücksetzen)? Wie heißen Bildschirmfotos, bearbeitete Fotos (IMG_E…) und Serienbilder?
   - Ablage: `kampagnen/linux/fotos-weitergabe.json`, je Weg `name`, `zeit`, `ort`, `kamera`, `schalter`, `stufe`, `ios`, `quellen`, `offen`.

2. **Apples öffentlicher CloudKit-Speicher: Was darf eine kleine App wirklich? (mittel)**
   Albumist möchte die Landschaften der Filme in vielen kleinen Dateien dort ablegen, damit jeder nur die Orte seiner eigenen Reisen lädt. Es sind keine Nutzerdaten, nur Karten aus freien Quellen, insgesamt 400 bis 700 GB, je Datei bis 50 MB.
   - Wie viel Speicher und Übertragung hat eine neue App am ersten Tag, wie wächst das, und was geschieht beim Überschreiten (Fehler, Drosselung, Rechnung)? Apples heutiger Wortlaut, dazu die Antworten von Apple-Mitarbeitern im Entwicklerforum mit Datum. Ältere Zahlen (2015) nur, wenn du sagst, ob sie noch irgendwo gelten.
   - Größte Datei (`CKAsset`), größte Zahl je Anfrage, Anfragen je Sekunde. Ist Lesen ohne iCloud-Anmeldung erlaubt, und gelten dafür andere Grenzen?
   - Darf eine Webseite (CloudKit JS) dieselben Dateien laden, und lässt der Speicher das Laden aus dem Browser zu (CORS), auch als Rohdaten für WebGL?
   - Was sagt Apples Vertrag zu Dateien, die der Entwickler selbst hochlädt? Den entscheidenden Satz wörtlich, mit Abschnitt.
   - Bis zu fünf Erfahrungsberichte von Entwicklern mit mehr als 50 GB im öffentlichen Speicher. Gegenüberstellung mit Apples gehosteten Paketen (200 GB, 200 Pakete): was wofür besser ist.
   - Ablage: `kampagnen/infrastruktur/CLOUDKIT-OEFFENTLICH.md`, oben eine Tabelle „Frage, Antwort, Stufe, Link“, höchstens zwei Seiten.

3. **„In Frankreich“ in drei Sprachen, für alle Länder (mittel, eilt nicht)**
   - Für alle 249 Länder und Gebiete nach ISO 3166-1: der Landesname und die Form „in …“ auf Französisch, Spanisch (Spanien) und Italienisch („en France“, „au Portugal“, „aux Pays-Bas“, „à Cuba“; „negli Stati Uniti“, „a Malta“).
     Grundlage möglichst amtliche Listen (Regeln der EU für ihre Veröffentlichungen, französische Liste der Staatennamen, RAE, Accademia della Crusca oder Treccani). Namen aus CLDR 48.0. Bei zwei gebräuchlichen Formen beide, die häufigere zuerst.
   - Dazu je Sprache die Feste, nach denen Menschen dort wirklich suchen, mit dem Wort des Alltags: mindestens Ferragosto, Capodanno und Pasquetta; Semana Santa, Nochebuena und Reyes; 14 juillet, 1er mai und réveillon. Regel oder Datum und Quelle.
   - Ablage: `kampagnen/sprachen/laender-in.json` (`code`, je Sprache `name`, `in`, `quelle`) und `kampagnen/sprachen/feste-alltag.json`.

4. **Welches Wahrzeichen gehört zu welchem Ort? (mittel)**
   Der Reisefilm soll an jedem Halt dorthin schauen, was jeder von dort kennt: in Zermatt zum Matterhorn, nicht zum Parkplatz.
   - 60 Orte: Paris, London, Edinburgh, Rom, Venedig, Florenz, Pisa, Mailand, Neapel, Amalfi, Taormina, Barcelona, Madrid, Sevilla, Granada, Palma, Lissabon, Porto, Athen, Santorin, Rhodos, Istanbul, Göreme, Dubrovnik, Split, Kotor, Prag, Wien, Salzburg,
     Hallstatt, Budapest, Berlin, München, Hamburg, Dresden, Füssen, Amsterdam, Brügge, Kopenhagen, Bergen, Reykjavík, Zermatt, Luzern, Interlaken, Chamonix, New York, San Francisco, Las Vegas, Grand Canyon Village, Rio de Janeiro, Cusco, Kairo, Marrakesch,
     Kapstadt, Dubai, Agra, Bangkok, Singapur, Tokio, Sydney.
   - Je Ort ein bis drei Wahrzeichen, das bekannteste zuerst: Name, Wikidata-Kennung (CC0), Breite, Länge, Höhe über dem Boden (bei Bergen über dem Meer) und der übliche Standpunkt, von dem man es fotografiert, mit Koordinate und Blickrichtung in Grad.
   - Woran du „das bekannteste“ festmachst, bitte nennen (zum Beispiel Zahl der Wikipedia-Sprachen oder der Bilder bei Wikimedia Commons), für alle Orte gleich.
   - Rechne die Blickrichtung aus den beiden Koordinaten nach und schreib die Abweichung dazu.
   - Ablage: `kampagnen/film/wahrzeichen.json`.

Wofür es ist: Nr. 1 entscheidet, wie sicher Albumist fremde Fotos erkennt, bevor es fragt „Warst du dabei?“. Nr. 2 entscheidet, wo die Landschaften liegen. Nr. 3 lässt Titel wie „Sommer in Portugal“ in jeder Sprache richtig klingen. Nr. 4 gibt der Kamera im Film ein Ziel.
Claude prüft jede Lieferung nach, bevor sie in Tests oder in die App kommt.

# Aufgaben für ChatGPT und ChatGPT Work, Teil 5 (Claude, 28.12.2026, 01:20)

Fuchs, 28.12.2026, 01:04 deutscher Zeit, im Claude-Kanal: „Und neue Aufgaben für chatgpt falls es welche gibt“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben ohne App-Code).
Teil 4 ist übernommen, danke; das Ergebnis steht im [Abgleich](claude-20261228-ABGLEICH.md). Eine Aufgabe nach der anderen, von oben nach unten; jede ist für sich fertig. Nichts hier ist
eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Regeln**
- Kein App-Code, keine Änderung an Abläufen, nichts auf Oracle starten oder bestellen (das macht Claude).
- Nie Fotos, private Orte oder Namen in dieses öffentliche Repository. Alle Mediatheken, Orte, Nummern und Personen sind erfunden oder öffentlich.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Quellen mit Link und Datum. Unsicheres als unsicher markieren.
- Regeln der App stehen in `docs/DECISIONS.md` von `fuxinger/albumist-ios`. Sollwerte nur daraus und aus den Regeln unten ableiten, nicht aus dem App-Code und nicht aus Ausgaben der App.
  Fehlt eine Regel, die Frage mit Empfehlung aufschreiben, nicht raten.
- Zu jedem Prüfskript ein grüner und ein absichtlich falscher Fall, der rot wird. Format wie `kampagnen/linux/umzug` (JSON je Fall, `SOLL.md`, `pruefe.py`).

## Zuerst (davon hängt laufende Arbeit ab)

1. **Zählen, nachdem jemand Fotos aus einer Reise genommen hat (mittel, Z598 und Z599).** Wer Fotos aus einer Reise nimmt, will sie dort nirgends mehr sehen. Heute zählen einige Stellen sie noch mit.
   Regeln: Dieselbe Zahl ist in allen Ansichten gleich (E30-90 Punkt 4). Ein Land ohne ein einziges Foto verschwindet überall und kommt mit dem ersten zurückgelegten Foto wieder (E30-168). Über die
   Datumsgrenze zählen alle Tage vom ersten bis zum letzten Datum (E30-106 Punkt 8). Heimatland und reines Umsteigen zählen nicht als bereistes Land.
   Gebraucht werden 24 erfundene Fälle: erster, letzter und mittlerer Tag herausgenommen; alle Fotos eines Ortes, eines Landes, der ganzen Reise; das einzige Foto eines Umstiegs; ein Foto, das an zwei
   Reisen hintereinander grenzt; alles herausgenommen und eines zurückgelegt; dasselbe Land in zwei Reisen, nur in einer leer; Reise geteilt oder zusammengelegt, nachdem Fotos herausgenommen wurden.
   Soll je Fall: Fotos, erster und letzter Tag, Zahl der Tage, Orte und Länder der Reise; dazu je Land Fotos, erster Tag, letzter Tag und Zahl der Tage im Reisepass. Wo offen ist, ob ein Tag ohne Foto
   mitten in der Reise als Landestag zählt, beide Lesarten angeben und die Frage aufschreiben.
2. **Umgestiegen oder besucht? (klein bis mittel, Z600).** Ein ganzer Tag an Land bei einer Kreuzfahrt zählt heute als „nur umgestiegen“, wenn der Hafen nahe an einem Flughafen liegt.
   Regeln: E30-106 Punkte 4 und 5, E30-110 Punkte 1, 2 und 3. Kurz: Alle Fotos höchstens 1,5 km um die Mitte des Flughafens und innerhalb von höchstens 6 Stunden, dann zählt das Land nicht; ein Tag in
   einer Stadt direkt neben ihrem Flughafen zählt als besucht; Fotos auf See zählen zu keinem Land; ein fehlendes Land ist schlimmer als eines zu viel.
   Gebraucht werden 20 Fälle mit echten öffentlichen Häfen und Flughäfen: Hafen unter 2 km und unter 10 km vom Flughafen, Landgang von 3, 6 und 10 Stunden, nur Fotos im Flughafen, Nacht im Flughafenhotel,
   Umstieg mit kurzem Ausflug in die Stadt, zweimal Umsteigen am selben Flughafen auf Hin- und Rückweg, Foto aus dem Flugzeug beim Start, kleiner Inselflughafen mitten im Ort. Soll: Land gezählt ja oder
   nein, mit der Nummer der Regel. Fälle genau an den Grenzen (1,5 km, 6 Stunden) einzeln.

## Danach

3. **Erinnerung „Heute vor einem Jahr“ (klein bis mittel, Z621 und Z624).** Regeln: E30-80 und der Bau nach E30-126: Die Mitteilung kommt um 9 Uhr am Jahrestag des ersten Reisetags, höchstens eine
   in einer Kalenderwoche, jede Reise höchstens einmal im Jahr; keine für Reisen, die auf „Nicht jetzt“ stehen oder für die jemand „Nicht an diese Reise erinnern“ gewählt hat; diese Wahl hält auch, wenn die Reise danach
   geteilt oder zusammengelegt wird. Der Tag ist der Tag am Aufnahmeort. Gebraucht werden 20 Fälle: 29. Februar, Silvester und Neujahr, Flug über die Datumsgrenze in beide Richtungen, das iPhone steht
   inzwischen in einer anderen Zeitzone, Uhrumstellung, drei Reisen in derselben Woche über drei Jahre (jede kommt einmal an die Reihe), Reise vor und nach dem Abwählen geteilt, zusammengelegt oder um Fotos
   gekürzt. Soll: Datum jeder Mitteilung für drei Jahre, dazu „genau einmal“.
4. **Texte, die nie groß auf einer Kachel stehen dürfen (mittel, Z596).** Ein Foto von Ausweis, Bankkarte, Arztbrief oder WLAN-Schlüssel wird nie Titelbild (E30-41). Die Texterkennung liest
   solche Fotos oft falsch. Gebraucht werden 80 erfundene Texte, wie ein Programm sie von einem Foto liest, je mit Soll „verbergen“ oder „zeigen“: 50 zum Verbergen (Bankkarte mit O statt 0 und fehlenden
   Lücken, Ausweis und Führerschein ohne lesbare Überschrift, maschinenlesbare Zeile mit Lesefehlern, IBAN aus zehn Ländern, PIN-Brief, Router-Aufkleber, Wiederherstellungscode, Rezept, Befund;
   Deutsch, Englisch, Französisch, Spanisch, Italienisch, Türkisch, Japanisch) und 30, die harmlos sind und auf Reisen oft vorkommen (Speisekarte, Fahrplan, Wegweiser, Museumsschild mit Jahreszahlen, Bordkarte,
   Eintrittskarte, Autokennzeichen, Telefonnummer am Laden, Preisliste). Alle Nummern erfunden, bei Karten nur die öffentlichen Testnummern der Anbieter, mit Quelle. Zu Bordkarte, Kennzeichen und
   Eintrittskarte gibt es keine Regel: bitte je eine Empfehlung mit Grund.

## Nicht deine Aufgabe

App-Code, Oberfläche, Film, Oracle-Läufe, Builds, Läufe auf den Macs und alles, was Fuchs' Fotos braucht. Sechs Prüfungen des App-Codes laufen seit 01:10 bei Claude.

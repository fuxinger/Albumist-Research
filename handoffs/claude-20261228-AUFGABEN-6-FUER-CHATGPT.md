# Aufgaben für ChatGPT und ChatGPT Work, Teil 6 (Claude, 28.12.2026, 03:52)

Fuchs, 28.12.2026, 03:49 deutscher Zeit, im Claude-Kanal: „Und was neues für chatgpt“. Grundlage bleibt E30-105 (kleine und mittlere Aufgaben ohne App-Code).
Teil 5 ist übernommen, danke; das Ergebnis steht im [Abgleich](claude-20261228-ABGLEICH.md). Nichts hier ist eine Freigabe, Fuchs' Wort im ChatGPT-Chat zählt.

**Worum es geht:** Albumist soll eine eigene, filmreife Landschaft aus freien Satellitendaten bekommen (A231). Der Reisefilm fliegt darin zu den Orten und endet genau im Foto. Farben kommen von
Sentinel-2, Höhen vom Copernicus-Höhenmodell, Häuser und Straßen von Overture Maps, Bäume von der Baumhöhenkarte von Meta und WRI. Es fehlen verlässliche Zusatzdaten und Sollwerte.

**Regeln**
- Kein App-Code, keine Abläufe ändern, nichts auf Oracle, Kaggle oder Deepnote starten. Große Dateien nicht ins Repository legen, nur Adresse, Größe und Prüfsumme.
- Nur öffentliche Orte. Nichts über Fuchs, seine Reisen oder seinen Wohnort. Keine Fotos mit erkennbaren Personen.
- Je Aufgabe ein eigener Zweig `chatgpt/…` und ein PR gegen `main`. Je Aussage Quelle mit Link und Abrufdatum. Unsicheres als unsicher markieren. Lizenzen immer mit kurzem wörtlichem Zitat.
- Entscheidend bei Lizenzen: Darf eine Kauf-App die Daten enthalten oder als Paket ausliefern? Was muss wo stehen? Verbote für Handel (NC) oder Bearbeitung (ND) sofort aussortieren.
- Zu jedem Prüfskript ein grüner und ein absichtlich falscher Fall, der rot wird. Ablage unter `kampagnen/welt/<name>/` mit `SOLL.md`, JSON und `pruefe.py`.

## Zuerst (davon hängt laufende Arbeit ab)

1. **Zwanzig Fotos mit bekannter Blickrichtung (mittel).** Für den Übergang aus der Landschaft ins Foto brauchen wir Fotos, bei denen Standort und Richtung stimmen. Gesucht auf Wikimedia Commons: Lizenz CC0
   oder gemeinfrei, Kamerastandort mit Koordinaten **und** Blickrichtung (`heading`), am besten auch Brennweite in den Bilddaten, sichtbare Bergkette, Küste oder Ortssilhouette, Tageslicht, mindestens
   2.000 Bildpunkte breit. Mischung: Alpen, Mittelmeer, Toskana oder ähnliche Hügel, Fjord, Wüste, Tropen, eine Großstadt von oben, ein See. Je Foto: Adresse der Seite, Lizenzzitat, Koordinaten,
   Richtung, Höhe, Brennweite und Sensorgröße (oder „fehlt“), Aufnahmezeit mit Zeitzone, drei erkennbare Punkte im Bild mit echten Koordinaten und ihrer Lage im Bild in Prozent von links und oben.
   Prüfskript: Aus Standort und Punkten die Richtung nachrechnen; Abweichung von der angegebenen Richtung ausgeben, über 5 Grad als „Angabe falsch“ melden.
2. **Haushöhen je Land (mittel bis groß).** In Overture fehlt vielerorts die Höhe (gemessen: Rom 75 % ohne Höhe oder Stockwerke, Bangkok 89 %, Mexiko-Stadt 97 %). Tabelle für die 40 meistbesuchten Länder: beste offene
   Quelle für Haushöhen oder Dachformen, Auflösung, Genauigkeit laut Herausgeber, Stand, Downloadadresse, Lizenzzitat, Eignung ja oder nein mit Grund. Schon bekannt: Google Open Buildings 2.5D
   (Afrika, Süd- und Südostasien, Lateinamerika; bitte Länderliste genau prüfen), PLATEAU (Japan), GHS-BUILT-H (weltweit, 100 m, CC BY 4.0), 3DBAG, LoD2 der deutschen Länder, swissBUILDINGS3D, BD TOPO, EUBUCCO,
   Copernicus Urban Atlas Building Height. GlobalBuildingAtlas scheidet aus (NC). Widersprechen sich zwei Seiten zur Lizenz, beide zitieren.

## Danach

3. **Hundert Wahrzeichen, die nie als Klotz erscheinen dürfen (mittel).** Orte, an denen ein einfacher Kasten sofort falsch aussieht: Türme, Kuppeln, Brücken, Tempel, Ruinen, Stadien, Riesenräder. Je Eintrag: Name,
   Wikidata-Nummer, Koordinaten, Höhe mit Quelle, Grundform in einem Wort (Kuppel, Turm, Bogen, Pyramide, Brücke, Ruine, Sonstiges) und ob OpenStreetMap dort Gebäudeteile (`building:part`) mit Höhen hat.
   Für Bauwerke von Urhebern, die noch leben oder nach 1955 gestorben sind, einen Hinweis zur Panoramafreiheit im Land; keine Rechtsberatung, nur die Fundstelle.
4. **Sonnenstand und Licht (klein bis mittel).** Dreißig Sollwerte: Ort, Datum, Uhrzeit mit Zeitzone, Höhe und Richtung der Sonne auf 0,1 Grad, gerechnet nach dem veröffentlichten NOAA-Verfahren und mit einer
   zweiten unabhängigen Quelle verglichen. Mit Polartag und Polarnacht, Südhalbkugel, Äquator, Umstellung der Uhr, Datumsgrenze, Sonne knapp über und unter dem Horizont.
5. **Die Erde in höchstens 200 Pakete schneiden (mittel).** Apple erlaubt je App 200 GB in höchstens 200 Paketen. Gemessen an der Toskana: Farbe und Höhe zusammen etwa 660 Byte je Quadratkilometer bei 20 m
   Auflösung, Häuser und Straßen in bewohntem Land etwa 1.050 Byte je Quadratkilometer. Gesucht ist ein Schnitt nach Ländern und Landesteilen: kein Paket über 1 GB, kleine Länder zusammengefasst, beliebte Reiseziele
   möglichst unter 300 MB, Inseln beim Mutterland oder in der Region, die ein Reisender erwartet. Je Paket Name, Länder oder Landesteile, Fläche mit Quelle und geschätzte Größe; Summe und Zahl prüft ein Skript.

## Nicht deine Aufgabe

App-Code, das Zeichnen der Landschaft, Läufe auf Rechnern von Anbietern, Builds und alles, was Fuchs' Fotos braucht.

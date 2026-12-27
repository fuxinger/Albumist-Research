# Z611 · Wie soll eine Reise im eigenen Land heißen?

Vorschlag für Fuchs, 28.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/1af65fba7c46a54035ceb5f053e8dcd1b87227b9/handoffs/claude-20261228-AUFGABEN-4-FUER-CHATGPT.md) · [offene Entscheidung Nr. 6](https://github.com/fuxinger/Albumist-Research/blob/1af65fba7c46a54035ceb5f053e8dcd1b87227b9/GEMEINSAM.md)

**Empfehlung:** Trägt ein Ort mindestens zwei Drittel aller Fotos, nimm seinen Namen. Sonst nimm die beiden meistfotografierten Orte in Besuchsfolge. Bei Gleichstand gewinnt der frühere. Ortsnamen in der Sprache des Nutzers anzeigen. Bei mehr als 24 Zeichen zuerst einen gebräuchlichen Kurznamen versuchen, sonst nur den Hauptort. Den Titel änderbar lassen.

So wird aus 66 Bildern in Paris und 34 in Versailles „Paris & Versailles“. Bei 67 und 33 bleibt „Paris“. Diese absichtlich knappe Grenze zeigt auch den Nachteil einer harten Schwelle. Ein zusätzliches Foto kann einen Ort aus dem Titel verdrängen. Daher einen selbst gewählten Titel immer bewahren.

**30 von 40** erfundenen Wunschtiteln stimmen in beiden Sprachen exakt mit der einfachen Regel überein. Das ist eine Probe an selbst entworfenen Beispielen, keine Nutzerbefragung. Neunmal wäre ein gemeinsamer Landschafts- oder Regionsname schöner, einmal passen drei Städte. Vorschlag für später: Nur bei einer belegten gemeinsamen Region deren Namen anbieten. Aus bloßen Zählern keine Aktivität, Jahreszeit oder Reiserichtung erfinden. „Portland“ und „Washington DC“ bezeichnen in den Beispielen Portland in Oregon und die US-Hauptstadt.

## Vergleich der Apps

- [Apple Fotos](https://support.apple.com/en-gb/guide/iphone/iph7cce5d7a2/27/ios/27) gruppiert Reisen anhand der Aufnahmeorte.
- [Google Fotos](https://support.google.com/photos/answer/10688442?hl=en-en) lässt Titel von Reisen und Ereignissen in Erinnerungen bearbeiten.
- [Polarsteps](https://support.polarsteps.com/hc/en-us/articles/24002602537618-How-to-adjust-your-step-name-video) übernimmt Änderungen an den Namen einzelner Stationen ins Reisebuch.

Abruf 28.12.2026. Keine dieser Quellen belegt eine bestimmte Gewichtung nach Fotozahl. Die Schwelle und alle Titel sind eigene Vorschläge.

## Beispiele

[Maschinenlesbare Liste](reisenamen-v1.json) · [Vergleich](pruefe_reisenamen.py). Als Eingabe dienen nur Orte in Besuchsfolge und Anzahlen. Die Landeskennung gliedert die Testreihen. Die beiden Titel sind Sollvorschläge.

| Fall | Orte und Fotos | Deutsch | Englisch |
|---|---|---|---|
| DE01 | Berlin 86 · Potsdam 11 | Berlin | Berlin |
| DE02 | Köln 42 · Bonn 39 | Köln & Bonn | Cologne & Bonn |
| DE03 | Hamburg 4 · Lübeck 36 · Wismar 32 | Lübeck & Wismar | Lübeck & Wismar |
| DE04 | München 40 · Augsburg 40 | München & Augsburg | Munich & Augsburg |
| DE05 | Rostock 16 · Stralsund 18 · Greifswald 20 | Ostseeküste | Baltic Coast |
| DE06 | Trier 13 · Koblenz 27 · Bonn 5 | Trier & Koblenz | Trier & Koblenz |
| DE07 | Freiburg im Breisgau 30 · Baden-Baden 25 | Freiburg & Baden-Baden | Freiburg & Baden-Baden |
| DE08 | Dresden 53 · Meißen 16 · Pirna 10 | Dresden | Dresden |
| DE09 | Heidelberg 28 | Heidelberg | Heidelberg |
| DE10 | Passau 21 · Regensburg 28 · Ulm 23 | Donau-Städte | Danube Cities |
| US01 | New York 90 · Boston 21 · Albany 3 | New York | New York |
| US02 | Seattle 30 · Portland 31 | Seattle & Portland | Seattle & Portland |
| US03 | San Francisco 45 · Monterey 37 | San Francisco & Monterey | San Francisco & Monterey |
| US04 | Chicago 39 · Milwaukee 21 · Madison 4 | Chicago & Milwaukee | Chicago & Milwaukee |
| US05 | Miami 28 · Key West 25 · Orlando 24 | Florida | Florida |
| US06 | Santa Fe 6 · Denver 31 · Boulder 34 | Denver & Boulder | Denver & Boulder |
| US07 | Washington DC 45 · Baltimore 37 | D.C. & Baltimore | D.C. & Baltimore |
| US08 | New Orleans 60 · Baton Rouge 30 | New Orleans | New Orleans |
| US09 | Honolulu 47 | Honolulu | Honolulu |
| US10 | Los Angeles 41 · Santa Barbara 38 · San Diego 43 | Südkalifornien | Southern California |
| FR01 | Paris 66 · Versailles 34 | Paris & Versailles | Paris & Versailles |
| FR02 | Paris 67 · Versailles 33 | Paris | Paris |
| FR03 | Lyon 32 · Annecy 32 · Grenoble 5 | Lyon & Annecy | Lyon & Annecy |
| FR04 | Nice 31 · Cannes 25 · Antibes 23 | Côte d’Azur | French Riviera |
| FR05 | Strasbourg 27 · Colmar 25 | Straßburg & Colmar | Strasbourg & Colmar |
| FR06 | Bordeaux 55 · Arcachon 14 | Bordeaux | Bordeaux |
| FR07 | Marseille 4 · Arles 32 · Avignon 29 | Arles & Avignon | Arles & Avignon |
| FR08 | Saint-Malo 18 · Dinan 19 · Rennes 23 | Bretagne | Brittany |
| FR09 | Lille 28 | Lille | Lille |
| FR10 | Brest 22 · Quimper 22 · Vannes 22 | Bretagne | Brittany |
| JP01 | Tokyo 55 · Yokohama 16 | Tokio | Tokyo |
| JP02 | Kyoto 38 · Nara 33 | Kyōto & Nara | Kyoto & Nara |
| JP03 | Osaka 6 · Kobe 22 · Himeji 28 | Kōbe & Himeji | Kobe & Himeji |
| JP04 | Sapporo 32 · Otaru 29 · Hakodate 25 | Hokkaidō | Hokkaido |
| JP05 | Hiroshima 35 · Onomichi 32 | Hiroshima & Onomichi | Hiroshima & Onomichi |
| JP06 | Nagoya 34 · Gifu 17 | Nagoya | Nagoya |
| JP07 | Kanazawa 23 · Toyama 23 · Fukui 2 | Kanazawa & Toyama | Kanazawa & Toyama |
| JP08 | Naha 18 · Ishigaki 17 · Miyakojima 21 | Okinawa | Okinawa |
| JP09 | Nagasaki 32 | Nagasaki | Nagasaki |
| JP10 | Tokyo 25 · Kyoto 25 · Osaka 25 | Tokio, Kyōto & Osaka | Tokyo, Kyoto & Osaka |

`python3 pruefe_reisenamen.py` prüft alle 80 Titel einschließlich Leerzeichen in NFC und nennt Abweichungen zur Regel. Längster Titel 24 Zeichen. Die 10 Abweichungen sind ausdrücklich erwünscht. Negativprobe: DE01 in einer Kopie auf 25 Zeichen verlängern, Dateipfad übergeben. Fehler bei DE01.

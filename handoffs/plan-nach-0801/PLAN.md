# Teil 48 · Der Weg zum fertigen Reisefilm

**Wir planen mit Kaggle bis zum App-Store-Start.** Die Standardbedingungen schließen gewerbliche Nutzung aus [K1, K6]. Für diesen Plan nehmen wir an, dass Entwicklung, Speicherung, Ausfuhr und spätere Nutzung der Ergebnisse erlaubt sind. Vor dem Einsatz ist das zu klären. Der Plan startet und kauft nichts.

**Ich würde den ersten Film an einer Reise messen, die wir vorher nie gesehen haben.** Du öffnest Albumist, siehst dein eigenes Foto und erkennst beim Abheben die Küste, den Ort und den Weg, den du gefahren bist. Die Kamera folgt der Strecke. Bevor sie landet, ist schon zu erkennen, wo dein Foto entstanden ist. Dann hält sie wirklich inne. Auch am anderen Ende der Welt muss das gelingen.

Die 50 beliebten Orte aus dem ersten Plan reichen dafür nicht [I12]. Auch eine höhere Flugbahn, die fehlende Häuser verdeckt, wäre durchgefallen. Zuerst entsteht die bestmögliche Fassung eines Films. Dann muss dieselbe Reise auf dem iPhone genauso gut aussehen und klingen. Das iPhone erkennt die Reise aus deinen Fotos. Kein Dienst bekommt die Auswahl mit. Wer zwischen unserem Film und einem sorgfältigen Handschnitt wählen kann, soll lieber unseren zeigen.

**Das erste kleine Budget gehört der unabhängigen Kopie.** Wenn Kaggle am Tag vor der Einreichung wegfiele, müssten wir den Film noch verbessern, neu bauen und ausliefern können. Das prüfen wir vor der Veröffentlichung. Wer den Film später anschaut, braucht weder Kaggle noch einen laufenden Albumist-Server.

## 1 · Rechnen und sichern

Stand 02.01.2027. Überall Konto nötig. [Originalstellen](quellen.json) mit […] für Auszüge. Zeiten sind Grenzen oder Richtwerte.

| Angebot | Woche · Lauf · Platz | Aufgabe und Bedingung |
|---|---|---|
| Kaggle CPU / GPU / TPU [K1–8] | CPU offen / meist 30 h / früher 20 h · 12 / 12 / 9 h · je 20 GB Ausgabe | „[…] internal, personal, non-commercial use, […]“ CPU prüft Daten, GPU lernt Dächer und Fassaden, TPU nur bei gemessenem Vorteil. |
| Oracle A1 [O1–6] | 2 Kerne, 12 GB RAM, bis 336 Kernstunden je Woche · keine feste Laufgrenze belegt · 200 GB inkl. System | „[…] ausschließlich für Ihren internen Geschäftsbetrieb zu nutzen […]“ Optionaler Kontrolllauf nach Vertrags- und Platzprüfung. |
| GitHub Linux und Mac [G1–4] | Öffentlich, Standard, keine feste Wochenzahl · 6 h und 14 GB Platte je Lauf · Free bis 20 zugleich, davon 5 Macs | „You may only access and use GitHub Actions to develop and test your application(s).“ Nur App-Bau und Tests. |
| Deepnote Basic [D1–6] | Drosselbar, keine feste Wochenzahl · bis 8 h · 2 vCPU, 5 GB RAM, Platte offen | „[…] solely for Customer’s business purposes, in accordance with these Terms.“ Nur interne Stichproben bei passendem Auftrag. |

**Vor dem Wechsel [R1–3, O4–5, I8a].** A136 endet spätestens am 6. Januar um 23:59 MEZ. Für die Lieferung bis 8. Januar gilt ein eigener Auftrag. Zuerst Originale, Kachelverzeichnis samt Lücken, Rechte, Werkzeuge, Versionen, Parameter, Gewichte, Prüfsummen und letzte Auftragsstände unabhängig sichern. Jede Datei zurücklesen, eine Gegend daraus neu bauen. Private Berichte getrennt schützen. Bei über 20 GB Objekt- und Archivspeicher zusammen droht beim Wechsel der Verlust aller dortigen Objekte. Erst mit bestätigter Restzeit und Freigabe große Höhenzuschnitte, fehlende Zutaten und Vergleichsbilder vorziehen.

**Kaggle bis zum Start [K2, K7–8, I13, R1].** 9.800 × 33 MB ergeben 323,4 GB Zutaten. Private Datensätze haben zusammen 200 GB. Ausgaben der Notebooks sind gesondert begrenzt, ihre dauerhafte Aufbewahrung ist ungeklärt. Nur geprüfte Teilmengen einlesen. Nach jedem Block Ergebnis, Herkunft und Fortsetzung außerhalb sichern. Nur private Läufe, höchstens fünf zugleich, nie doppelt. Bei fehlender Quittung zuerst abgleichen.

**Sicherung.** Fehlt eine zweite unabhängige Kopie, nur freigegebene Projektdaten zusätzlich sichern. Preise auf Seite 3.

<div style="break-before: page"></div>

## 2 · Wie die ganze Reise aufs iPhone kommt

**Weg G [I12, I14].** Alle Geräte bekommen bei der Installation dieselben Daten. Die App speichert wiederkehrende Bauteile, Baumarten und Oberflächen einmal. Pro Ort bleiben gemessene Geländeformen, Wasserlinien, Wege, Gebäudeumrisse, Höhen, Dachkanten und Verweise auf diese Bauteile. Vorberechnete Sichtbereiche erlauben dem Telefon, nur Sichtbares zusammenzusetzen. Für die letzten Meter darf das iPhone aus deckungsgleichen eigenen Fotos Tiefe ergänzen. Keine erfundenen Wahrzeichen. Ortsnamen und Wege bleiben lokal. Das ersetzt heutige Karten-, Such- und „Umsehen“-Abfragen [I5]. Apple kennt beim Bezug Konto, Gerät und IP [A8]. Identische Abrufe verraten keine Reiseauswahl. Auch keine Ortskennung in Fehlerberichten.

**[Modell](zahlen.json) · [Rechnung](rechnung.py).** Drei verschiedene Halte, ein passender Ort je Gegend. Dezimale Einheiten. 20 / 100 Mbit/s netto, Zeit in Sekunden = MB × 8 / Mbit/s. A–D bis zu drei ganze Pakete, bei C Einzelabrufe, zusätzlich einmal 500 MB Grundwelt (200 / 40 s). E und G inklusive Grundwelt. Programm und Auspacken extra. „Sofort“ nach Installation, „bereit“ nach allen Abrufen und Berechnungen.

| Weg · Umfang | Anbieter GB | Gerät MB | 20 / 100 Mbit/s · s | Ganze Reise in voller Güte · sofort / bereit |
|---|---:|---:|---:|---:|
| A · 3.000 fertig, 200 Pakete | 105–159 | 1.575–2.385 | 630–954 / 126–191 | 0 / 72,9 % |
| B · Zutaten für 5.000, 200 Pakete | 165 | 2.475 | 990 / 198 | 0 / 88,5 % |
| C · CloudKit je Halt | 400–700 | 105–159 | 42–64 / 8–13 | 0 / 94,1 % |
| D · 1.000 fertig + 4.000 Zutaten, 60 + 140 Pakete | 167–185 | bis 2.871 | 1.148 / 230 | 0 / 88,5 % |
| E · 50 fertig, zehn feste Pakete | 1,75–2,65 | 2.250–3.150 | 900–1.260 / 180–252 | 1,22 / 1,22 % |
| **G · zehn feste Pakete, drei Versuche** | **12 / 24 / 48** | **12.500 / 24.500 / 48.500** | **5.000 / 1.000 · 9.800 / 1.960 · 19.400 / 3.880** | **alle angestrebt, ungemessen** |

**Was die Rechnung aussagt [R1, R10].** Fototage als angenommene Chance p je Halt, ganze Reise bei unabhängigen Halten p³. Bei 90 % sind je nach Zusammenhang 70–90 % möglich. 98 % bei 9.800 und 99 % bei 7.500 widersprechen einander. C rechnet separat mit 98 %. E und die reine Fernsicht F (2,46 GB) scheiden aus. Für G zählen nur tatsächlich vollständige erste Wiedergaben, je Haltzahl und Landschaft getrennt. D erreicht vor dem Eigenbau nur 34,3 % im Modell.

**Grenzen [A1–9, C1–6, R4–5].** Ab iOS 26 sind 200 Kennungen und 200 GB komprimiert enthalten. Größte relevante Version je Kennung über alle Plattformen. Zehn je Einreichung, bei 200 also mindestens 20 Einreichungen. App separat bis 4 GB unkomprimiert. A/B/D/E/G innerhalb der Grenzen ohne Lieferaufschlag. A/B/D verraten Apple die Paketwahl, C die Ortsabfrage. Zeit und Folge können die Route zeigen. Bei C sehen Entwickler auch Vorgang und wiederkehrende Kennung. Öffentlich lesbar ohne iCloud-Konto, bis 1 PB frei. Startquote, Transfer und Mehrkosten offen. Kein Verkauf von iCloud-Zugang. Bei Drosselung lokal bleiben.

**Platzprobe G.** Nach 2 GB gemeinsamen Bauteilen bleiben im Mittel höchstens 1,02 / 2,24 / 4,69 MB je bisheriger Gegend. Die restliche Welt braucht ebenfalls Platz. Erst je Schicht und Ortsart messen, nach Fläche und Bebauung hochrechnen, dann am Gesamtpaket prüfen. Zwei Stände bräuchten beispielhaft 25 / 49 / 97 GB vor Zusatzplatz. Die kleinste gleich gute Fassung gewinnt. Reicht keine, Datenaufbau überarbeiten und größere Stufen prüfen. Bei sichtbarem Verlust bleibt die Einreichung offen. Eigenes Verfahren nur bei mindestens einem Drittel weniger Bytes als das beste fertige [I12]. Selbst ein Drittel weniger als 323,4 GB ergäbe noch 215,6 GB.

**Warum direkt zeichnen [R1, I1, B1–3].** Vier Computerproben, je Halt 4–9 min Zeichnen und 8–10 min Umrechnen. Drei Halte seriell 36–57 min. Mit 3 s Reserve für 15 s Start braucht B lokal Faktor 180–285, für 15 min am Strom Faktor 2,4–3,8. iOS kann abbrechen. Alle 10 s sichern. G nutzt sofort zeichnbare Bauteile.

<div style="break-before: page"></div>

## 3 · Wie der Film die Abnahme verdient

**Ab 8. Januar [R1, I7].** Zwei normale Claude-Stränge für Film und App-Korrekturen. Zwei sparsame für Startseite und Freigabe, bei Bedarf ein dritter für Bildquellen. ChatGPT prüft Rechte, Referenzen und Zahlen, Rechner übernehmen freigegebene Serien. Du entscheidest am Gerät. Die [neuen Schwellen](zahlen.json) sind Vorschläge.

**1 · Ein Film, der von selbst entsteht [R11–12, R14, R17–18, I1, I13–16].** Zuerst Export, Fotoaustausch, fehlende Häuser, Wasser und Rückflug absichern. Dann mit freien Bildern aus dem Toskana-Vorschlag (60 Fotos) die App selbst Reise, Halte, Blick und Schnitt finden lassen. Eine zweite Reise mit Insel und Gebirge bleibt bis zur Gegenprobe unbekannt. Keine Handkorrektur. Je eine aufwendige Referenz und dieselbe Kamerafahrt im gepackten Format erzeugen. PR #293 dient nur als Idee.

Das Album öffnet mit dem eigenen Bild. Beim Abheben löst sich der Vordergrund zuerst, dahinter werden Horizont und Weg sichtbar. Über Land führt das Licht vom Morgen bis in die Nacht. Kurze Stadtflüge folgen den Häusern. Ein Ort bekommt einen eigenen Bogen. Vor der Landung muss die Blickrichtung lesbar sein. Exakt nur bei einem sicheren Foto, passender Kamera und freier Bahn [I1], sonst weich. Im Foto ruht die Bewegung. Aus demselben Bild zurückfliegen. Am Schluss wird die Strecke zum Passstempel. Ohne Ortsbeleg bleibt es bei Fotos.

**2 · Kleinster Gerätetest.** Der Filmstrang packt beide Reisen in ein festes Apple-Paket. Code bleibt in der App [A5, T4]. Auf schwächstem und neuem Zielgerät frisch installiert, offline, nach Abbruch, Neustart und Update. Bei gleichen Installationen Netzverkehr über verschiedene Reisen vergleichen. Schon eine Ortsanfrage, falsche Landung, fehlende Schicht, sichtbare Verschlechterung, Ladepause oder Start über 15 s stoppt den Ausbau. Ziel für 95 % der Starts höchstens 2 s. Bei 60 Hz je bewegter Phase 95 % der tatsächlichen Bildabstände bis 20 ms, keiner über 50 ms. Wärme, Speicher, Batterie und Spitze beim Update messen. Bei Fehler Ursache isolieren und erneut vergleichen.

**3 · Bild und Ton [R6–8, I7, I14, I16].** Vor der Serie jede Schicht einzeln ausblenden und gegen die Referenz prüfen. Kaggle lernt Geschosse, Fensterabstände und lokale Materialien aus lizenzierten Ansichten. Elf Fassaden reichen nicht. Andere Städte zurückhalten. Baumarten an Krone, Stamm, Wind und Übergang in die Ferne erkennen. Italiens Dachleser ab 200 Häusern, Städte und Flüge trennen, mindestens 5 km Abstand. Alle sieben Dachmerkmale auf mindestens sechs unabhängigen Laserfeldern bestehen. Ferrara allein zählt nicht. Sonst Quellen verbessern. Nach der Startseite Ton eigener Aufnahmen ohne Sprache lokal nutzen, sonst passende Naturtöne. Musik leise. Anruf, Stummschalter und Rückkehr prüfen.

**4 · Getrennte Urteile [R6, R15–16, I15].** Nur eigens zugelassene Bilder und freie Probefilme für Menschen. Forschungsdaten bleiben gesperrt. Für das Programm laut Teil 47 mindestens 60 unabhängige Paare, 24 zusätzliche Kontrollpaare und zwölf neue Personen. Schlussprobe je geprüftem Ort mit 100 Paaren und 24 Menschen, also 5.952 Antworten samt Kontrollen. Jede Klasse 45–55 % richtig, Ortserkennung je Klasse mindestens 80 %, alle weiteren Sperren aus Teil 47. 197 Nachweise an 100 Orten, höchstens vier je Ort. Selbst wenn alle passen, fehlen für 100 Einzelurteile mindestens 9.803 weitere Blicke. Ein Gesamturteil gibt keinen Ort frei.

**Der ganze Film entscheidet.** Aus denselben Bildern mit gleichem Ton einen erstklassigen Handschnitt gegen die Automatik stellen. Reihenfolge auslosen, Herkunft verdecken. „Welchen würdest du vorführen?“ Je Landschaft mindestens 18 von 24 frischen Stimmen für die App, Gleichstand zählt gegen sie. Bei Niederlage die erste schwache Szene finden, ihre Regel verbessern und mit neuen Reisen wiederholen. Danach dein Vorher-nachher-Vergleich.

**Wofür ich Geld einsetzen würde [P2–5, S1–8].** Alle Beträge vor Steuern, jeder Auftrag erst nach deiner Freigabe.

- **Sicherung nur bei Bedarf.** Backblaze B2, 6,95 USD/TB je 30 Tage, erste 10 GB frei. 400–700 GB kosten 2,71–4,80 USD, bei zusätzlichen 323,4 GB Zutaten insgesamt 4,96–7,04 USD. Alte Versionen extra. Abruf bis zum Dreifachen des Monatsmittels frei, dann 0,01 USD/GB. Liegen 700 GB erst am letzten Tag eines 30-Tage-Monats dort, kostet einmaliges Rücklesen 6,30 USD zusätzlich.
- **Unabhängiger Neubau einer Probe.** Zuerst lokal. Sonst bei Scaleway beispielhaft je 10 h CPU und GPU mit 100 bzw. 150 GB Platte und je einer IPv4 für zusammen 9,24 €. Keine Laufzeitzusage. Danach alle Mietposten und Rechnungen prüfen. Ausschalten allein genügt nicht.

<div style="break-before: page"></div>

## 4 · Vom besten Film bis zur Einreichung

**5 · Welt nach der Probe [R1, I12–13].** Rechte und Kachelränder weltweit prüfen. Lücken außerhalb der 9.800 Gegenden schließen, auch auf Inseln, an den Polen und der Datumsgrenze. Ein Halt je bisheriger Gegend ergäbe 343–519,4 GB und seriell rund 1.960–3.103 Vierkernstunden. 409 Blöcke zu höchstens 24 Halten. Je vollem Block 4,8–7,6 Vergleichsstunden und 0,84–1,272 GB Ausgabe. Auf Kaggle samt Nebenarbeiten messen, über 10 h oder 16 GB teilen.

**Technikprobe [I13].** Je 505 unabhängige neue Reisen in acht Ortsarten [R17], gesamt 4.040. Eine pro Person, alle Halte beim ersten Start offline fehlerfrei. Für eine unabhängige repräsentative Ziehung abseits der Lernorte ergibt 8 × 0,99⁵⁰⁵ ≤ 0,05 eine gemeinsame einseitige 95-%-Absicherung für mindestens 99 % technische Zuverlässigkeit je Klasse. Sonst nur Fehlersuche. Nach Änderungen Stichprobe und Fehlerbudget neu planen.

**Ausstieg.** Vor dem Kandidaten Kaggle sperren. Aus gesicherten Quellen und Gewichten eine neue Gegend bauen. Pakete aus Kopie herstellen, Prüfsummen, Installation und Rückkehr nach Updateabbruch prüfen. Abweichung klären. Nach Start lokal weiterarbeiten.

**Parallel die App [R9, R13, I1–11, I13–15].** Anzeige, Angebot, Kauf, Sicherung, Alben, Analyse, Reisen und Zählung in dieser Reihenfolge einbauen. 7.143 Linux-Tests grün. Je Fehler vorher rot, danach grün belegen, Mac und Gerät ergänzen. Alben und Zählung doppelt prüfen. Bei Fehler stoppen. Nach dem Film baut ein Strang die Startseite. Seidenfaden hinter dem Motiv, Erde unter dem Foto, zwei Tipps je Aufgabe. Erst nach deinem Ja verbinden. Ein Punkt Versatz maximal, drei Punkte als Fehler entdecken. Widget mit beiden Exporten, lokaler Satz, Tiefe, Siri, Kurzbefehle, VoiceOver und fünf geprüfte Sprachen (DE, EN, FR, ES, IT) bleiben in 1.0. Voller Film im Stromsparmodus. Eine Schutzfassung besteht die Probe nie.

**Gesamteindruck [I15].** Drei bis fünf Menschen und ein verblindetes Prüfteam bewerten Bedienung, Gestaltung, Neuheit und Eigenständigkeit. Nach Umbau unabhängig wiederholen.

**Extern [I2–6, I8–11, T1–3].** Der Freigabestrang löst sieben Schalter auf, entfernt Testzugänge und Rückkanäle, lässt Altversionen auslaufen und klärt Z395. Von small per PR auf full, big von Hand auf main. Tabellen ohne Sperre, Meldungen geklärt, Linux, Mac, StoreKit, alle Bediengruppen, Erststart, Größen, Schrift, hell und dunkel, 10.000 Fotos in 15 min. Erst nach VALID für diesen Bau, Betaprüfung samt Paketen und deinem Ja 10–20 Tester. Bei Fehler intern bleiben.

**Store.** Du wählst nach der Beta den Kandidaten. Dann nur Korrekturen. F1–F13, Geräte samt Hitze, iCloud, Backup und Kauf auf Zweitgerät sowie 50.000 Fotos in 45 min. 14 Tage absturzfrei bei dir und mindestens drei Testern, 14 Tage ohne falsche Alben, Rücknahmefehler oder verlorene Entscheidungen bei mindestens drei Externen, sieben Tage ohne Hänger über zwei Sekunden. Bei Kauf-, Daten- oder Analyseänderungen die Prüffenster gemäß I4 neu beginnen. Marke, Händler, Bank, Steuer, Verträge, Rechte, Datenschutz samt Manifest, Alter, Export, Hilfe, Store-Texte, Bilder, Demo und Prüfnotiz abgleichen. Drei Reisefilme und zehn Alben frei, Preisstaffel 6,99 € und später 9,99 € beibehalten [I5]. Mitgliedschaft regulär 99 USD jährlich oder Landespreis [A6]. Nur mit deinem Ja App, Einmalkauf und Pakete einreichen.

**Risiken nach Schaden · erstes Zeichen → Ausweg**

**Verlust** · Kopie unlesbar → Original behalten. **Ortsverrat** · Netzspur variiert → Abruf sperren.<br>
**Rechte** · Quelle unklar → ersetzen. **Daten** · Rücknahme fehlerhaft → Einbau anhalten.<br>
**Bild** · Ort verkannt → Blick korrigieren. **Hitze** · Film stockt → teure Schicht vorrechnen.<br>
**Store** · Testschalter im Archiv → intern bleiben. **Kosten** · Mietposten bleibt → Kündigung prüfen.

**Deine Entscheidungen**

- Ortsabfragen abschaffen? Ja, schon die Paketwahl kann Ziele verraten.
- Wie viel Platz? Kleinste gleich gute Welt, damit das Gerät auch beim Update benutzbar bleibt.
- Was darf warten? CloudKit und Nachtarbeit, weil der Film sofort laufen muss.
- Kleine Ausgaben? Sicherung zuerst, weil verlorene Originale kaum ersetzbar sind.
- Wann einreichen? Nach deinem Vergleich und dem Neubau ohne Kaggle, damit wir später Fehler beheben können.

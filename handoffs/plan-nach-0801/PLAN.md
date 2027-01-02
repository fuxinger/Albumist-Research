# Teil 48 · Neufassung in Arbeit

**Geänderte Grundlage vom 2. Januar 2027.** Für diese Planung nehmen wir an, Kaggle bis zur Veröffentlichung für Albumist verwenden zu dürfen. Der bisherige Hinweis zu den Standardbedingungen bleibt als Vertragsbefund bestehen. Es gibt keinen Zieltermin. Kleine Ausgaben werden als Optionen geprüft. Keine Freigabe für Betrieb oder Kosten.

## Bisherige Fassung aus #292 zum Abgleich

**Kaggle erlaubt den Dienst nach seinen Standardbedingungen nur für persönliche, nicht gewerbliche Zwecke.** Damit fällt Kaggle auch als Lager für die verkaufte App aus [K1, K6]. Wir müssen die Originale anderswo sichern und bei jeder Datei klären, was wir verwenden dürfen. Wenn das offenbleibt, bauen wir sie aus erlaubten Quellen neu auf.

**Mein Vorschlag ist ein Film, der schon im Flugmodus läuft.** Auf jedes iPhone kommt dieselbe kleine Welt. Das Handy findet deine Reise, beginnt mit deinem Foto und fliegt über deine Strecke. Wo wir die Landschaft genau kennen, sinkt die Kamera bis ins Bild. Wo uns Häuser fehlen, bleibt sie über den Bergketten und Küsten. Dein Foto zeigt, wie es dort wirklich aussah.

Zwei ganz verschiedene Reisen müssen mit denselben Dateien auskommen. Keine Anfrage darf verraten, wo du warst. Heute fragt die App dafür noch bei Apple nach. Das muss sich ändern [I5].

**Wie oft können wir ganz nah heran?** Angenommen, wir bereiten die 50 meistbesuchten Gegenden vor. In unserer Beispielrechnung könnten wir dann bei rund einer von hundert Reisen mit drei Halten überall ganz nah heran. Wie oft es wirklich klappt, wissen wir noch nicht. Deshalb würde ich zuerst einen überzeugenden Flug für jeden Ort bauen und erst danach mehr Nahansichten. Bisher hat kein Ort die strenge Bildprüfung bestanden [R6].

**Am dringendsten ist die Sicherung.** Der bisherige Zugang kann schon am 6. Januar enden. Auf die Zeit bis zum 8. würde ich mich nicht verlassen [R2–3]. Dieser Plan stellt nichts um.

## 1 · Womit rechnen wir?

Stand 02.01.2027. Alle Angebote brauchen ein Konto. Wochenwerte sind keine Restguthaben. [Belege mit Originalwortlaut](quellen.json) · […] markiert Auszüge. Wo kein Anbieter die Kauf-App ausdrücklich nennt, ist die Einordnung unsere vorsichtige Lesart.

| Anbieter | Je Woche · je Lauf · Platz | Für die Kauf-App |
|---|---|---|
| Kaggle CPU / GPU / TPU [K1–5] | CPU offen, GPU meist 30 h, TPU 20 h nur Richtwert · 12 / 12 / 9 h · je 20 GB Ausgabe | „You will only use the Services for your own internal, personal, non-commercial use, […]“ Alle drei 0 h. |
| Oracle A1 [O1–6] | Bis 336 OCPU-h bei 2 Kernen und 12 GB RAM, monatlich 1.500 OCPU-h und 9.000 GB-h · kein festes Laufende belegt · 200 GB inkl. System | „[…] ausschließlich für Ihren internen Geschäftsbetrieb zu nutzen […]“ Eigene Vorarbeit erst nach Vertrags- und Platzprüfung. Kapazität und Erhalt unsicher. |
| GitHub Linux / Mac [G1–4] | Öffentlich, Standard, keine feste Wochenzahl · je Auftrag 6 h und 14 GB Platte · Linux 4 CPU/16 GB RAM, Mac M1 3 CPU/7 GB RAM · Free bis 20 zugleich, davon 5 Macs | „You may only access and use GitHub Actions to develop and test your application(s).“ App bauen und prüfen. Keine Serienproduktion oder Verteilung. |
| Deepnote Basic [D1–6] | Keine feste Wochenzahl, drosselbar · bis 8 h · 2 vCPU, 5 GB RAM, Platte offen | „[…] solely for Customer’s business purposes, in accordance with these Terms.“ Nur interne Stichproben bei passendem Vertrag. Bildungskonten ausgeschlossen. |

**Unabhängig bleiben.** Erste Wahl ist ein vorhandener eigener Rechner mit freiem Platz und ohne Mehrkosten. Fehlt er, nur bestätigte interne A1-Arbeit, sonst Pause. GitHub-Macs bleiben der App vorbehalten [R3].

**Vor dem Wechsel [R1–3, O3–5].** Für A136 gilt spätestens 06.01.2027, 23:59 MEZ, bei früherem Ende sofort Schluss. Erst Frist, Bestand, Rechte und privaten Zielplatz prüfen. Nach gesondertem Auftrag Originale, Kacheln samt Lücken und Rang, Lizenzen, Werkzeuge, Versionen, Parameter, Zwischenstände, Prüfsummen und letzte Auftragsstände unabhängig sichern. Private Berichte getrennt geschützt halten. Ohne Oracle ein Paket aus der Kopie neu aufbauen und vergleichen. Unklare Aufträge nie doppelt rechnen. Beim Wechsel über 20 GB Objekt- und Archivspeicher zusammen droht Verlust **aller** dortigen Objekte, unabhängig von der Blockplatte.

<div style="break-before: page"></div>

## 2 · Was kommt tatsächlich aufs iPhone?

**Empfehlung E.** Die App enthält Höhen, Küsten, Städtenamen und Linien für die ganze Welt. Alle erhalten bei der Installation dieselben geprüften Nahansichten. Die App wählt erst danach lokal. Apple sieht den App-Bezug samt Konto, Gerätekennung und IP, aber aus der immer gleichen Auswahl kein Reiseziel [A5, A8]. Keine reiseabhängigen Updates, Nachladungen, Messberichte oder Rückfragen bei Karten, Wegsuche, Ortsnamen und „Umsehen“. Das ändert die heutige Vorgabe [I5].

**[Modellannahmen](zahlen.json) · [Rechnung](rechnung.py).** Drei verschiedene Halte, ein passender Ort je Gegend, Größen vorläufig wie übertragen. 20 und 100 Mbit/s netto angenommen. Bei Bedarf bis zu drei volle Pakete im ungünstigsten Zuschnitt des Modells. Grundwelt als Annahme zusätzlich 500 MB, also 200 oder 40 s bei der Installation. App-Code separat. E enthält sie bereits. Zeiten in Sekunden aus MB × 8 / Mbit/s, ohne Auspacken.

| Weg und Umfang | Beim Anbieter | Aufs Gerät | 20 / 100 Mbit/s | Alle Halte voll, sofort / vorbereitet |
|---|---:|---:|---:|---:|
| A · 3.000 fertig, 200 Pakete | 105–159 GB | 1.575–2.385 MB | 630–954 / 126–191 | 0 / 72,9 % |
| B · 5.000 als Zutaten, 200 Pakete | 165 GB | 2.475 MB | 990 / 198 | 0 / 88,5 % |
| C · CloudKit, fertige Halte einzeln | 400–700 GB | 105–159 MB | 42–64 / 8–13 | 0 / 94,1 % |
| D · 1.000 fertig, weitere 4.000 als Zutaten, 60 + 140 Pakete | 167–185 GB | bis 2.871 MB | 1.148 / 230 | 0 / 88,5 % |
| **E · 50 fertig, dieselben 10 Pakete für alle** | **1,75–2,65 GB** | **2.250–3.150 MB einmalig** | **900–1.260 / 180–252** | **1,22 / 1,22 %** |

„Sofort“ heißt nach Installation ohne weiteren Abruf. „Vorbereitet“ setzt passende, freigegebene Bilder an jedem Halt schon spielbereit voraus. D bei geladenen Fertigpaketen vor dem Eigenbau nur 34,3 %. Für A, B und D erfährt Apple bei Abruf die Paketkennung, bei C die angeforderte Ortskennung. Zeit, Netzadresse und Folge können Regionen oder Route verraten. Entwickler sehen bei C auch Zeit, Vorgang und eine wiederkehrende Kennung [C4]. Ein Protokoll jedes Pakets ist unbelegt. A–D dienen nur zum Vergleich.

**Anteil ganzer Reisen.** Als Annahme wird der Anteil p der Fototage zur Chance je Halt. Für drei unabhängige Halte gilt p³. Bei p = 90 % ergibt das für einen, drei und sechs Halte 90 %, 72,9 % und 53,1 %. Bei drei Halten ohne Unabhängigkeit 70–90 %. C nutzt gesondert 98 % für 9.800 Gegenden. 99 % für 7.500 passen nicht in dieselbe Reihe [R1]. Die Ortsliste [R10] enthält keine Reisen. Auch mehrere Orte je Gegend ändern die Rechnung. Zwei je Gegend erfordern bei A mindestens 210 GB. Später nur lokal je Reise zählen, ob wirklich alle Halte beim ersten Start bestehen, getrennt nach Haltzahl, ohne Rückversand.

**Platz und Geld.** Ab iOS 26 sind 200 Kennungen und 200 GB komprimiert enthalten. Je Kennung zählt die größte relevante Version über alle Plattformen. Zuerst höchstens zehn mit der App, für 200 mindestens 20 Einreichungen [A1–5, A9]. A, B, D, E daher 0 zusätzliche Lieferkosten innerhalb der Grenzen. D erreicht bei angenommenen 10 % Aufschlag bis zu 203,5 GB. Die alten 113,029 GB für 199 Pakete gelten für andere Schichten [R4]. C bleibt offen wie in [R5]. Bis 1 PB kostenlos, öffentlich ohne iCloud-Konto lesbar. Startmenge, Transfer und mögliche Folgekosten bleiben ungeklärt. Den Zugang zu iCloud selbst darf man nicht verkaufen. Bei Drosselung lokal weiterspielen und Wartehinweis beachten [C1–6].

Apple-Mitgliedschaft regulär 99 USD jährlich oder Landespreis [A6]. Ohne bestehende Deckung und bei strikt null laufenden Kosten entfällt der Store. Vergleich außerhalb des Plans [P1] · Cloudflare R2 Standard für 400–700 GB neu 7,22–12,77 USD/Monat für Speicher, ggf. Anfragen und Steuern zusätzlich.

**Nachrechnen** · Im Ordner `python3 rechnung.py --test`, dann `python3 rechnung.py --kurz`. Ohne `--kurz` erscheinen alle Werte. Die Datei `zahlen.json` trennt Vorgaben und Vorschläge. App inkl. Grundwelt separat gegen 4 GB unkomprimiert prüfen [A7]. Auf dem Gerät Platz für Updates, alte Fassung und bis zu 159 MB Rechenergebnis einplanen. Den tatsächlichen Höchstwert messen.

<div style="break-before: page"></div>

## 3 · Vom geretteten Bestand zum ersten echten Film

**Was noch auf die große Maschine gehört [R1–3].** Nach Freigabe und Sicherung in der bestätigten Restzeit speicherintensive Höhenzuschnitte, fehlende Zutaten und vergleichbare Ortsproben samt Laufzeit, Speicher und fertigem Bild vorziehen. Bei knappem Platz haben die Originale Vorrang. 9.800 × 33 MB sind 323,4 GB. Je ein fertiger Halt ergäbe 343–519,4 GB und seriell 1.960–3.103 Rechnerstunden. 400–700 GB Gesamtbedarf separat betrachten. Schon die Zutaten übersteigen die 200 GB der A1 [O3].

**Ab 8. Januar [R1].** Zwei normale Claude-Stränge für Filmtechnik und App-Korrekturen. Zwei sparsame für Startseite allein und Freigabe, bei Bedarf ein dritter für Bildquellen. ChatGPT prüft Rechte, Referenzen und Rechnungen. Rechner übernehmen später freigegebene Serien und Vergleiche. Du entscheidest am Gerät [I7]. Folgende Schwellen ohne Quellkürzel sind Vorschläge.

1. **Kleinster Versuch auf dem iPhone.** Nach Rechteprüfung baut der Filmstrang ein festes Apple-Paket mit fünf freien Orten, Stadt, Küste und Berg eingeschlossen. Geschätzt 60–95 Minuten auf vier Kernen [R1]. Programm und Skripte bleiben in der App, nur geprüfte Daten im Paket [T4]. Auf dem schwächsten Zielgerät zwei erfundene Reisen mit frei nutzbaren lokalen Bildern automatisch auslesen, eine außerhalb des Pakets. Frisch installiert, Flugmodus, wenig Platz, unterbrochenes Update und beschädigte Datei testen. Im Netzvergleich bei gleichem Installationszustand keine ortsabhängige Anfrage. **Abbruch bei über 265 MB je Paket, Filmstart nach mehr als 15 s [I1], einer verratenen Region, einer falschen Landung oder einer Ladepause im Film.** Dann kleinere Schichten, letzte intakte Version und Fernsicht. Besteht die Probe, die ersten zehn Pakete mit erlaubten öffentlichen Reiserouten optimieren. Vorrang hat das Paket, das je MB die meisten Reisen vervollständigt. Ohne Routendaten bleibt die Rangfolge eine Annahme.
2. **Die Welt verkleinern.** Als Alternative F nach der Probe ein einheitliches Höhenbild für 9.800 Gegenden testen. Je 0,2 MB als Ziel, 256 × 256 Zellen mit Höhe und Flächenart in drei Byte ergeben 196.608 Byte. Bei 50 km rund 195 m je Zelle. Mit Grundwelt 2,46 GB für alle, ausschließlich Fernsicht. Silhouetten gegen echte Blicke prüfen. Bei sichtbaren Fehlern höher fliegen. Danach für Nähe wiederkehrende Bauteile einmal speichern, je Ort nur Form, Lage und Material. Für alle Zutaten in Apple-Paketen müssten es im Mittel höchstens 20,41 MB je Gegend sein. Nur bei gleicher Bildgüte weiterverfolgen.
3. **Den Engpass messen.** Vier Computerproben ergeben je Halt 4–9 Minuten Zeichnen plus 8–10 Minuten Umrechnen [R1]. Drei Halte brauchen 36–57 Minuten. Direkt ins iPhone-Format zeichnen spart im Idealfall die zweite Stufe, es bleiben 12–27 Minuten. Für 12 s nach 3 s Reserve müsste die Verarbeitung mit lokalen Zutaten 180–285-mal schneller sein, für 15 Minuten am Strom 2,4–3,8-mal. CPU, Grafik, Wärme, Akku, Speicher und Abbruch je Stufe messen. Alle 10 s den Fortschritt sichern und dort fortsetzen. iOS darf abbrechen [B1–3]. Ziel verfehlt oder Nacht ausgefallen? Der vorbereitete Film bleibt.
4. **Gleichzeitig die App absichern.** Der zweite normale Strang prüft am aktuellen App-Stand die acht Gruppen [R9] in dieser Reihenfolge. Anzeige, Angebot, Kauf, Sicherung, Alben, Analyse, Reisen, Zählung. Fachtest vorher rot, danach grün, ausgegliederte Entscheidungen gesondert vergleichen. Dann alle gemeinsam auf Linux, Mac und Gerät, einschließlich Abbruch vor gesicherter Rückgabe, Doppelstart, voller Platte, Vorschau und Rückgängig. Bei unerklärtem Grün vorher oder Rot danach die Gruppe und Folgegruppen anhalten.

**Bilder und Ton [R6–8, I1, I7].** Nach der Probe lernt der Filmstrang Fensterabstände und Geschosse aus erlaubten Aufnahmen und prüft an anderen Städten. Die elf Beispiele reichen dafür nicht. Baumkronen nach Art, Wind und Ferne vergleichen, am Originalton Stimmen und Musik ausschließen, sonst leiser Wind. Der Dachleser für Italien beginnt mit 200 Häusern. Städte und Flüge trennen, mindestens 5 km Abstand. Ferrara beruht auf derselben Höhenquelle und genügt als Gegenprobe nicht. Nur bei sieben bestandenen Merkmalen auf mindestens sechs unabhängigen Laserfeldern alte Dächer ersetzen.

Teil 47 unverändert anwenden. Für das Programm mindestens 60 unabhängige Paare, 24 zusätzliche Kontrollpaare und zwölf unvorbereitete Personen. Alle Sperren müssen grün sein. Pro freigegebenem Ort 60 eigene Paare. Forschungsdaten bleiben für die Sichtung durch Menschen gesperrt [I7]. Für Blind- und Dachtest erst gesondert zugelassene Bilder und Freigabe zur Sichtung klären, sonst keine Abnahme. Bewegung und Ton an freigegebenen Probefilmen auf dem iPhone prüfen, auch bei Anruf und Stummschaltung.

<div style="break-before: page"></div>

## 4 · Vom guten Bild bis zur Einreichung

**Zusammenführen [I1, I4, I7].** Nach Filmprobe und Korrekturen verbindet Claude die automatisch erkannte Reise mit der eigenen Karte. Ein Strang führt allein die Startseite vor. Der Seidenfaden bleibt hinter dem Motiv, unter dem Foto dreht sich die Erde. Jede Aufgabe ist in zwei Tipps erreichbar. Ohne dein Ja am Gerät bleibt die bisherige Startseite. Album öffnet mit Foto, Flug stoppt und ruht im Bild, Album schließt mit derselben Reise. Exakt nur bei genau einem sicheren Foto und freiem Anflug, in Städten weich. Standort und Blick vor dem Film lokal prüfen. Auch der Rückweg aus dem Foto muss stimmen. Bei fehlender Ortsangabe nur Fotos. Auch mit einem Ort, leerer Mediathek, Pause, Sprung, reduzierter Bewegung und offline kein Sprung oder fremdes Ende. Im Mac-Bildtest höchstens ein Punkt Versatz, den absichtlich eingebauten Fehler von drei Punkten finden. Bei Fehler nachbessern und die Nahfahrt zurückhalten.

**Extern [I2–5, I8–11, T1–3].** Der Freigabestrang klärt mit dir vorab Marke, Altersregeln, Lizenzen, Verträge, Steuer und Bank. Alle sieben internen Schalter im Code auflösen. Testfreischaltung, Selbsttest samt Versand, Fremdprüfung und Dateiimport entfernen, Restalben vorher klären, alte Builds mit Adresse ablaufen lassen. Widget verschieben oder Mac-Export beider Teile belegen. Regelmäßige Orte und Startseite regulär freigeben oder verschieben. Die eigene Landschaft braucht einen geprüften Weg für alle. Z395 ist noch ohne Testerfreigabe. Erst Hänger beheben und Prüflisten abgleichen. Von `small` per eigenem PR auf `full`, dann `big` von Hand auf `main`. Tabellen von Hand prüfen, keine ⛔. Meldelisten leer oder jede Ausnahme einzeln genehmigt. Linux, Mac, StoreKit, alle Bediengruppen einschließlich großer Mediathek und langsamer Tests, Release-Start, Neunutzerlauf, helle und dunkle Phasenbilder, Gerätegrößen, Schrift, Bedienungshilfen und 10.000 Fotos in 15 Messminuten grün. Erst nach `VALID` für genau diesen Build, Beta-Prüfung samt Paketen und deinem Ja den Link für 10–20 Tester öffnen. Sonst intern bleiben.

**Store [I2–6].** Nach einem erfolgreichen Testlauf mit Externen bestimmst du den Kandidaten. Dann nur Fehlerkorrekturen. Bei Eingriffen in Kauf, Daten oder Analyse starten auch die Prüffenster mit Menschen neu [I4]. Am selben Stand 50.000 Fotos in 45 Messminuten, alle Gerätetests samt Hitze, iCloud, Backup, VoiceOver und Kauf auf Zweitgerät. Lücken beheben oder von dir mit Grund offenlassen. F1–F13 vollständig nachweisen. Darunter sind 14 Tage ohne Absturz bei dir und mindestens drei Testern, 14 Tage ohne Meldungen zu falschen Alben, Rücknahme oder verlorenen Entscheidungen bei mindestens drei Externen und sieben Tage ohne Hänger über zwei Sekunden. Das sind Prüffenster, keine Termine.

Der Freigabestrang muss die deutsche und englische Store-Seite, Bilder, Demo, einmalige Freischaltung, drei freie Reisefilme und zehn Alben, Datenschutzseite und -manifest, Händlerstatus, Support, Alter, Export, Gerätegruppen und Prüfnotiz mit Archiv und kompletter Startliste abgleichen. Erst mit deinem Ja App, ersten Einmalkauf und nötige Pakete gemeinsam einreichen.

**Risiken nach möglichem Schaden · erstes Zeichen → Ausweg**

1. Datenverlust · Kopie unlesbar → Sicherung und Wiederaufbau vorziehen.
2. Ortsverrat · andere Netzspur → Abruf sperren, lokal bleiben.
3. Rechtefehler · Herkunftslücke → Schicht isolieren und ersetzen.
4. Falsche Alben oder Käufe · Abbruch verliert Zustand → betroffene Gruppe zurückhalten.
5. Unrealistische Nähe · Blindtest rot → Abstand halten.
6. Überlast · Hitze oder Pause → vorbereitete Fassung.
7. Store-Sperre · Testschalter im Archiv → intern korrigieren.
8. Zusatzkosten · Freimenge unklar → ohne Buchung beim lokalen Weg bleiben.

**Deine fünf Entscheidungen**

- Ortsabfragen ersetzen? Ja, schon die Auswahl kann eine Region verraten.
- Gleiche Pakete? Erst ein Paket erproben, weil der volle Satz bis zu 3,15 GB braucht.
- Neue Startseite? Erst nach deinem Gerätevergleich, damit alle Wege erhalten bleiben.
- Was darf nach 1.0 kommen? Widget, CloudKit, flächendeckende Dächer und nächtliches Zeichnen, weil der Film auch ohne sie laufen muss.
- Preis? Ich empfehle einmalig 9,99 € ab Start [R1]. Das spart den Preiswechsel in Kaufdialog und Werbung. Die alte Staffel ab 6,99 € [I5] ändert sich erst mit deinem Ja.

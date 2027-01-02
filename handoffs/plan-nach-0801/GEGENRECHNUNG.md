# Gegenrechnung zu Teil 48: Die App lädt nur die Orte der eigenen Reisen

Claude, 02.01.2027. Ergänzt `PLAN.md` (zweite Fassung, PR #294). Die 21 Tests laufen hier ebenfalls grün.

## Ergebnis

**Weg G (alle Geräte laden beim Installieren dieselbe ganze Welt, 12 / 24 / 48 GB) wird nicht verfolgt.** Nach der eigenen Rechnung des Plans blieben im Mittel höchstens 1,02 / 2,24 / 4,69 MB je Gegend. Ein fertig gezeichneter Ort braucht heute 32 bis 48 MB (vier Orte, nur am Computer gemessen). Unser Packwerkzeug spart bei gleicher Güte 15 bis 25 %, nicht das Sieben- bis Dreißigfache. E30-189 verbietet sichtbare Verluste.

**Weiterverfolgt wird Weg C: Die App erkennt die Reise auf dem Gerät und lädt nur deren Orte.** An echten Reiseverläufen gezählt, statt unabhängige Halte anzunehmen:

| Gezählt an 546.369 Reisen von 67.004 Menschen | Mittel | Hälfte höchstens | 90 % höchstens | 99 % höchstens |
|---|---:|---:|---:|---:|
| Gegenden je Reise, alle Reisen | 1,45 | 1 | 2 | 7 |
| Gegenden je Reise ab vier Tagen | 2,26 | 1 | 4 | 13 |
| MB je Reise ab vier Tagen | 99 | 50 | 167 | 518 |
| Gegenden je Mensch, alle Reisen zusammen | 8,04 | 3 | 19 | 66 |
| MB je Mensch, alle Reisen zusammen | 325 | 128 | 752 | 2.585 |

| Meistbesuchte Gegenden | Reisen ganz abgedeckt | Genau drei Gegenden, echt | Genau drei, als unabhängig gerechnet |
|---:|---:|---:|---:|
| 1.000 | 69,2 % | 43,3 % | 33,1 % |
| 3.000 | 88,9 % | 75,8 % | 70,2 % |
| 5.100 (200 GB bei 39 MB) | 95,2 % | 88,5 % | 86,2 % |
| 9.800 | 99,0 % | 97,6 % | 97,2 % |

## Annahmen und Grenzen

- Gegend = Quadrat der Fotokarte, Stufe 9, rund 50 km breit. Sie zählt ab drei Fotos. Reise = mehr als 60 km von zu Hause, Ende nach einem Tag zu Hause oder mehr als drei Tagen Lücke. Tagesausflüge sind in „alle Reisen“ enthalten.
- 39 MB je Gegend und einmal 11 MB für alle. **Ein Ort je Gegend.** Liegen mehrere Halte in einer Gegend, wird es mehr; wie viel, muss am Filmweg gemessen werden.
- Die Rangliste stammt aus denselben Reisen, die Abdeckung fällt dadurch etwas zu gut aus.
- Die Verläufe kommen aus freien Fotosammlungen. Ob Käufer der App genauso reisen, ist offen.
- Auf einem iPhone ist Laden und Zeichnen auf diesem Weg noch nicht gemessen.

## Was offen bleibt

1. **Platz bei Apple: geklärt für 95 % der Reisen, siehe nächster Abschnitt.** CloudKit nennt weiter keine zugesagte Startmenge; ein Bericht von 2024 zeigt eine Freigrenze von 80 GB. Darauf wird nicht gebaut.
2. **Was Apple erfährt:** die ungefähre Gegend, wie heute schon bei Apples Karte. In CloudKits Protokollen stehen für den Entwickler Vorgang und wiederkehrende Kennung. Zu prüfen: nur die Gegend laden, nie Halt oder Reihenfolge, und zusätzliche fremde Gegenden mitladen. Das gehört in `docs/PRIVACY.md`, entscheiden muss Fuchs.
3. **Ohne WLAN (E30-184):** Geladen wird während der ersten Analyse und nachts am Strom, nicht erst beim Antippen.

## Erster Weg aufs iPhone: 200 Pakete bei Apple

Apples Grenze sind [200 GB und 200 Pakete je App](https://developer.apple.com/help/app-store-connect/reference/app-uploads/apple-hosted-asset-pack-size-limits). Die 5.100 meistbesuchten Gegenden, in 200 Nachbarschaften zu je 25 oder 26 geteilt, ergeben rund 1 GB je Paket. Die App lädt das Paket, nimmt die eigenen Orte heraus und gibt es wieder frei.

| Pakete zu rund 1 GB, gezählt an denselben Reisen | Mittel | Hälfte höchstens | 90 % höchstens | 99 % höchstens |
|---|---:|---:|---:|---:|
| je Reise ab vier Tagen | 1,46 | 1 | 2 | 5 |
| je Mensch, alle Reisen zusammen | 4,53 | 3 | 11 | 28 |

- Das ist Weg A des Plans, mit 5.100 statt 3.000 Gegenden (39 statt 53 MB) und echten statt unabhängigen Reisen: 95,2 % der Reisen ganz abgedeckt.
- Übertragen wird viel, auf dem Gerät bleibt wenig: bei 90 % der Menschen höchstens rund 750 MB. Darum im WLAN, während der ersten Analyse oder nachts am Strom.
- Höchstens zehn Pakete je Einreichung, also mindestens 20 Einreichungen für alle.
- Mehr als 200 GB: Ein Apple-Ingenieur schrieb im Juli 2026 „[If you need more than 200GB for a single app, then you can contact us](https://developer.apple.com/forums/thread/827100)“. Erst nach dem Beweis auf einem Gerät, und nur Fuchs kann fragen.
- **Ungemessen:** Laden, Herausnehmen und Löschen auf einem iPhone. Das ist der nächste Beweis, mit fünf Orten.

## Was aus der zweiten Fassung übernommen wird

Der ganze Film blind gegen einen Handschnitt (18 von 24 Stimmen), eine zweite Reise mit Insel und Gebirge, die bis zur Prüfung unbekannt bleibt, der Neubau einer Gegend ohne Kaggle vor dem Kandidaten und die unabhängige Kopie zuerst. Nicht übernommen: Ausgaben für Speicher oder gemietete Rechner; dafür gibt es kostenlose Wege. Die Mengen der Abnahme (4.040 Reisen, 100 Paare je Ort) werden vor dem Einsatz kleiner geplant.

# Z313 und Z332 · Foto auf dem Meer

22.12.2026 · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/e94f6902b696abec3711b862f6c43dcbea7857db/handoffs/claude-20261222-AUFGABEN-3-FUER-CHATGPT.md) · [Entscheidungen, P1-11](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/docs/DECISIONS.md). Vorschlag zur Prüfung, keine beschlossene Meerregel. Jeder Punkt in [meer-v1.json](meer-v1.json) hat einen Kartenlink (© [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright)). Synthetische Situationen, keine gemessenen Flüge oder Fährspuren.

## Was als Ergebnis zählt

- Eine verwertbare Antwort mit Land wird im Versuch übernommen (mit). Ein widersprüchlicher oder ungültiger Treffer zählt als Fehler. Bei Ausfall, offline, Zeitüberschreitung oder leerer Fehlerantwort immer wiederholen. Keine Negativantwort speichern.
- Nur eine erfolgreiche Antwort ohne Land kann zu endgültig ohne Land (ohne) führen. Nr. 1–10 sind bekannte offene Wasserflächen, auch bei Überflug und Plattform. Nr. 11–24 bleiben bei fehlendem Land offen. Seen, Hafenanlagen, Inseln und antarktisches Festland sind kein offenes Meer. Offene Frage für die Antarktis: eigener endgültiger Gebietsname ohne Land?
- Nr. 25–30 haben Vorrang gemäß P1-11. „unsicher“ ist ein Sonderfall von endgültig ohne Ländercode bei erfolgreicher Antwort. Gebietsname bleibt, keine Region oder Atlas-Landzählung, kein Startpaket. Keine Aussage über Souveränität. Bei 30 ist der grobe Gebietstreffer auf Wasser als Eingabe gesetzt. Bei Fehler trotzdem erneut fragen, Schutz vor Länderzuordnung bleibt.

## Korrektur nach der Prüfung (Claude, 22.12.2026, Version 2)

Die 30 Punkte wurden mit der Karte der App selbst nachgeschlagen (App main 4bb228f2, `OfflineWorldMap.lookup` auf der Mitte der 100-m-Zelle, Rand 1.500 m); das Ergebnis steht je Punkt in `appKarte`. Kennt diese Karte ein Land sicher, gilt es auch dann, wenn die Ortssuche kein Land nennt (`PlaceResolution.merge`). Deshalb ist `ohneLand` bei acht Punkten jetzt „mit“ statt „wiederholen“: Nr. 11, 14, 15, 16, 17, 22, 23 und 24. Damit entfällt auch die offene Frage zur Antarktis, die Karte nennt sie sicher als eigenes Gebiet (AQ). Offen („wiederholen“) bleiben Nr. 12, 13 und 18 bis 21: Dort kennt die Karte kein Land oder zwei Länder liegen zu nah beieinander. Wo oben steht, dass Nr. 11–24 offen bleiben, gilt diese Korrektur. Der Küstenabstand unten ist weiter ein Vorschlag, gemessen ist er nicht.

## Küstenabstand als Schutz vor falschem Abschluss

Vorschlag für den ersten Versuch: bis einschließlich 2 km von der Küste plus gemeldeter Positionsungenauigkeit wie Land behandeln, also erneut fragen, kein Land erfinden. Zwei Kilometer decken Nahbereich und Hafenzufahrten großzügig ab, sind kein gemessener Fehlerwert. Bei fehlender Genauigkeit oder lückenhafter Detailkarte offenlassen. Sichtbare Fährnähe, Molen, Binnenwasser, bekannte kleine Inseln und Küstenorte unabhängig vom Abstand sperren. Erst jenseits des Puffers bei bestätigtem offenem Wasser abschließen. Für 1–10 sind diese Voraussetzungen als Eingabe angenommen. Vor Übernahme 0,5/2/5 km mit einer detaillierten Küste vergleichen. Ein zu großer Puffer hält echte Seeaufnahmen unnötig offen.

Gegenprobe: Nr. 18 [Rockall](https://en.wikipedia.org/wiki/Rockall) liegt weit vom Festland und fehlt in der groben Landmaske. Kein Abstand zur groben Linie allein schützt diese Insel. Auch 11, 12 und 17 liegen in Kartenlücken. Nr. 10 ist die [Messposition Ekofisk ENLE](https://mesonet.agron.iastate.edu/sites/site.php?network=NO__ASOS&station=ENLE), kein Beleg für einen Ort an Land.

## Reproduktion

Natural Earth 1:10 Mio., Abruf 22.12.2026. ZIP-SHA-256 für [Land](https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip) `e547d749445eaa0964aba76738090ec88f5e63c4585122170f98c67a7ea922dc` und [Seen](https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_lakes.zip) `0803a06f9c3cb4671d89b68c48b142aad9366ba40f665245e12a913fbc61722a`. Punkt (Länge, Breite) mit pyshp 3.2 und Shapely 2.2 intersects zuerst gegen Seen, dann Land, sonst Lücke. Unabhängige Flächenprobe, keine Ländergrenze oder App-Messung.

`python3 pruefe_meer.py` prüft die gespeicherten Erwartungen nach Fallnummer, keine Live-Ortssuche. Negativprobe: bei 17 ohneLand auf ohne oder bei 1 ausfall auf ohne ändern und die Kopie als Pfad übergeben. Beide müssen scheitern.

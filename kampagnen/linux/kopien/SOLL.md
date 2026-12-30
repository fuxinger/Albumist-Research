# Z711 / E30-173 · Mehrfach geladene Fotos und „Warst du hier?“

30.12.2026 · Sollwerte vor der Änderung (E30-51), ohne App-Code und ohne App-Ausgaben geschrieben. Erfundene Fälle, echte Städte. Kein Tor: Jede Abweichung der App wird ein Befund mit Test.

**Lesen:** Die Reisen sind vorgegeben (`reise`, leer = auf keiner Reise), das Zuhause liegt in `heimatland` fern aller Fotos. `ja` und `nein` sind die Antworten im Reisepass. `zeit` ist die Ortszeit der Aufnahme. `soll` gilt für alle Ansichten: `laender` mit erstem Besuch, gezeigter Fotozahl und Reisen, `staedte` je Reise, `gefragt` mit gezeigter Fotozahl.

**Aufnahme (Z711):** Gleiche Zeit samt Bruchteil, gleicher Ort, gleiche Art und gleiches Seitenverhältnis sind eine Aufnahme. Mehr als 5 gleiche auf einer vollen Sekunde zählen einzeln (Scans). Gezeigte Zahlen zählen immer jede Kopie.

**A · Kopien (K01–K22):** Land und Stadt zählen ab 3 Aufnahmen auf einer Reise (E30-90, E30-92 T1-F3), jede Reise für sich. Herausgenommene Fotos werden nicht gezeigt, sagen aber noch, ob es ein Besuch war; ist keins mehr da, verschwindet das Land (E30-168). Jedes andere Land mit mindestens einem Foto wird gefragt, das Heimatland nie (E30-173, E30-174).

**B · Antwort und Reise (K22–K30):** Nach „Ja“ zählen alle Fotos des Landes, auch die ohne Reise, für ersten Besuch, Tage und Fotozahl, egal ob die Reise davor oder danach liegt. Ohne Antwort und nach „Nein“ zählen Fotos ohne Reise nie, auch neben einer echten Reise. „Nein“ nimmt die Frage weg. Ein „Ja“ schafft weder Reise noch Stadt.

**Offen, je mit Empfehlung:**
1. *Stadt nach dem Herausnehmen:* E30-168 nennt nur Länder. Empfehlung: drei verbliebene Aufnahmen, wie in `../zaehlung/`. Kein Fall hängt daran.
2. *Alle Fotos eines Landes herausgenommen (K17):* E30-173 fragt ab einem Foto, E30-168 lässt das Land auch im Reisepass verschwinden. Empfehlung: nicht fragen.
3. *„Ja“ und eine Reise mit nur 1 oder 2 Aufnahmen dort (K28):* Empfehlung: Ihre Fotos zählen mit, und sie steht unter `reisen`, damit Fotozahl und Reisen zusammenpassen.
4. *Lose Fotos, die erst nach dem „Ja“ dazukommen:* Empfehlung: Sie zählen mit, das „Ja“ gilt dem Land. Die Dateien kennen keinen Zeitpunkt der Antwort.
5. *Ohne Antwort eine Reise mit 3 und eine mit 2 Aufnahmen im selben Land:* Empfehlung: Nur die erste zählt, mit ihren Fotos. Kein Fall hängt daran.
6. *„Gleiches“ Seitenverhältnis bei gerundeten Pixeln* (6000 × 4000 und 1600 × 1067): Empfehlung: ein Pixel Abweichung erlauben. K08 ist genau gleich.

`python3 pruefe.py` rechnet alle 30 Fälle mit `referenz.py` nach. `python3 pruefe.py --negativ` zählt jede Kopie als eigene Aufnahme und muss mit Fehler enden (8 Fälle weichen ab).

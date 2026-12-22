# Acht Lebensläufe · 1.608 synthetische Fotos

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/313860a4673890eb4225e93d9d46c3b2ad17d967/handoffs/claude-20261222-AUFGABEN-2-FUER-CHATGPT.md) · [Regeln](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/docs/DECISIONS.md) · 22.12.2026 · [Schema](../referenz-v1/library.schema.json)

Die Episoden beschreiben die erfundene Biografie, nicht zwingend einen Reisevorschlag. A ist das bestätigte Zuhause außer im Wohnmobil. Keine anfänglichen Nutzerantworten zu B bis E. Zeitangaben ab 01.01.2022, feste Testzone UTC. Bei offenen Fragen nur das ausdrücklich genannte Teilergebnis prüfen. Kein Rückschluss aus App-Code. Beide Blobfelder bezeichnen wie im [handgeschriebenen Beispiel](../referenz-v1/h5_z223_z228.py) die erzeugende Quelldatei. App-Pin bezeichnet nur die Regelfassung. Erzeugung mit python3 lebenslaeufe.py im leeren Zielordner.

| Eingabe | Festes Soll und Grundlage | Frage und Empfehlung |
|---|---|---|
| wohnmobil.json · 160 | Fünf achttägige Etappen B–C–D–E–B. Keine Routine nach E30-50. Keine bestätigte Heimat vorgeben. | Gibt es ohne festen Wohnsitz überhaupt eine Abreise? Nach E30-74 zuerst fragen. Bis zur Antwort einen zusammenhängenden Reiseentwurf statt fünf behaupteter Einzelreisen anbieten. |
| saison.json · 260 | 121 Kalendertage in B mit Arbeit, keine kurze Routine (E30-50). A vor und nach der Saison bleibt Zuhause. | Begründet Saisonarbeit eine zweite Wohnung? Nach E30-74 bestätigen lassen. Bei Bestätigung Alltag, sonst einen prüfbaren Aufenthalt zeigen. |
| schiff.json · 164 | Ein Urlaub B–See–C–See–B ohne Heimkehr (E30-69). Seetage 34, 35, 38 ohne Stadt oder Land. Keine eigene Reise je Hafen. | Gehören alle zwölf Seefotos hinein? Zeitlich eingeschlossene Fotos vorschlagen, ihnen kein Hafenland erfinden. |
| crew.json · 128 | Vier eintägige Aufenthalte je Ziel B und C mit Heimkehr. Bei normalen Zielbesuchen zwei Ortsalben, keine acht Einzelreisen (E30-50). | Sind dienstliche Stopps ohne Verlassen des Flughafens Ziele? E30-92 T1-F8 betrifft Umstiege. Ohne Flughafenbeleg keine automatische Transitannahme. |
| pendeln.json · 168 | Sieben Wochenenden mit je zwei Tagen in B, jeweils vier Tage zu Hause dokumentiert. Ein Ortsalbum, keine sieben Reisen (E30-50). | Unterdrückt Wochenendpendeln wie tägliches Pendeln die Rückfrage nach E30-91 R7? Nur bei belegter täglicher Routine automatisch unterdrücken. |
| austausch.json · 308 | Ein Jahr Abwesenheit ab Tag 31, Rückkehr Tag 396. Bei bestätigter Wohnphase B und Rückkehr nach A ersten Einzug vorschlagen (E30-77/83). | Ist das Jahr eine Reise oder Wohnzeit? Bei bestätigtem Wohnen keine durchgehende Urlaubsreise. Rückkehrdatum nicht aus letztem Foto in B ableiten. |
| winter.json · 268 | Zwei getrennte Winter in B mit langer Heimphase, keine Kurzroutine (E30-50, E30-91 R17). Als Urlaube bestätigt zwei Reisen (E30-53). | Wann zweite Wohnung? Beide Winter bis zur Antwort sichtbar lassen und gemeinsam korrigierbar machen. |
| scans.json · 152 | Ein Urlaub B an Tagen 22–27. 16 Scans am 22.12.2026 ohne Positionsangabe. P1-15 enthält keine Rekonstruktion historischer Aufnahmetage. | Wie lässt sich Scanzeit erkennen? Ohne Beleg weder eine zweite Reise noch rückwirkende Zuordnung zu B. Optionale Datumskorrektur anbieten. |

Prüfung: alle acht JSON-Dateien gegen Draft 2020-12 einschließlich Formatprüfung und eindeutiger Foto-IDs geprüft. Negativkontrolle mit unzulässigem kind abgewiesen. Keine App-Ausführung.

# E30-101 · 30 einzeln einsetzbare Fehler

22.12.2026 · [Regeln und Unterpunkte](https://github.com/fuxinger/albumist-ios/blob/4bb228f23dc83957234c5ac0bbdfb03aedfa0e54/docs/DECISIONS.md) · [Auftrag](https://github.com/fuxinger/Albumist-Research/blob/e94f6902b696abec3711b862f6c43dcbea7857db/handoffs/claude-20261222-AUFGABEN-3-FUER-CHATGPT.md). [Fallliste](fehlerliste-v1.json), keine Änderung am Programm.

Je Durchgang genau eine Regel verändern und dieselbe Eingabe mit und ohne Änderung prüfen. Erst wenn der unveränderte Durchgang „richtig“ liefert und die Änderung „falsch“ auslöst, ist der Fehler wirksam. Davon getrennt zählen, wie viele wirksame Fehler der Dauertest meldet. Bei abweichendem Ausgangszustand den Fall klären und aus dem Nenner nehmen.

„Minimal“ nennt den unterscheidenden Ausschnitt auf der Ebene der jeweiligen Regel. Vorgegebene Reisen, Antworten, Aufenthalte oder Albumzustände sind Eingaben. Keine Behauptung über die kleinste Zahl von Bildern, mit der die gesamte Analyse solche Zustände erzeugt. Wenn nicht anders angegeben, sind Bilder unabhängig, mit Ort und zulässig, Zuhause bestätigt, passende Optionen eingeschaltet und alle weiteren Voraussetzungen erfüllt. A und B stehen je Fall für verschiedene Orte oder Länder. Nr. 16 betrifft verschiedene Ziele, Nr. 20 dasselbe ferne Ziel. Nr. 26 prüft allein die Definition des Umstiegs.

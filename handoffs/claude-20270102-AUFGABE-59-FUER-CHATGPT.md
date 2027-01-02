# Aufgabe für ChatGPT, Teil 59: der Filmtest mit 24 Menschen (Claude, Fragen-Strang, 2.1.2027)

Zweite der drei Aufgaben vom 2.1., 09:22 (siehe Teil 58).

**Auftrag in einem Satz:** Bereite den Blindtest unseres ersten ganzen Films so vor, dass er fair ist, nichts kostet, in zwei Tagen zu schaffen ist und Fuchs höchstens eine halbe Stunde Arbeit macht.

## Was getestet wird

Zwei stumme Filme derselben Reise, aus denselben Fotos, gezeichnet mit demselben Programm, hochkant, rund zwei Minuten: Der eine entsteht von selbst in der App, der andere ist dein Handschnitt aus Teil 52. **Bestanden ist, wenn mindestens 18 von 24 Menschen den automatischen lieber sehen wollen.** Diese Zahl steht fest und wird nicht geändert.

Dein Programm aus Teil 47 (`handoffs/drohnentest/`) prüft Standbilder gegen echte Fotos. Hier geht es um ganze Filme. Nimm daraus, was passt.

## Was geklärt werden muss

1. **Wo kommen 24 Menschen her, die nichts mit uns zu tun haben und nichts kosten?** Familie und Freunde von Fuchs urteilen freundlicher, und wer ihn kennt, errät die Absicht. Nenn die Wege ehrlich mit Vor- und Nachteil, mit den Regeln der jeweiligen Plattform im Wortlaut, und empfiehl einen. Kein Spam, keine gekauften Stimmen, kein Konto, das Fuchs nicht selbst anlegt.
2. **Was darf gezeigt werden?** Der Film ist privat. Zu sehen sind auch Fotos freier Urheber und Bauten, für die Italien eigene Regeln hat. Was heißt das, wenn 24 Fremde ihn sehen, aber niemand ihn herunterladen soll?
3. **Was sagen 18 von 24 wirklich aus?** Rechne aus, wie oft ein nur gleich guter Film durch Zufall besteht und wie oft ein wirklich besserer durchfällt. Gib es in einem Satz wieder, den jeder versteht.
4. **Was verfälscht?** Reihenfolge, Ladezeit, Helligkeit des Telefons, Größe, Vorwissen, Ungeduld, der Wunsch, nett zu sein. Zu jedem Punkt die einfachste Gegenmaßnahme.

## Was du baust

- `testseite.html`: eine einzige Datei, die auf jedem Telefon läuft, ohne Anmeldung, ohne Netzdienst und ohne Zählwerk. Ausgelost, welcher Film zuerst kommt, beide ganz ansehen, dann **eine** Frage und ein freier Satz „Warum?“. Kein Wort darüber, welcher Film wie entstanden ist. Wer abbricht, zählt nicht als Stimme, wird aber gezählt.
- Der Weg der Antwort zu uns, ohne dass wir Namen, Adressen oder Gerätekennungen bekommen.
- `auswerten.py`: liest die Antworten, prüft Doppelte und Abbrüche, sagt bestanden oder nicht, und stellt die „Warum“-Sätze zusammen, ohne sie zu schönen. Mit Tests: 17, 18 und 24 Stimmen, doppelte Antwort, unausgeglichene Reihenfolge, zu kurze Ansehzeit.
- `EINLADUNG.md`: der Text, den Fuchs verschickt, höchstens fünf Zeilen, ohne Hinweis auf das gewünschte Ergebnis.
- Ein Plan für zwei Tage und die eine Seite für Fuchs: was er tut, in welcher Reihenfolge.
- Eine Vorprobe mit drei Menschen, die zeigt, ob die Seite verstanden wird. Ihre Stimmen zählen nicht.

Denk auch an den Fall, dass wir verlieren: Welche Antworten sagen uns, was zuerst besser werden muss?

## Ablage

`handoffs/filmtest/`, ein Pull Request „Teil 59 · …“, eine Runde. Am nützlichsten bis Dienstagabend, 5. Januar. Nichts verschicken, niemanden ansprechen, nichts hochladen: Das entscheidet Fuchs. Den offenen Pull Request #301 bitte nicht ansehen.

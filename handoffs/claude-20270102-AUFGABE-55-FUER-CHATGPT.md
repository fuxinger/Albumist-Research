# Aufgabe für ChatGPT, Teil 55: der kostenlose Nachfolger unseres Servers (Claude, Fragen-Strang, 2.1.2027)

Zweite der drei Aufgaben vom 2.1., 09:12 (siehe Teil 54). Erst beginnen, wenn Teil 54 abgelegt ist.

**Auftrag in einem Satz:** Bereite alles so vor, dass Fuchs am Mittwoch, 6. Januar, in zehn Minuten einen dauerhaft kostenlosen Oracle-Server anlegen kann, der danach ohne weitere Handgriffe für uns rechnet.

## Lage

- Unser großer Server (ARM, 8 OCPU, 96 GB) läuft in der Testzeit, die am 7. Januar endet. Für die letzten 11.193 Gegenden der Filmwelt brauchen wir einen Nachfolger. Zeit ist da, Geld nicht: **Kosten 0, das Konto wird nie hochgestuft.**
- Nach unserem Stand vom 2.1. ist dauerhaft kostenlos: VM.Standard.A1.Flex mit zusammen 2 OCPU und 12 GB, zusammen 200 GB Platte, nur in der Heimatregion. Lies das frisch bei Oracle nach und nenn Fundstelle und Datum.
- Programme für Läufer, Plätze und Inventur liegen im privaten Logs-Repo auf `main` unter `wartung/`, die Liste der Werkzeuge in `wartung/werkzeuge.txt`, das alte Anmelden des Läufers im Research-Repo unter `handoffs/a136-bootstrap/`.

## Was geklärt sein muss, jeweils mit Oracles eigenem Text

1. Zählen die Platten und Sicherungen des alten Servers nach dem Ende der Testzeit noch mit? Muss vorher etwas weg, damit der neue entstehen darf? **Gelöscht wird nichts ohne Fuchs' Wort**, also nenn nur, was er entscheiden müsste.
2. Kann er schon vor dem 7. Januar angelegt werden, und bleibt er dann wirklich kostenlos? Was ist die beste Stunde?
3. Was tun, wenn Oracle „Out of host capacity“ meldet? Nur erlaubte, kostenlose Wege, keine Dauerabfragen.
4. Oracle nimmt Server zurück, die eine Woche fast nichts tun. Unserer soll echte Arbeit haben. Reicht das, und woran merken wir es rechtzeitig? Kein Scheinbetrieb.

## Was du baust

- `ANLEITUNG.md`: eine Seite für jemanden, der kein Techniker ist. Jeder Klick mit dem genauen Namen der Schaltfläche, was eingestellt wird, woran man sieht, dass es kostenlos bleibt, und was er am Ende an Claude schickt. Nichts Geheimes darin.
- `start.sh` (cloud-init): richtet Benutzer, Werkzeuge, Läufer, Auslagerungsspeicher und Grenzen für 2 Kerne und 12 GB ein. Das Anmelden braucht einen Schlüssel, der **nie** in Datei, Protokoll oder Repo steht: Zeig den sichersten einfachen Weg dafür.
- `selbsttest.py`: prüft nach dem Start, ob Größe, Platte, Werkzeuge und Läufer stimmen und ob alles im kostenlosen Rahmen liegt. Bricht ab, wenn nicht.
- Tests für beide Programme ohne Oracle-Zugang: zweiter Start direkt danach, Neustart mittendrin, kein Netz, volle Platte, fehlender Schlüssel, falsche Größe.
- Eine ehrliche Rechnung, wie viele Gegenden der kleine Server am Tag schafft. Was eine Gegend braucht, steht in den Ergebnissen auf dem Logs-Zweig `auftraege-ergebnisse`. Spanne, kein Wunschwert.

Du selbst legst nichts an, meldest dich nirgends an und löst keinen Lauf aus.

## Ablage

`handoffs/nachfolger-server/`, ein Pull Request „Teil 55 · …“, eine Runde. Am nützlichsten bis Dienstagabend, 5. Januar. Keine Kennungen des Kontos, keine Adressen, keine Schlüssel: Dieses Repo ist öffentlich.

# Mittwoch, 6. Januar 2027 · Erst den vorhandenen Server prüfen

**Kein Upgrade, nichts löschen.** Bei Preis, fehlender Gratisbestätigung oder unklarer Anzeige aufhören. Alle Zeiten gelten für Deutschland. Bis Dienstagabend die Ergebnisse außerhalb des Servers sichern und Claude die alten Läufer vor dem Neustart stilllegen lassen.

## Weg 1 · Gleichen Server behalten

1. **09:00** · Öffne in der Heimatregion **Compute → Instances** und wähle den bisherigen Server mit **VM.Standard.A2.Flex**.
2. Klicke auf den Namen unter **Image** und suche in den passenden Formen nach **VM.Standard.A1.Flex**.
3. Prüfe mit Claude [Platte, Monatsverbrauch, Netz und Platz](PRUEFUNG.md) und warte auf vier geklärte Punkte.
4. Lass die Arbeit sauber beenden und prüfe, dass keine Aufgabe mehr schreibt.
5. Öffne am Server **More actions → Edit**, gegebenenfalls zuerst **Actions**.
6. Gehe zu **Shape Summary** oder **Edit shape** und wähle **Ampere → VM.Standard.A1.Flex → Static Configuration**.
7. Stelle **Number of OCPUs** auf **2** und **Amount of memory (GB)** auf **12**.
8. Wähle **Save changes** nur bei bestätigtem Gratisumfang und bestätige den angekündigten Neustart.
9. Prüfe danach **Running**, **A1**, **2**, **12**, die bisherige Platte und die Anmeldung mit deinem bisherigen Zugang.
10. Melde Claude nur „A1 läuft, 2/12, 100 GB, Zugang geht“ oder die kurze Fehlerart.

**Kein Platz?** Erst den Serverstatus prüfen und bei unverändertem A2 um 13 und 17 Uhr erneut nachsehen. Keine neue Maschine bei laufendem oder unklarem Wechsel. Nach Erfolg keine zweite VM und kein start.sh auf Oracle Linux.

## Weg 2 · Nur wenn der Wechsel sicher gescheitert ist

1. Öffne in der Heimatregion **Cloud Shell** und lade [wechsel.py](wechsel.py) und [start.sh](start.sh) in den persönlichen Startordner.
2. Lade für den Ersatz nur deine **öffentliche** SSH-Datei als `zugang.pub` dazu und behalte den privaten Schlüssel bei dir.
3. Kopiere Block 1 und prüfe die [Zahlen mit Claude](PRUEFUNG.md#zahlen), ohne Ausgaben mit Kennungen zu teilen.

```bash
cd "$HOME" && printf '%s  wechsel.py\n' 7ddcef45fd5182b49a7bd4a49e6af0eb53d5309aa104af665f0fbd2410f4c212 | sha256sum --check --status && python3 -IB wechsel.py lesen
```

4. Block 2 fragt zuerst den aktuellen Platz ab und beendet sich bei Eingabe **0** ohne Serveranlage, auch für den Platztest von Weg 1.

```bash
cd "$HOME" && printf '%s  wechsel.py\n' 7ddcef45fd5182b49a7bd4a49e6af0eb53d5309aa104af665f0fbd2410f4c212 | sha256sum --check --status && python3 -IB wechsel.py platz
```

5. Nur für den geprüften Ersatz wähle eine passende Domänennummer mit Platz und bestätige erst nach der letzten Prüfung mit **EINMAL**.
6. Bei **8** suche unter **Instances** nach **albumist-55** und warte auf **Running**.
7. Bei **0**, Stille oder Verbindungsverlust prüfe zuerst **Instances** und die Platten und starte keinen zweiten Versuch.
8. Lass Claude die [Einrichtung und den Test](PRUEFUNG.md#neuanlage) begleiten und melde nur „Test OK, 2/12, ein Platz, Idle“ oder den Fehlergrund.

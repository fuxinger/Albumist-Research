# Sonnenhöhe und Licht für 30 Zeitpunkte

[Auftrag](https://github.com/fuxinger/Albumist-Research/blob/3bb3a5cd0367c927cc6aff12e2d1e732a8754eb3/handoffs/claude-20261228-AUFGABEN-6-FUER-CHATGPT.md) · alle Abrufe am 28.12.2026.

**Vertrag für den Vergleich** in [daten.json](daten.json). Erst Höhe, dann Azimut in Grad. Sonnenmitte, geometrischer Horizont ohne Refraktion, 0 m Beobachterhöhe, keine Geländeabschattung. Azimut ab geografisch Nord über Ost im Uhrzeigersinn, Länge positiv nach Osten. Die Ortsnamen bezeichnen bewusst gerundete Testpunkte, keine Beobachtungsstationen. Lokale ISO-Zeit mit explizitem Versatz und [IANA-Zone](https://www.iana.org/time-zones), dann einmal in UTC umrechnen.

[NOAA-Rechenweg](https://gml.noaa.gov/grad/solcalc/calcdetails.html) nach der [Tagestabelle](https://gml.noaa.gov/grad/solcalc/NOAA_Solar_Calculations_day.xls), 286208 Byte, SHA-256 `1def11406d4548aba852aa303d9c9ac35f0896f55eeaeb6cc9b7bef4a1b90a99`. Eigene Berechnung aus julianischem Datum, scheinbarer ekliptikaler Länge, Deklination, Zeitgleichung und Stundenwinkel. Azimut über atan2 für eindeutige Quadranten. Maßgeblich ist die Elevation vor der atmosphärischen Korrektur. Erst das Ergebnis auf 0,1° runden.

[PyEphem 4.2.1](https://pypi.org/project/ephem/4.2.1/) rechnet unabhängig über [XEphem/libastro](https://rhodesmill.org/pyephem/), [Druck null](https://rhodesmill.org/pyephem/quick.html), topozentrisch. Maximaler Betrag der Differenz vor Rundung der Sollwerte 0,00793° in Höhe und 0,01496° im Azimut. Der kleinste Winkelabstand zählt über Nord hinweg. Modellvergleich, keine empirische Genauigkeitsgarantie. Beide können nach Rundung in benachbarte Zehntel fallen.

- Tromsø und Longyearbyen decken Polartag und Polarnacht ab. Berlin prüft die übersprungene Stunde und die doppelte Herbstzeit, New York die US-Umstellung.
- Am Nullmeridian auf dem Äquator wechselt das Vorzeichen morgens und abends. Keine Aussage über die Sichtbarkeit des oberen Sonnenrandes.
- Apia und Pago Pago bezeichnen denselben UTC-Moment an verschiedenen Kalendertagen. Kiritimati wechselt nach UTC ins Vorjahr. Kathmandu und Chatham prüfen Viertelstunden. Sydney enthält beide Jahreszeiten.

`python3 pruefe.py` reproduziert alle NOAA-Werte offline mit Python ab 3.10 und installierten Zeitzonendaten. `python3 pruefe.py --live` berechnet mit installiertem ephem 4.2.1 auch die gespeicherten Kontrollwerte erneut lokal. Beide grün, Toleranz je Komponente 0,1°. `python3 pruefe.py --negativ` ändert den ersten Azimut um 1° und scheitert.

Keine fremden Tabellen, Bibliotheken oder Beobachtungsdaten im Paket. Die selbst berechneten Zahlen sind als Testwerte für eine Kauf-App vorgesehen. Für eine getrennte Auslieferung von PyEphem gilt [MIT](https://github.com/brandon-rhodes/pyephem/blob/master/LICENSE) „Permission is hereby granted, free of charge“. Copyright- und Erlaubnistext mitliefern.

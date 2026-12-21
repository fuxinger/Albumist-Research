# N1 · Darf der geteilte Reisefilm Apple-Karten enthalten?

[Auftrag 1](https://github.com/fuxinger/Albumist-Research/blob/9b8b7dda9312314acbe3a0cba3f4149563ccbd9c/handoffs/claude-20261218-OFFEN-FUER-CHATGPT.md) · Quellen abgerufen am 21.12.2026 · Entscheidung offen.

**Nein für den vorgesehenen Standardexport.** Für eine dauerhaft gespeicherte und außerhalb der App teilbare Videodatei konnte ich keine ausdrückliche Erlaubnis belegen. Das gilt für die gezeichnete Apple-Karte, Satellitenbilder und Hybridbilder, auch als einzelnes Standbild aus MKMapSnapshotter. Die Vertragsauslegung ist eine konservative Produktentscheidung. Apple nennt diesen konkreten Filmexport in den geprüften Regeln nicht ausdrücklich.

## Maßgebliche Stellen

- [Apple Developer Program License Agreement, Attachment 6, §§ 1.1–1.2 und 2.1–2.5, S. 78–79](https://developer.apple.com/support/downloads/terms/apple-developer-program/Apple-Developer-Program-License-Agreement-English.pdf#page=78). § 2.3 beginnt mit „Except to the extent expressly permitted herein“ und beschränkt Kopieren, Bearbeiten, Veröffentlichen und öffentliche Wiedergabe. § 2.5 erlaubt die erforderliche Speicherung nur „on a temporary and limited basis“ mit anschließender Löschung, sofern Apple keine ausdrückliche schriftliche Ausnahme erteilt. Schon das dauerhafte Einbetten in die Datei ist problematisch, auch wenn der Nutzer sie zunächst privat behält.
- [Apple Maps Terms of Use, § 1.3 (ii), (iii), (vi), Stand 24.07.2024](https://www.apple.com/legal/internet-services/maps/terms-en.html) untersagen ergänzend u. a. „create derivative works, copy, or modify any portion of the Service“. Für den Entwickler ist insbesondere der im Konto akzeptierte Vertrag zu prüfen. Der öffentliche Text belegt keine individuelle Sondervereinbarung.
- [MKMapSnapshotter](https://developer.apple.com/documentation/mapkit/mkmapsnapshotter) beschreibt die technische Aufnahme von Kartenkacheln und Bildern sowie eigene Overlays. [Maps Web Snapshots](https://developer.apple.com/maps/web/) nennt Bild-URLs etwa in Webseiten und E-Mails. Daraus folgt keine allgemeine Erlaubnis, Bilder in Videos zu kodieren und weiterzuverbreiten.

## Konsequenz für A108

1. In der App MapKit zweckgebunden anzeigen. Nach § 2.1 Copyright, Marken, Logos, Rechtehinweise, Dokumente und Links von Apple und Partnern weder entfernen noch verdecken oder verändern. Auch bei Hochformat, Zoom und eingeblendeten Titeln kontrollieren. § 2.4 für Apple-Kartendaten beachten. Eine dauerhaft vorgerenderte interne Filmdatei erfordert dieselbe Speicherprüfung.
2. Beim Export die Kartenebene vor dem Rendern auslassen, einschließlich Vorschau, Titelbild und Übergangsframes. Test mit Hoch- und Querformat, Standard- und Satellitenkarte sowie abgebrochenem Export. Temporäre Kartendaten anschließend löschen. Logo oder Abspann allein reichen nicht.
3. Für eine Ausnahme schriftlich Export, Speicherung, öffentliche Weitergabe durch Nutzer, Drittanbieter-Satellitenbilder, Bearbeitung und konkrete Platzierung der Hinweise klären. Bis dahin nur eigene Routen aus unabhängig erhobenen Daten auf selbst erstelltem oder für Video lizenziertem Hintergrund verwenden.

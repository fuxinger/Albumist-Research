# A144-LEKTORAT/r2 – Lektorat der App-Texte

Grundlage ist [App-main @4c2edb0b](https://github.com/fuxinger/albumist-ios/tree/4c2edb0b). Alle drei Katalog-Blobs entsprechen dem Stand aus [PR #35](https://github.com/fuxinger/Albumist-Research/pull/35). Die [JSON-Tabelle](chatgpt-20261217-A144-LEKTORAT-r2.json) ergänzt diese Lieferung um neue Vorschläge und die noch fehlenden englischen Fassungen. Die vier Prioritätsbereiche und die Paketbeispiele stehen in #35.

## Maßstab

Schaltflächen benennen die Handlung. Zustände nennen, worauf Albumist wartet und wann es weitergeht. Lange Texte trennen Auswirkung und nächsten Schritt. „Zugriff“ und „access“ bezeichnen die Berechtigung, „Teilen“ und „share“ das Teilen von Inhalten. Apple verwendet außerdem „Fotos“, „Mediathek“ und „Album“ bzw. „Photos“, „photo library“ und „album“. Abruf 16.12.2026. [Apple, Deutsch](https://support.apple.com/de-de/guide/iphone/iphc259d0ac7/ios) · [Apple, Englisch](https://support.apple.com/guide/iphone/get-started-with-photos-iphc259d0ac7/27/ios/27)

## Glossar

| Sache | Deutsch | Englisch | Auffällige Abweichung |
|---|---|---|---|
| Reise | Reise | trip | „Aus deinen Fotos werden Reisen“ klingt nach Umwandlung. |
| Album | Album | album | „Albumists Fotos“ meint die Fotos, die Albumist hinzugefügt hat. |
| Film | Film, Reisefilm als Funktionsname | movie, trip movie | Korrigiert r1. `LaunchTextsTests` legt „movie“ für Englisch zugrunde. |
| Atlas | Reise-Atlas | Travel Atlas | „Atlas öffnen“ ist die verkürzte Beschriftung desselben Ziels. |
| Pass | Reisepass | travel passport | Benennung für den Entwurf gemäß r1, im Design abzugleichen. |
| Ort | Ort, Aufnahmeort bei Fotodaten | place, photo location bei Fotodaten | „Fotos mit Ort“ benennt die Herkunft der Ortsangabe nicht. |
| Stadt | Stadt | city | „Town names“ erscheint in der englischen Analysehilfe neben „cities“ in den Einstellungen. |
| Land | Land | country | „Länder und Orte“ ist nur passend, wenn die Ansicht wirklich beide umfasst. |
| Mediathek | Mediathek | photo library | „Beispiel-Mediathek“ klingt wie eine zweite Mediathek. |
| Vorschlag | Vorschlag | suggestion | „Open suggestions“ kann als Aktion gelesen werden, wenn es als Status gemeint ist. |
| Plan | Plan | plan | „Creating plan“ ist ein verkürzter englischer Status. |
| Rückgängig | Rückgängig machen | Undo | Die unterbrochene Aktion bekommt eine einheitliche Meldung. |

[LaunchTextsTests](https://github.com/fuxinger/albumist-ios/blob/4c2edb0b/Tests/AlbumistCoreTests/LaunchTextsTests.swift) · [PromiseWordingTests](https://github.com/fuxinger/albumist-ios/blob/4c2edb0b/Tests/AlbumistCoreTests/PromiseWordingTests.swift) · [PRIVACY.md](https://github.com/fuxinger/albumist-ios/blob/4c2edb0b/docs/PRIVACY.md)

## Prüfung und Umfang

- Hauptkatalog: 1.223 Schlüssel, davon 1.093 direkte Texte, 81 mit Einsetzungen und 49 mit direkter Pluralstruktur. r2 enthält 105 Hauptschlüssel, darunter 24 englische Nachträge aus #35. 12 weitere Schlüssel haben ausschließlich Vorschläge in r1. Für 1092 geprüfte Schlüssel gibt es keinen Änderungsvorschlag. 14 Schlüssel sind ausgenommen: acht Texte zur Foto-Geschichte und sechs zu laufenden Paketen oder ihrer Anzeige.
- Rechteabfrage: ein Vorschlag, zwei App-Namen unverändert. Kurzbefehle: drei Gruppen mit insgesamt neun Sprechvarianten pro Sprache. 6 einzelne Sprachfassungen geändert und 12 unverändert.
- Die Tabelle enthält ausschließlich Änderungen. Bei Pluralen nennt `varianten` den Pfad zur Singular- und Pluralform. Das umgebende Format bleibt erhalten. Bei Siri zählt der Index ab null. Der deutsche Text der Rechteabfrage stammt aus [App/project.yml](https://github.com/fuxinger/albumist-ios/blob/4c2edb0b/App/project.yml).
- Platzhalter, Reihenfolge, Pluralzweige und Zeilenumbrüche wurden in 238 Sprachfassungen und Varianten statisch gegen die Kataloge geprüft. Längere Filterbeschriftungen sind in der Tabelle markiert. Der historische Simulator-Screenshot war laut Auftrag nicht lesbar. Die Darstellung auf 375 Punkten bei größter Schrift und die Siri-Erkennung brauchen die Prüfung bei der Übernahme. Kein Sprachprüfer eingesetzt.
- Mit „Versprechen“ gekennzeichnete Texte brauchen beim Einbau den Abgleich von Doku, Tests und UI. Enthalten sind Vorschläge als Markdown und JSON. Gegenprüfung und Übernahme stehen bei Claude.

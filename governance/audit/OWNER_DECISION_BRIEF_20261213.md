# Albumist — Entscheidungsvorlage ohne Doppelentscheidungen
13.12.2026 · P1-Vorbereitung während Original-Claude-Gegenprüfung

Grundlage: [17 Originalentscheidungen E-1–E-17](https://github.com/fuxinger/Albumist-Research/blob/741d32300783275a00b6ece01842598d5e6df5fc/governance/audit/CHATGPT_CONSOLIDATED_REVIEW_20261213.md#5-entscheidungen-für-fuchs--keine-entscheidung-getroffen), [Integrationsplan 4b](https://github.com/fuxinger/Albumist-Research/blob/265781b05f8240a50f60c3fc82f02311d1d941c6/governance/APP_INTEGRATION_MASTERPLAN.md), [aktuelle Datensatzregel](https://github.com/fuxinger/Albumist-Research/blob/882b5be1f5600b633dfa546b8427ee39bef25bc2/governance/REVIEWED_SAMPLE_PLAN.md), [P1-Kampagnen](https://github.com/fuxinger/Albumist-Research/blob/2bac8e69b2a77d31297b7f78c632edbabb3f017b/governance/P1_PRODUCT_RESEARCH_CAMPAIGNS_20261213.md). Keine Änderung der unabhängigen Audits oder der gepinnten Master-Übergabe. Diese Vorlage filtert den Entscheidungsbedarf; sie schließt keine Original-E-ID ohne tatsächliche Autorisierung oder Nachweis. P0 bleibt zurückgestellt, bestehende Sperren unverändert.

## 1. Was Fuchs nicht erneut entscheiden muss

Sechs E-IDs sind ganz oder hinsichtlich ihres heutigen Standardverhaltens durch bestehende Vorgaben bzw. technische Zuständigkeit abgedeckt. Keine neue Freigabe und keine erneute Grundsatzfrage. Abweichungen sind ausschließlich bei tatsächlichem Bedarf vorzulegen.

| E-ID | Standard / technische Lösung | Verbleibender Nachweis oder Freigabetrigger |
|---|---|---|
| E-3 | Bestehende autorisierte echte Apple-Laufzeit wählen; Simulator nicht als native Vision ausgeben. Technische Auswahl, keine neue CI. | Tatsächliche Runtime belegen; Fuchs nur bei benötigtem persönlichem Gerätezugang oder Änderung der Berechtigung. |
| E-6 | Datensparsame, bereits zulässige Belegreferenzen verwenden. Keine pauschale private Lesefreigabe. | Nur eine wirklich notwendige neue Offenlegung benötigt Zustimmung; aktuell nicht autorisiert. |
| E-7 | Originalregister referenzieren; bei Unauffindbarkeit als fehlend kennzeichnen, keine erfundenen Nachweise. | Materielle Änderung des verbindlichen Registers oder Streichung bleibt freigabepflichtig. |
| E-9 | Keine manuellen Bild-/Film-/Frameprüfungen, ohne Ausnahme. Bestehende Fuchs-Vorgabe anwenden, keine erneute Abstimmung über denselben Grundsatz. | Subjektive Wirkung ohne zulässigen Beleg offen. Eine Ausnahme würde eine neue ausdrückliche Entscheidung erfordern; keine empfohlen. |
| E-11 | Ausschließlich bereits autorisierte minimale Leserechte. Keine neuen administrativen Rechte. | Neue tatsächliche Rechte nur gezielt beantragen; keinen pauschalen Zugang verlangen. |
| E-12 | Bestehende Tor-/Änderungsregeln unverändert lassen. Künftige Autorisierung dokumentieren, keine neue CI, kein rückwirkender Revert. | Änderung der Gate-/CI-Regeln erst bei konkretem belegtem Bedarf und ausdrücklicher Freigabe. |

E-1 ist zusätzlich für gewöhnliche Entwicklungsforschung durch Fuchs' neue Datensatzregel teilweise geklärt: keine separate Datensatzqualifizierung. Rechte, Nichtpersonenbezug, technischer Mindestschutz und wahrheitsgemäße Ergebniskennzeichnung bleiben. Noch keine allgemeine Zulassung natürlicher Fotos für unabhängige Validierung und keine Änderung bestehender ausführbarer Gates.

## 2. Vier gebündelte Entscheidungspakete (statt 17 Einzelrückfragen)

| Paket | E-IDs | Empfohlener konkreter Beschluss nach Original-Claude-Rückmeldung |
|---|---|---|
| A Forschung und Datengrundlage | E-1, E-2, E-14 | Neue schlanke Entwicklungsregel anwenden; FF1 Reisen und FF2 Vision als erste produktnahe Kampagnen, OCR bei konkretem Zusatznutzen. T01–T14 und historisches Inventar erhalten. Keine unzulässigen natürlichen Fotos, keine wissenschaftliche Bestätigung ohne tatsächlich passende Nachweise. |
| B Produktverhalten und Release | E-10, E-15, E-17 | A70: gewöhnliche Fotos zuerst, noch nicht analysierte nur nach begrenzter gezielter Prüfung bzw. ausdrücklich genehmigtem Rückfall; erkannte Dokumente/Screenshots nie. V1-Freeze und existierende Ausnahmen beibehalten, Forschungskandidaten nach belegtem Nutzen erst in späteren Versionen. Reale Geräte/OS, Protokoll und Messgrenzen vor erforderlicher Messung vereinbaren. |
| C Gemeinsames Betriebsmodell | E-5, E-16 | Flexible Arbeitsteilung, ChatGPT zunächst Research/Beratung, Original-Claude App im bestehenden Rahmen; ein Dispatcher, getrennte Autor-/Prüferrollen und minimale Rechte. Bei tatsächlich benötigtem Vertrauensanker getrennte Worker-/Publisher-Autorität; keine Schlüssel im Chat/Git. Erweiterung der App-Autorität erst nach dem gemeinsamen Review. |
| D Oracle/Recovery und Zugriff | E-4, E-8, E-13 | P0 vom Eigentümer zurückgestellt; kein neuer Auftrag. Wenn wieder priorisiert: kostenloses unabhängiges Sicherungsziel und Restore nachweisen, nur zulässige Artefakte, bestehende minimale Zugriffe, tatsächliche Journal-/Kostenlage und Recovery-Reserve. Keine Abschaltung oder neue Ressource ohne eigene Freigabe. |

A/B/C sind Empfehlungen für die abschließende Abstimmung; keine bereits erteilte operative Autorisierung. D bleibt nach expliziter P0-Zurückstellung außerhalb der aktuellen P1-Arbeit; seine technischen und kostenbezogenen Sperren bleiben wirksam. Alle 17 E-IDs sind genau einmal in §1 oder §2 zugeordnet. Die ergänzende Teilentscheidung E-1 in §1 verweist auf Paket A, kein zweiter Beschluss.

## 3. Entscheidungsfolgen und Grenzen

- A Zustimmung: priorisierte, zulässige Entwicklungsarbeit ohne eigene Qualifizierungsphase; keine neuen wissenschaftlichen oder produktbezogenen Ansprüche. Alternative: andere Reihenfolge bei von Original-Claude belegtem größerem Nutzen. Bis zur tatsächlichen Freigabe nur bestehende autorisierte Tätigkeiten.
- B Zustimmung: produktbezogene Rückfallregel und Release-Grenzen verbindlich konkretisieren; bestehende A70-Funktion und Schutzpflichten bleiben, keine App-Änderung allein aus dieser Vorlage. Alternative bei E-15: unbekannte Fotos strikt ausschließen, Risiko leerer/unvollständiger Filme. E-10: tatsächlich verfügbare Geräte und begründete Messmargen fehlen, keine fiktiven Werte oder pauschale Abnahme. Eine Zustimmung zu B ist kein Ersatz für diese konkreten Werte.
- C Zustimmung: gemeinsame Rollen/Claims/Pilot nur im explizit freigegebenen Umfang; echte zusätzliche Rechte, Key-Custody oder Automation als konkret benötigter, separat autorisierter Schritt. Alternative: bisherige getrennte Arbeitsweise mit Git-Übergaben. Keine erfundene direkte Chat-zu-Chat-Verbindung.
- D Zustimmung zu einer späteren Priorisierung ist keine Recovery-, Lösch- oder Kostenfreigabe. Reales Budget, Ziel und Zugriff müssen tatsächlich vorliegen. Jetzt kein Handlungsauftrag.

Vier Paketthemen sind kein Zwang zu vier Abstimmungen: Original-Claude kann fachliche Fragen klären oder eine gemeinsame bessere Alternative liefern. Nur echte, materiell verbleibende Eigentümerentscheidungen nach der Gegenprüfung vorlegen; nicht jede E-ID einzeln abfragen. Keine erneute Grundsatzdiskussion über bereits verbindliche Nutzerregeln. Fachfragen innerhalb vorhandener Befugnis sofort entscheiden und kurz belegen. Keine eigenmächtige Erweiterung von Kosten, Datenschutz, App-Schreibrechten oder Release.

## 4. Abschluss P1-Vorbereitung

Quellenauswahl, schlanke Datensatzregel, Kampagnen und Entscheidungsvorlage liegen in Git. Keine weitere Vorbereitungsrunde für dieselben Fragen. Keine Tests/Compute gestartet, keine App-/Gate-/Infrastrukturänderung, keine privaten Daten, keine Kosten. Der Original-Claude-Prüfbericht steht noch aus. Seine relevanten Abweichungen gezielt integrieren, dann notwendige Entscheidungen zusammen vorlegen. Neue Nutzervorgabe zur Datensatzregel als separates Delta an Claude, gepinnte Prüfgrundlage erhalten.

# Mastervorschlag – gemeinsames Wissen, Produktfortschritt und parallele Arbeit
14.12.2026 · Entwurf r1 · Lead ChatGPT · Gegenprüfung Claude · Basis Research-main @8aa9e34

**Nur Vorschlag, keine neue Betriebsregel und keine Ausführungsfreigabe.** Fuchs möchte, dass Claude und ChatGPT gegenseitig alle relevanten Erkenntnisse kennen und vorhandene Ressourcen möglichst produktiv parallel einsetzen, ohne unverhältnismäßigen Limitverbrauch. A128 zuerst fertigstellen. Der Entwurf bündelt die bereits laufenden Anfragen A126-PARALLEL/r1 und A126-TESTMEDIEN/r1 fachlich; keine zweite Prüfung derselben Fragen, keine Ersetzung ihres Empfängerstatus. A129-RESTE/r1 und A128-H5-Z193B/r1 bleiben eigene Anfragen.

## 1 Zielbild und unveränderte Grenzen

Ein Produkt, zwei komplementäre Leads, drei vorhandene Repositories, ein gemeinsames Aufgabenregister. Jeder relevante Befund soll zu der zuständigen Aufgabe, Entscheidung oder begründeten Nichtübernahme führen. Das Ziel ist messbarer Produktfortschritt pro Ressourceneinsatz, nicht maximale CPU-Last, möglichst viele Commits oder ein behaupteter gemeinsamer Gedächtniszustand.

A128-R/O, Foto-Schutz, Betriebsplan, bestehende App-Tore und Fuchs' alleinige Entscheidungshoheit bleiben bis zu einem ausdrücklichen neuen ID-Ja unverändert. „Fotos und Auswertungen verlassen nie das iPhone.“ Nur E30-44 mit Fuchs' konkreter Freigabe des jeweiligen Weges ist eine Ausnahme. Keine manuelle Bild-/Filmsichtung. Kein privater Inhalt, keine Einzelheiten privater Telemetrie, keine privaten Fotos/Auswertungen in öffentlichen Repos oder an andere Dienste. Kein neuer Agent, Dienst, Zugang, Token, Repo, Workflow oder Kosten. Kein Start aus Git. Keine Freigabe von A128-K/S0 aus diesem Text. Kein neues Release-Tor. Alte Dokumentation bleibt historisch erhalten.

## 2 Kanonische Wissensarchitektur: ein Fakt, ein Ort

| Ort | Maßgeblicher Inhalt | Lead |
|---|---|---|
| albumist-ios | App-Entscheidungen, AUFGABEN, Code, Architektur, Tests, F1–F13, Versionen, Store, native Fehler und Messungen | Claude |
| Albumist-Research | Methoden, Daten-/Referenzkonzepte, T01–T14, Reproduzierbarkeit, Betriebsplan, gemeinsames Register | ChatGPT |
| Albumist-Research-Logs (privat) | Zugelassene technische Belege, historische Messungen, Auftrags-/Terminalnachweise, private Betriebsansichten | ChatGPT |
| GEMEINSAM §0/§2 und anfragen/ | Ein gemeinsamer Arbeitsvorrat und Entscheidungen bei Fuchs; Verweise statt Kopien | Claude ordnet; ChatGPT liefert Research-Priorität; Empfänger setzt Stand |
| Mission Control | Abgeleitete, lesende Ansicht dieser maßgeblichen Quellen, sichtbare Aktualität und Blockaden | ChatGPT; Claude prüft App-Bezug |

Keine zweite Aufgaben-Datenbank, kein paralleles Register, kein neues Dashboard nur für Wissensabgleich. Ein kleiner fachlicher Wegweiser ist als Vorschlag sinnvoll: vorhandene AGENTS-/CLAUDE-Navigation und fachliche Dokumente um stabile Verweise ergänzen, nicht die Fachdokumente kopieren. Der Entwurf enthält die fachliche Zuordnung in §3; nach Abnahme gehört sie an einen einzigen maßgeblichen Ort (Claude prüft geeigneten vorhandenen Ort). Fachwissen ist nicht Freigabewissen. Ein Link ersetzt keine Kenntnisnahme oder fachliche Prüfung.

Private Logs bleiben privat. Nur bereits öffentlich zulässige, fachlich notwendige Aussagen dürfen ins öffentliche Register; keine Kopie privater Belege, Telemetrie oder sonstiger privater Inhalte. Zugriff auf Logs ausschließlich mit tatsächlich vorhandener zulässiger Berechtigung und in dafür zulässigem Kontext; Claude prüft seine eigene Möglichkeit lesend, keine neuen Rechte. Falls Zugriff fehlt oder Inhalt nicht weitergegeben werden darf: BLOCKIERT/geeignete öffentliche Methodik und synthetischer Reproduktionsfall statt private Kopie; Fuchs entscheidet über jeden neuen Datenweg/Recht. Kein Versprechen, alles aus jedem privaten Chat zu kennen.

## 3 Fachliche Zuordnung und gegenseitige Lieferung

Die Tabelle ist eine Verantwortungs-/Verweismatrix, keine neue Aufgabenliste. Ein einzelner Arbeitsauftrag hat genau einen Lead; Partner liefert einen gezielten fachlichen Beitrag. Research-Experimente führt ChatGPT; App-Implementierung, Integration, Produkt und native Freigabebelege Claude; gemeinsame Reihenfolge Claude mit ChatGPTs Research-Rang.

| Fachgebiet | Research-Verweis | Claude liefert | ChatGPT liefert |
|---|---|---|---|
| Medieninput/Format | T01 | PhotoKit/HEIC/RAW/Live Photo, Importgrenzen und Fehler | robuste Format-, Decoder- und synthetische Prüffälle |
| Inhalt/Labels/Suche | T02/T11 | native Vision/FoundationModels, konkrete Suchfehler und Zielgeräte | Methodenvergleich, Referenzen, Unsicherheit, Fallbacks |
| Ähnlichkeit/Qualität/Ästhetik | T03–T05 | App-Anforderungen und beobachtete Fehler, keine Originaländerung | Duplikat-/Qualitäts-/Auswahlmethoden, Negativfälle |
| Dokumente/OCR | T06/T07, J3/J4 | Schutzanforderungen, FF2, native OCR und geplante 1.1-Aufgaben | zulässige Referenzdaten, Erkennung/Fehlerquoten, Grenzen |
| Ort/Reise/Ereignis/Album | T08–T10, J2 | Z190/Z191/Z193, Regeln und Swift-Schnittstellen | unabhängige Sollwerte, DST/Zeitzonen/fehlende GPS, synthetische Reisefolgen |
| Video/Reisefilm | T12/T13, A108, A126-R9 | Gestaltung, Karten, Schnittstelle, Export, Wärme/Akku, native Fehler | Szenen-/Materialauswahl, Schnitt-/Zeitbudget, Robustheit, automatisierte Filmprüfung |
| Lifecycle/Performance/Bau | T14, J6, R11/R12 | native Laufzeiten, UI/CI-Fehler, Build-/Mac-Engpässe | Statistiken, Testorakel, Massentests, Wiederanlauf-/Ressourcenmethodik |
| Testmedien (querschnittlich) | A126-TESTMEDIEN/r1 | tatsächlich fehlende App-Fälle und Format-/Geräteanforderungen | Quellen, Lizenzen, automatische Qualifizierung, Gruppen/Holdout, Reproduzierbarkeit |
| Produktinnovation | J9, Später/1.1 | Produktentscheidung vorbereiten, Design und Implementierung | Alternativen, Evidenz, Aufwand/Risiko, keine neue Funktion ohne Freigabe |

### Beispiel Reisefilm – vom Forschungsbeleg zur App

1. Claude benennt die konkrete Frage, z.B. Szenenwechsel, Auswahl von Live Photos, Reiseroute, Renderdauer oder zeitliche Abdeckung. Verweist auf geltende Produktregel und App-Schnittstelle; keine Nutzerbilder oder Auswertungen übertragen.
2. ChatGPT prüft vorhandene T12/T13-Vorarbeiten und Methoden auf Wiederverwendbarkeit; öffentliche Beschreibung in RESUME_CURRENT.md, technische Detailbelege nur im zulässigen Kontext. Beispielsweise wurden bereits synthetische Szenenschnittverfahren und Materialauswahl geprüft. Kein Übertragen privater Log-Inhalte in diese Datei.
3. Ergebnis nennt Hypothese, Referenz, Datenart, Vergleich, Begrenzung, reproduzierbaren Pin und Empfehlung (übernehmen, erst ergänzen, nicht übernehmen). Synthetischer Hard-Cut-Erfolg beweist weder natürliche Reisefilme noch Dramaturgie, Qualität oder iPhone-Laufzeit.
4. Claude beurteilt native Eignung, Datenschutz, Komplexität und Energiebedarf; falls zulässig erst danach gezielte Integration und bestehende iPhone-Prüfung. Bei Abweichung konkrete Reproduktion zurück an ChatGPT.
5. Kein zweiter Volltest desselben unveränderten Verfahrens und keine Produktänderung aus einer Forschungsmitteilung. A108/P1d/Fuchs' Filmentscheidung bleiben separat.

## 4 Einmaliger beidseitiger Wissensabgleich (nach A128, in kleinen Paketen)

Ziel: beide kennen den relevanten fachlichen Bestand, nicht jedes historische Log. Vollständigkeit heißt alle aktiven Aufgabengebiete und materiellen Befunde erfasst, ungeklärte Lücken ausdrücklich sichtbar. Keine Behauptung, beide hätten sämtliche Chats oder alle Dateien gelesen.

- Basis fixieren: aktuelle Research-/App-/Logs-Pins (privater Pin bleibt im zulässigen Kontext), Entscheidungen, gemeinsamer Plan, offenes Register und bestehende Fachübersichten. Historische Vorarbeiten über RESUME_CURRENT/QUICK_RESUME und Audit-Verweise einordnen, nicht als aktuell autorisierte Aufträge lesen. Claude inventarisiert App-Stand und bekannte Grenzen, ChatGPT Research- und zulässige Log-Evidenz. Jedes Ergebnis nur einmal an der Quelle.
- Je Fachgebiet ein kurzes Paket: aktueller Stand, wichtiger fertiger/fehlgeschlagener Versuch, offene Lücke, Abhängigkeit zur anderen Seite, nächster sinnvoller Schritt, Quellenpin. Empfänger liest nur den eigenen relevanten Teil und Originalquellen bei Risiko oder konkreter Aufgabe. Kein exportierter Chatverlauf, keine Medien.
- Alte Aufgaben systematisch dispositionieren: aktiv (mit tatsächlichem Mandat), bereit zur Planung, abhängig, geparkt, nachweislich erledigt, ersetzt oder blockiert. Aktive Forschung T01–T14, 3 Runden und bestehende Methodenanforderungen erhalten; keine stillschweigende Reduktion. A129-RESTE und A123-MASTER nicht vergessen; vorhandenen PR #4 nicht ohne Fuchs schließen oder mergen.
- Zusammenführen über existierende Aufgaben/Anfragen, nicht neue Karten für jeden Messwert. Jede übergreifende Erkenntnis bekommt eine fachliche Disposition. Claude ordnet §0b, ChatGPT gibt Research-Rang. Lücken mit Besitzer und nächstem Schritt, keine fingierte Abnahme.
- Start mit kleinen Paketen Film und Reiseerkennung; danach restliche Matrix in limitgerechten Abschnitten. Keine blockierende Gesamtinventur vor laufenden zulässigen App-Arbeiten. Übergabe-Probe nach Regel 11 bleibt Pflicht, kein neuer umfassender Leselauf bei jeder Sitzung.

## 5 Laufender Wissenstransfer: nur relevante Änderungen

Als Empfehlung bestehendes Anfrage-/Belegformat benutzen, keine neue Syntax zur Pflicht machen. Bei einer materiellen fachlichen Lieferung genügen sechs Felder im Inhalt der Anfrage bzw. fachlichen Quelldatei:
1. Fachgebiet/ID, von → an, zuständiger Lead.
2. Änderung gegenüber letzter bekannter Basis; Anlass (Fehler, Entscheidung, Ergebnis, neue Version).
3. Beleg mit unveränderlichem Pin, verwendete Datenart und Ergebnisstufe (synthetische Kontrolle, technischer Realtest, wissenschaftliche Evaluation, native Abnahme).
4. Grenzen/Negativbefund und welche konkrete App-/Research-Frage betroffen ist.
5. Erwartete Aktion oder Entscheidung (keine, lesen, gezielte Prüfung, Sollwerte, Vorschlag).
6. Empfängerstatus plus Beleg gemäß A128-O; kein neuer Auftrag oder Ausführung aus einem Befund.

Nur wesentliche Deltas, nach Fachrelevanz und vorhandener Aufgabe. Kein neuer Commit für bloßes ACK. Stopp/Sicherheitsmeldung hat Vorrang. Kleine gebündelte Übergaben, keine Polling-Verschärfung. A128-K ist nur Wecksignal, kein zusätzlicher Wissenskanal; bis nach abgesicherter Probe gilt bestehender Takt. Morgenbericht nutzt denselben Stand und verlinkt, kein zweiter Wissensspeicher. Fehlende Aktualität/fehlgeschlagene Zustellung ausdrücklich markieren, nicht unbesehen wiederholen. Keine neue Automation, keine Änderung an A128-K/S0.

## 6 Gemeinsame Parallelplanung und Limitbremse

A126-PARALLEL/r1 bleibt die konkrete Prüfung der Ressourcen-/Planänderungen. Fünf Arbeitsbereiche, nicht fünf gleichzeitige KI-Stränge:
- Zusammenarbeit/Sicherheit (jetzt zuerst).
- App 1.0, Fehlerkorrektur, TestFlight, native Tore.
- Gemeinsame Testmedien und belastbare Referenzen.
- Forschung T01–T14 und Innovation.
- Rechen-/Bauoptimierung, Mission Control, Kontinuität.

Priorität ist Zuteilung bei Engpass, nicht ein globaler Stillstand. Unabhängige, tatsächlich freigegebene Arbeiten dürfen innerhalb gültiger Grenzen parallel stattfinden. Zwei gleichzeitig arbeitende Stränge pro Seite, Tagesrichtwert etwa 1/7 des Wochenlimits; keine Aufweichung. KI-Aufmerksamkeit und externe Compute-Laufzeit sind nicht dasselbe. Kein ungemessener Leerlauf-Alarm, keine neue Ressource zur bloßen Beschäftigung.

| Ressource | Geeignete Arbeit | Schutz |
|---|---|---|
| ChatGPT/Claude | Planung, fachliche Prüfungen, Implementierung gemäß Leads | kurze Quellenpakete, kein Doppelvollreview, Limitreserve |
| Oracle | CPU-Tests, Medienaufbereitung, Simulation, geeignete Forschung | HOLD/Forschung 0 bleibt bis Fuchs' ID-Ja; RAM/Disk-Reserve, exakte Worker-/Lease-Belege |
| Deepnote | Statistik, Analyse/Build-Logs | Rechte/Quote prüfen; admin nicht als nötig unterstellen; A129-RESTE |
| Kaggle GPU/TPU | begründete Modellfrage, geeignete Daten | J7 derzeit 0, separate Freigabe und tatsächliche Quota |
| GitHub Linux | portable Kerntests, gezielte Kampagnen | bestehende CI- und Kampagnengrenzen |
| GitHub macOS | native Tests, Build, Signatur/TestFlight | keine Zusatz-Macs für Forschung, App-Tore priorisieren |

ChatGPT ist alleiniger Dispatcher für Oracle/Kaggle/Deepnote; Claude liefert Anforderung/Abnahme. Kein Doppelstart. Ressourcenstatus aus Messung/Terminalbeleg, nicht aus Auftragseintrag oder Launcher allein. Bei fehlender belastbarer Quote/Workerstatus kein neuer externer Start. Kein GPU-Fallback aus Fehlern. Keine neuen Provider, Kosten, Upgrades oder automatische Serverabschaltung.

Limitbremse als Vorschlag zur Abnahme:
- ChatGPT-/Claude-KI-Limits, GitHub-Jobs/Mac-Minuten, Kaggle-Kontingente, Deepnote und Oracle-Guthaben getrennt beobachten. Keine erfundenen Nutzungsprozente; unbekannt als unbekannt.
- Verbrauchsprognose und erwarteter Nutzen je Paket; normale Arbeit bei nachweislich ausreichender Reserve, gedrosselt bei drohendem Engpass (optionale Forschung, zusätzliche Reviews/Weckrufe zurückstellen), Halt bei fehlender Freigabe, unklarem Sicherheits-/Ressourcenstatus oder Limit. Keine Kürzung von Schutzprüfung oder bestehendem Release-Tor. Claude soll konkrete messbare Schwellen vorschlagen, nur wo Werte real verfügbar sind.
- Nachweis statt Wiederholung: vorhandene Ergebnisse, Caches und Checkpoints nutzen; neuer Lauf nur bei geänderter Hypothese, neuer Abdeckung oder nötiger Validierung.
- Oracle-Testphase: Sicherungsplanung rechtzeitig, verifizierter unabhängiger Restore vor tatsächlichem Laufzeitende; 5. Januar ist Fuchs' bevorzugter Umstellungszeitpunkt als Planung, keine Start-/Löschfreigabe. P3 und A129-RESTE separat. Nicht bis zum letzten Tag mit erforderlicher Sicherung warten.
- J5/J7 geparkt, Oracle-Forschung 0 und bisherige Betriebsfreigaben bleiben gültig, bis Fuchs konkrete Änderungen entscheidet. Claude soll die notwendigen Plan-Deltas benennen; keine stillschweigende operative Umstellung durch diesen Mastervorschlag.

## 7 Testmedien-Offensive als gemeinsamer Querschnitt

A126-TESTMEDIEN/r1 führt die fachliche Detailprüfung. Ein gemeinsames qualifiziertes Medienkonzept statt zweier Downloads: synthetische Reisebibliotheken, Reisefotos, Clips, Live Photos, HEIC/RAW/HDR, Panoramen, Serien, Zeitlupe/Zeitraffer, Screenshots/Dokumente. Zuerst durch Claude die tatsächlichen Abdeckungslücken der App, dann ChatGPTs priorisierte Quellen-/Generierungsstrategie.

Schnellspur für selbst erzeugte und nachweislich geeignete offen lizenzierte Medien, automatisierte Herkunfts-/Lizenz-/Datenschutzprüfung, unklare Fälle ausschließen statt die gesamte Arbeit zu blockieren. Lizenz ist keine Datenschutzfreigabe. Native PhotoKit-Kompatibilität eigens belegen; Live Photos nicht bloß beliebige Bild-/MOV-Paare. Entwicklungsmaterial, Referenzdaten und unabhängiger Holdout getrennt. Mengenangaben sind Ausbauziele, kein neues Freigabetor. Keine privaten Fotos/Auswertungen, keine manuelle Bild-/Filmsichtung, keine Beschaffung aus diesem Entwurf.

## 8 Abnahme und Umsetzung in Etappen (Vorschlag, keine neuen Tore)

| Etappe | Ergebnis / vorgeschlagener überprüfbarer Nachweis |
|---|---|
| W0 A128 fertig | K/S0 nur nach ihren eigenen Freigaben; Register, Rückfluss und bestehende Schutzregeln funktionieren |
| W1 Bestandsabgleich | alle Fachgebiete der Matrix und alten Aufgaben dispositioniert oder begründet blockiert; bekannte Pins, keine verlorenen Aufgaben; Film und Reise als Pilot |
| W2 zwei fachliche Rückflüsse | je ein belegter Research→App- und App→Research-Fall mit Empfängerdisposition; kein bloßer ACK; gezielte Prüfung, keine doppelte Vollrunde |
| W3 gemeinsame Priorisierung | A126-PARALLEL/TESTMEDIEN gemeinsam beurteilt; bestehende Arbeitsvorräte verbunden; keine zweite Liste; klare Freigabepakete für Fuchs |
| W4 Betrieb | Mission Control zeigt Quellenstand, bekannte/unklare Zustände, offene Blockaden und Limitindikatoren; kein behaupteter Live-Status ohne Nachweis |

Erfolgskriterien als Planwerte: 100 % aktive Fachgebiete mit Lead, Quelle und nächster Disposition; 0 verschwundene offene IDs; 0 unzulässige private Übertragungen, Doppelstarts, unautorisierte Ausführung oder neue Kosten. Gemessene Zeit bis fachliche Kenntnisnahme/Disposition und soweit real verfügbar Ressourcenverbrauch je sinnvoller Lieferung; Baseline vor Verbesserungsversprechen. Keine neue Pflichtzahl an Commits oder Weckrufen. Register unter 25 KB, Detailbelege verlinkt. Native App- und wissenschaftliche Abnahme bleiben getrennt.

## 9 Gegenprüfung durch Claude (eine Runde, gebündelt)

Bitte je Punkt **ÜBERNOMMEN / WIDERSPRUCH mit konkret vorgeschlagener Änderung** und ggf. Fuchs-Entscheidung:
W1 Wissensarchitektur/ein Fakt ein Ort; tatsächlicher rechtmäßiger Zugriff auf private Logs und sichere Alternative bei fehlendem Zugriff.
W2 Fachmatrix und Film-Beispiel, konkrete App-Fehlstellen/Abhängigkeiten.
W3 Einmaliger Bestandsabgleich mit erreichbarer Abnahme, A129 und historische Forschung ohne Doppelarbeit.
W4 Laufender Deltatransfer über A128, Empfängerstatus, Takt/Morgenbericht und Limitkosten.
W5 Parallelauslastung, tatsächliche Engpässe/Limitbremse und materielle Abweichungen von J5/J7/HOLD, Verweis auf A126-PARALLEL statt doppelter Antwort.
W6 Gemeinsame Testmedien, Verweis auf A126-TESTMEDIEN statt doppelter Antwort.
W7 Realistische Reihenfolge, Messbarkeit und konkrete Freigabe-IDs für notwendige Änderungen.

Antwort möglichst kompakt mit einem einzigen Rückfluss und Links auf bereits bestehende Antworten. Nur materielle Restabweichungen, keine neue Voll-Audit-Runde. Danach ChatGPT konsolidiert den Entwurf zur Entscheidung von Fuchs; operative Änderungen erst nach ausdrücklich erforderlichen Freigaben in den jeweiligen Kanälen. Kein zusätzliches Prüftor.

## 10 Ausgangsquellen (öffentlich zulässige Navigation)

- A128-Endfassung, unveränderlich @c446b8181338f14e749ee9197651de60a719b249, insbesondere H2–H5; AGENTS.md und GEMEINSAM auf Basis @8aa9e34.
- governance/JOINT_OPERATING_PLAN_20261214.md (insbesondere §§3–9), governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md und governance/RESUME_CURRENT.md: historische Arbeit und bestehende Grenzen; aktuelle Freigaben haben Vorrang.
- A126-PARALLEL/r1, A126-TESTMEDIEN/r1, A129-RESTE/r1, A128-H5-Z193B/r1 in anfragen/offen/.
- App-Repo: CLAUDE.md, docs/DECISIONS.md, docs/ARCHITECTURE.md, docs/TEST_PLAN.md, docs/launch/LAUNCH_CHECKLIST.md und bestehende Aufgabenliste. Private Logs nur über vorhandenen zulässigen Zugang, keine privaten Inhalte in dieser Datei.

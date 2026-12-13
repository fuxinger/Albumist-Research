# Korrekturen aus der unabhängigen Gegenprüfung (26b_gegenpruefung_wortlaut.md), jede an der Quelle nachgeprüft
# (26_gegenpruefung_delta.md). Wird von delta_build.py nach delta_daten.py geladen; der Stand vor der Gegenprüfung
# bleibt mit `delta_build.py --vor-gegenpruefung` reproduzierbar (98_*-Dateien).
import delta_daten as d

_N = {f['id']: f for f in d.N}


def _ersetze(fid, feld, alt, neu):
    text = _N[fid][feld]
    assert text.count(alt) == 1, (fid, feld, alt)
    _N[fid][feld] = text.replace(alt, neu)


# N-01: Auslegung offenlegen; „ohne CI“ ist kein Regelverstoß; Hauptstand-Aussage präzisieren (GP Abschnitt 2)
_N['N-01'].update(
    titel='Automatisches Entwicklungs-Vorabtor während des Audits per Direkt-Push ohne PR in Research-main übernommen; '
          'nach naheliegender Auslegung entgegen der eigenen Regel „kein Architektur-Merge vor dem Audit-Abgleich“',
    unsicherheit='Ob die Übernahme von sieben Dateien eines Entwicklungs-Vorabtors ein „architectural merge“ ist, legt die '
                 'Quelle nicht fest; dafür spricht die eigene Abgrenzung der Regressions-Task („no model dispatch or merge“, '
                 'automated_gate_regression_v1.py:1; „not … merge authorization“, :34). „Ohne CI“ ist kein Regelverstoß: Der '
                 'Plan schließt neue CI- oder Automationsdienste aus (ORACLE_RESEARCH_OFFENSIVE_20261213.md:14; '
                 'RESUME_CURRENT.md:178). Der Eigentümer hat „direct acceleration across T01–T14“ freigegeben; ein Zitat für '
                 'die Übernahme nach main fehlt. Technisch ist das Risiko gering.',
    auswirkung='Der Inhalt des geprüften Zweigs wurde während der Prüfung nach main übernommen; die eingefrorenen Stände '
               'blieben unverändert. Research-main hat weder Schutz noch automatischen Testlauf; ein offener PR mit bereits '
               'übernommenem Inhalt verwirrt künftige Prüfungen.',
    alternativen='Übernahme erst nach dem Audit-Abgleich oder per PR mit dokumentierter Freigabe.',
    abhilfe='PR #4 mit Verweis auf 941eaad schließen oder kommentieren; Freigaberegel für Tor-Änderungen während eines Audits '
            'festhalten; Push-CI für research/testsuite (kostenlose Linux-Standard-Runner im öffentlichen Repo) nur nach '
            'ausdrücklicher Änderung der Vorgabe „keine neuen CI- oder Automationsdienste“ durch den Eigentümer.',
    akzeptanz='PR #4 geschlossen oder kommentiert; Freigaberegel dokumentiert; falls der Eigentümer Push-CI zulässt, startet '
              'jeder Push auf main die drei Testmodule (34 Methoden) und ist grün.',
)
_N['N-01']['quelle'] += ('; gh api …/branches/main (protected false) und …/rulesets (leer); '
                         'automated_gate_regression_v1.py:1, :34; ORACLE_RESEARCH_OFFENSIVE_20261213.md:14')
_N['N-01']['tatsache'] += (' Research-main ist ungeschützt (protected false, keine Rulesets). Die Regressions-Task, auf die '
                           'sich die Übernahme stützt, endete um 18:54:05 UTC, der Commit folgte um 18:55:05 UTC.')

# N-02: Videos über das Vorschaubild; T04 mit Produktbezug; Bewertung statt Mangel; Abnahme ohne Quote (GP Abschnitt 5)
_N['N-02'].update(
    klasse='Risiko oder Lücke (Bewertung des Auditors auf belegter Verteilung)', stufe='mittel', prio='P2', schwere='mittel',
    titel='Die Offensive arbeitet überwiegend an Suites mit geringem Produktbezug; F1, F2 und die Blocker der Phase A bleiben '
          'unbearbeitet (Entscheidungsvorlage)',
    tatsache='Von 23 neuen Tasks betreffen 7 T07 (Tesseract auf historischen Fraktur-Zeitungen und deren Referenzen), 2 T03/T04 '
             'und 1 T12 mit generierten Daten, 1 T02 (Metadaten), 1 die Tor-Regression und 11 Infrastruktur. Keiner bearbeitet '
             'T09 (Reisen-Erkennung, F1), die Schwellen der Bilderkennung (F2), den Datenschutzweg (B-02) oder eine '
             'macOS-Laufzeit für Apple Vision (E-3); B-04 nur am Rand (Paketmanifest, Index-Sicherung). Die App liest Text mit '
             'Apples RecognizeTextRequest (Deutsch, Englisch) nur auf Bildschirmfotos und dokumentartigen Bildern, erkennt keine '
             'visuellen Nah-Duplikate (Nicht-Ziel ist „Duplikate löschen“) und analysiert Videos nur über ihr Vorschaubild, '
             'nicht über die Zeit. T04 (technische Qualität) hat Produktbezug über Apples Ästhetikwert.',
    unsicherheit='Der Plan des Eigentümers verlangt diese Breite („Alle T01–T14 bedarfsgerecht voranbringen, insbesondere … '
                 'OCR-Routing, Video-/Filmanalyse …“, ORACLE_RESEARCH_OFFENSIVE_20261213.md:33), und er hat „direct acceleration '
                 'across T01–T14“ freigegeben (RESUME_CURRENT.md:178). Auf der Linux-ARM-VM lassen sich F2 und E-3 nicht '
                 'bearbeiten, B-02 braucht zuerst eine Entscheidung; erreichbar waren dort nur F1 und B-04. Dass die Verteilung '
                 'ein Mangel ist, ist eine Bewertung des Auditors, die an der offenen Entscheidung E-2 hängt. Für Version 1.1 '
                 'könnten T03 und T12 wichtiger werden.',
    auswirkung='Aufmerksamkeit, verbleibende Starts des Runners (N-09) und die rund drei Wochen bis zur Frist fließen in '
               'Antworten ohne Wirkung auf Version 1.0; das Testguthaben verfällt ohnehin.',
    alternativen='F1 mit erzeugten Reisen-Szenarien als Regeltest unter Linux; F2 und ein OCR-Vergleich mit Apples Motor auf '
                 'Bildschirmfotos und Dokumenten (Produktbereich) auf macOS als Stellvertreter, kurz und außerhalb voller Läufe '
                 'der App (fünf Macs des Kontos); Sicherung und Wiederherstellungstest zuerst; T03 zurückstellen, T04 nur '
                 'zusammen mit F2.',
    abhilfe='Jeder neue Arbeitsauftrag nennt die Produktfrage oder den Befund, dem er dient, und die Umgebung, in der die Frage '
            'beantwortbar ist; Werkzeug- und Generatorarbeit nur als Zulieferung dazu.',
    akzeptanz='Jeder neue Arbeitsauftrag nennt Produktfrage oder Befund und Umgebung (Linux-VM: F1, B-04; macOS: F2, E-3; '
              'Eigentümer: B-02); E-2 und E-14 entschieden.',
    abh='E-2, E-3, E-14',
)
_N['N-02']['quelle'] += ('; VisionAnalyzer.swift:330 (Videos nur über das Vorschaubild), :348 (Ästhetikwert, T04); '
                         'Sources/AlbumistCore/Analysis/AnalysisContracts.swift:254-258; docs/PRODUCT_SPEC.md:41; '
                         'RESUME_CURRENT.md:178')

# N-03: T12 zirkulär und nachgebaut; T03/T04 schwächer; Matrixangabe; Commit-Titel; v1 nicht öffentlich (GP Abschnitt 4)
_N['N-03'].update(
    titel='Ergebnisse auf generierten Daten sind kein Methodenvergleich; bei T12 sind sie zirkulär',
    tatsache='Bei T12 stehen Generator und Detektoren in derselben Datei; der Hybrid-Detektor enthält Regeln genau für zwei der '
             'erzeugten Fallarten (Blitz-Veto, Unterdrückung gleichmäßiger Helligkeitssprünge) und erreicht F1 = 1,0 auf 80 von '
             '80 Clips. Die Gegenprüfung hat drei Arme auf der verlustfreien Hälfte unabhängig nachgebaut (TP/FP/FN: Pixel '
             '24/12/0, mit Blitz-Veto 24/4/0, mit Helligkeitsregel 24/0/0); verdoppelt sind das die berichteten Werte. Bei '
             'T03/T04 (F1 0,9505 auf generierten Paaren) sind die Regeln nicht erkennbar auf den Generator zugeschnitten; das '
             'Robustheitspaket fügt zwei Arme hinzu (mutual_geometry, strict_hybrid) und prüft sie auf einer zweiten '
             'Generatorfamilie desselben Autors. Vorgängerfassungen (v1) beider Experimente und die Herkunft der Schwellen sind '
             'nicht öffentlich; ob auf denselben Fällen abgestimmt wurde, ist nicht prüfbar. Die ONNX-Messung nutzt ein '
             'generiertes Matrixprodukt (16 × 256 mal 256 × 256). Die RESUME-Einträge nennen diese Grenzen; missverständlich ist '
             'nur der Commit-Titel „real precision benchmarks“ (be1e8df).',
)
_N['N-03']['quelle'] += '; t03_t04_robustness_bundle_v1.py:26-28, :81-82; Commit be1e8df; RESUME_CURRENT.md:163'

# N-04: Klasse Risiko statt Widerspruch; Selbstbegrenzung im Code; fehlende Negativtests (GP Abschnitt 3)
_N['N-04'].update(
    klasse='Risiko oder Lücke (belegt)', typ='Risiko (missverständliche Kurzform, fehlende Negativtests)',
    titel='Routing-Kandidat prüft nur vom Aufrufer gesetzte Wahrheitswerte; die Kurzform im RESUME („authenticated … gates“) '
          'ist missverständlich, und vier Nachweisfelder haben keinen Negativtest',
    quelle='research/provider/oci_trial_master_v1/tasks/oracle_offensive_dispatch_backup_v1.py:2, :34, :36, :38, :51, :55, '
           ':103-128; governance/RESUME_CURRENT.md:163',
    tatsache='route() prüft für authenticated, quota_verified, cost_policy_verified, lease_inventory_verified, runtime_verified '
             'und profile_verified nur „is True“ auf übergebenen Werten (:51), ebenso vier Wahrheitswerte des Auftrags (:38); '
             'es gibt keinen Abruf und keine Signaturprüfung. Der Code sagt das selbst („Advisory only“, :2; „Caller must '
             'authenticate all proofs“, :34), jedes Ergebnis trägt dispatch_authorized=False und '
             'additional_personal_cost_authorized=False (:36), und persönliche Kosten ungleich 0 blockieren (:55). Von den 13 '
             'generierten Kontrollen prüft keine authenticated=False, cost_policy_verified=False, runtime_verified=False oder '
             'existing_authorized_resource=False (:103-128). Das RESUME nennt „authenticated fresh quota/leases/cost/profile/'
             'capacity/transfer-time gates, candidate-only no dispatch“.',
    unsicherheit='Die RESUME-Zeile lässt sich als Liste der Torbedingungen lesen; derselbe Satz sagt „generated controls“ und '
                 '„candidate-only no dispatch“. Derzeit kein Schaden; dasselbe Muster steht seit Phase A in '
                 'worker_budget_guard.py (B-03).',
    auswirkung='Würde der Kandidat eingebunden und missachtete ein späterer Aufrufer dispatch_authorized=False, könnten Läufe '
               'durch bloße Behauptung an ungeprüfte Anbieter gehen.',
    abhilfe='Felder als caller_asserted_* benennen; Nachweisobjekte mit Hash und Signatur verlangen; Negativtests für jedes '
            'Nachweisfeld; die RESUME-Kurzform präzisieren.',
    akzeptanz='Für jedes Nachweisfeld führt False oder ein fehlendes Nachweisobjekt zu BLOCKED (Test).',
)

# N-05: kein belegter Widerspruch, sondern knapper Termin; Nachtrag zu B-04; Weg und Umfang der Sicherung (GP Abschnitt 1, GP-02)
_N['N-05'].update(
    klasse='Risiko oder Lücke (belegt)', stufe='mittel', prio='P1 (terminiert; Nachtrag zu B-04)', typ='Risiko (Termin)',
    schwere='mittel',
    titel='Sicherung und Wiederherstellung weiter offen; der Plan legt sie auf die letzten zwei Tage vor der Selbstabschaltung '
          'des Task-Kanals (06.01.2027, 22:59 UTC = 23:59 MEZ), ohne Ziel und Weg zu nennen',
    quelle='governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md:5, :12, :23-24, :33; research/provider/oci_trial_master_v1/'
           'main.tf:35 (Etikett 2027-01-06), :194 (preserve_boot_volume = false), :224 („Deadline tags are NOT shutdown '
           'automation“); install_telemetry.sh:11, :40; private_task_runner.py:56; worker_budget_guard.py:9, :39-40, :49-50; '
           '88 Task-Skripte prüfen t.DEADLINE; oracle_offensive_dispatch_backup_v1.py:67-94; services.tf:25-36; '
           'governance/RESUME_CURRENT.md:136, 166, 172',
    tatsache='Der Plan nennt als bisher angenommenen Ablauf des Testzeitraums den 08.01.2027, Sicherung am 04.01. und '
             'Bereinigung am 06.01. (:5); seine Tabelle setzt Sicherung und Wiederherstellung auf den 04.–05.01. und die '
             'Bereinigung auf den 06.–07.01. (:23-24). Runner, Telemetrie und Worker-Zulassung enden am 06.01.2027 um 22:59 UTC '
             '(23:59 MEZ), die Worker-Zulassung früher, wenn die geplante Laufzeit die Frist überschreitet. Die IaC trägt nur '
             'das Etikett 2027-01-06 und schaltet nichts ab (main.tf:224); das Boot-Volume wird beim Entfernen nicht erhalten '
             '(:194). Am zweiten Bereinigungstag ist der Task-Kanal schon abgeschaltet; die Bereinigung läuft dann nur über die '
             'Konsole. Im Delta ausgeführt ist nur die Sicherung eines Beleg-Index mit 7 Einträgen (1.087 Byte) auf derselben '
             'Platte; davor gab es eine Wiederherstellung des Mannheim-Korpus, ebenfalls auf derselben Platte '
             '(RESUME_CURRENT.md:136). Das Paketmanifest (10 Umgebungen) ist exportiert, ein Wiederaufbau auf anderer Hardware '
             'nicht getestet. Ziel und Weg der Sicherung sind nicht benannt (ein Bucket ist in services.tf nur als Entwurf '
             'vorbereitet); der Plan verbietet die Übertragung privater oder abgeleiteter privater Mediendaten (:33).',
    unsicherheit='Das tatsächliche Ende des Testzeitraums ist nicht einsehbar; laut Oracle folgen danach 30 Tage Karenz '
                 '(Phase A, EV-W-0001). Das Risiko selbst trägt bereits B-04 (hoch, P1); neu sind der späte Termin, die '
                 'Unstimmigkeit im Plan und der fehlende Weg.',
    auswirkung='Rutscht die Sicherung, gehen nur auf der VM liegende Korpora, lokale Ledger und Umgebungen verloren; zwischen '
               'dem geplanten Sicherungsfenster und der Frist liegen ein bis zwei Tage; ein volles Journal des Runners (N-09) '
               'kann die Sicherungs-Tasks zusätzlich blockieren.',
    alternativen='Sicherung im Dezember statt am 04.01.; Ziel ohne Kosten: Gerät des Eigentümers über den vorhandenen '
                 'Tailscale-Dienst oder über den in services.tf vorbereiteten Bucket mit Abruf durch den Eigentümer (beides nur '
                 'mit seiner Freigabe), für kleine Aggregate das private Log-Repository; statt Löschung eine Verkleinerung auf '
                 'eine Always-Free-Form prüfen (E-4; Bedingungen an der Primärquelle prüfen).',
    abhilfe='Zuerst Inventar mit Größen und Einstufung je Datenart (öffentlich neu beschaffbar, abgeleitet, personenbezogen '
            'ohne Grundlage, Schlüssel). Gesichert werden nur zulässige Daten; für personenbezogene Kandidaten genügen Manifest '
            'und Hash-Liste. Starts des Runners dafür reservieren (N-09). Sicherung und Wiederherstellungstest auf einem zweiten '
            'Ziel so früh wie möglich; der 20.12.2026 ist eine Empfehlung des Auditors, die einzige belegte Frist ist der '
            '06.01.2027, 23:59 MEZ. Plan und Tabelle auf dieselben Daten bringen.',
    akzeptanz='Inventar mit Einstufung; Bericht über die Wiederherstellung mit identischen Hashes auf einem zweiten Ziel; Plan '
              'und Tabelle nennen dieselben Daten.',
    abh='E-4, E-8, E-13, N-09',
)

# N-06: Folge der Kopien belegt (GP-04)
_N['N-06']['quelle'] += '; automated_gate_regression_v1.py:26'
_N['N-06']['tatsache'] += (' Folge der Kopien: Drei Tasks ohne Bezug zu OCR-Quellen (automated_gate_regression_v1.py:26, '
                           't03_t04_generated_comparison_v2.py, t03_t04_robustness_bundle_v1.py) veröffentlichen ihre '
                           'Abschlussquittung mit der Commit-Nachricht „Private independent OCR source metadata preflight“ einer '
                           'fremden Task.')

# N-07: sieben von zehn Umgebungen ohne Abnehmer (GP Abschnitt 6)
_N['N-07']['titel'] = 'Werkzeugausbau ohne Abnehmer für sieben von zehn Umgebungen, auf einer Maschine mit Ablaufdatum'
_N['N-07']['tatsache'] += (' Abnehmer unter den Tasks haben nur video (t12_generated_scene_cascade_v2.py), vision (T12, T03/T04) '
                           'und inference (nur die Messung in oracle_offensive_runtime_validation_v2.py); für die übrigen sieben '
                           '(Bild, PDF, Analytik und vier Gruppen der Erweiterung) gibt es keinen.')

# N-08: 138/75 statt 136/73; Register nur mit gelungenen Läufen (GP-05, GP-07)
_N['N-08']['titel'] = ('„verified“ im privaten Belegregister bedeutet Eigenrücklesung gelungener Läufe; mehr als die Hälfte der '
                       'genannten Hashes ist nicht öffentlich')
_ersetze('N-08', 'tatsache',
         'nennen 136 verschiedene 40-stellige Hashes: 63 sind öffentliche Objekte (31 Research-Commits, 30 Research-Blobs, '
         '2 iOS-Commits), 73 nicht öffentlich (15 als commit, 33 als blob bezeichnet, 25 ohne Bezeichnung, etwa '
         'Terminal-Quittungen). Alle 30 öffentlichen Blobs liegen unter dem genannten Pfad im genannten Commit (pins_pruefen.py).',
         'nennen 138 verschiedene 40-stellige Hashes: 63 sind öffentliche Objekte (31 Research-Commits, 30 Research-Blobs, '
         '2 iOS-Commits), 75 nicht in den öffentlichen Repos (15 als commit, 33 als blob bezeichnet, 27 ohne Bezeichnung, etwa '
         'Terminal-Quittungen; einer ist eine öffentliche Hugging-Face-Revision). Alle 30 öffentlichen Blobs liegen unter dem '
         'genannten Pfad im genannten Commit (pins_pruefen.py, 7 davon von Hand). Seit dem Einfrieren kamen 16 Einträge hinzu '
         '(83 → 99), alle „verified“; „blocked“ blieb bei 7, obwohl im selben Zeitraum mindestens sieben Läufe scheiterten oder '
         'nur teilweise gelangen (RESUME_CURRENT.md:142, 154, 166, 181). Die Quote „92 von 99“ ist keine Erfolgsrate.')
_N['N-08']['abhilfe'] += '; gescheiterte und teilweise Läufe ins Register aufnehmen'

# N-09 (neu, GP-01): Journal des Runners
d.N.append(dict(
    id='N-09', klasse='Risiko oder Lücke (belegt)', stufe='hoch', prio='P1 (vor jeder weiteren Breite)', bereich='F',
    titel='Der Task-Kanal der VM ist auf 128 Starts über ihre Lebenszeit begrenzt; 97 sind verbraucht, für Inventar, Sicherung '
          'und Wiederherstellung ist nichts reserviert',
    typ='Lücke (Kapazität)', schwere='hoch',
    quelle='research/provider/oci_trial_master_v1/private_task_runner.py:64-69 (Journal, „journal full“), :94 (Quittung = '
           'Journal); pull_runner.py:84-92 (dieselbe Grenze für Gesundheits-Tasks); governance/RESUME_CURRENT.md:139 (77 '
           'receipts), :169 („receipts unchanged by compaction“), :181 (97 receipts, drei neue Tasks offen); main.tf:187-192 '
           '(Run Command aktiviert); Runner seit dem Pin unverändert',
    tatsache='Der Runner startet je Lauf höchstens eine neue Task und trägt sie dauerhaft in sein lokales Journal ein '
             '(At-most-once); ab 128 Einträgen bricht jeder Lauf mit „journal full“ ab, ein Eintrag wird nie entfernt. Die '
             'veröffentlichte Quittung ist genau dieses Journal. Das RESUME zählt um 17:45 UTC 77 und am Ende des Delta 97 '
             'Quittungen; die Verdichtung der Warteschlange ließ sie unverändert. Im Delta wurden 20 Starts in rund 80 Minuten '
             'verbraucht. Phase A hat die Grenze nicht erfasst.',
    unsicherheit='Dass „receipts“ die Journaleinträge zählt, folgt aus dem Code (:94), ist ohne das private Repository aber nicht '
                 'direkt prüfbar. Ob die drei zuletzt eingereihten Tasks schon gestartet sind, ist offen; übrig sind 28 bis 31 '
                 'Starts.',
    auswirkung='Ist das Journal voll, starten auch die für den 04.–05.01. geplanten Tasks für Inventar, Sicherung und '
               'Wiederherstellung nicht; bei der Rate des Delta wäre der Rest in wenigen Stunden verbraucht. Folge wäre ein '
               'Stillstand zur Unzeit, kein Datenverlust.',
    alternativen='Starts bündeln (eine Task für Inventar, Sicherung und Prüfung); Journal archivieren statt löschen, als geprüfte '
                 'Änderung am Runner.',
    abhilfe='Sofort ein Startbudget festlegen und Starts für Inventar, Sicherung und Wiederherstellungstest reservieren; weitere '
            'Breite erst danach. Eine Erweiterung oder Archivierung des Journals nur als geprüfte Runner-Änderung durch den '
            'Eigentümer (etwa über den aktivierten Run Command), unter Wahrung von At-most-once.',
    akzeptanz='Startbudget dokumentiert; reservierte Starts vorhanden, solange Sicherung und Wiederherstellung nicht geprüft '
              'sind; jede Quittung nennt den Journalstand.',
    abh='E-13, E-4', aufwand='gering, 0 EUR'))

# Positive Nachträge (GP Abschnitt 6)
_NS = {x[0]: list(x) for x in d.NS}
_NS['NS-01'][1] = 'Entwurf eines Protokolls für eine unabhängige OCR-Prüfung, vor dem Datenzugriff festgehalten'
_NS['NS-01'][2] = ('research/datasets/T07_INDEPENDENT_OCR_PROTOCOL_20261213.md (1f3c777, „pre-data-access candidate“, :1): feste '
                   'Arme, Normalisierung, gepaarte Gruppen-Bootstrap-Intervalle, Fehlerzählung im Nenner, Versiegelung vor der '
                   'Inferenz, kein Abstimmen auf der Auswertung. Startwert, Wiederholungen, Auswertungscode und '
                   'Stichprobenumfang sind noch festzulegen (:23). Gegenstand sind historische Fraktur-Zeitungen (N-02). Stufe: '
                   'geplant (K0).')
_NS['NS-02'][1] = 'Sorgfältig geprüfte Downloads der Werkzeuge'
_NS['NS-02'][2] += (' Dritte Restschwäche: Versionen und Archiv-Hashes werden zur Laufzeit vom selben Kanal bezogen und sind '
                    'nicht im Quelltext gepinnt (:16, :65); die Prüfung sichert die Übertragung, nicht die Herkunft.')
_NS['NS-04'][2] = _NS['NS-04'][2].replace('48 Schnitte).', '48 Schnitte) bis auf die relative Minderung in '
                                          'RESUME_CURRENT.md:157 (24,8436 % statt 24,8423 %, ohne Wirkung).')
d.NS[:] = [tuple(_NS[x[0]]) for x in d.NS]

# Maßnahmen (GP Abschnitt 7)
_M = {m[0]: list(m) for m in d.M}
_M['M-01'][7] += '; lokal mit Python 3.13.18, nicht auf der Oracle-Laufzeit (3.11.18)'
_M['M-01'][13] = ('technisch sauber und eng begrenzt; Übernahme vor dem Audit-Abgleich nach naheliegender Auslegung gegen die '
                  'eigene Regel; ohne CI wie vom Eigentümer vorgegeben')
_M['M-05'][13] += '; Lizenzlage der T07-Referenzen erfasst (nicht B-24, das die Modellkandidaten betrifft)'
_M['M-07'][6] = 'nein: v1 BLOCKED, v2 Archiv HTTP 406 ohne Archivbytes, v3 am Delta-Stand offen (RESUME_CURRENT.md:181)'
_M['M-13'][7] += '; Kontrollsatz lokal nachstellbar, nicht nachgestellt'
_M['M-15'][7] += '; Kontrollsatz lokal nachstellbar, nicht nachgestellt'
_M['M-15'][13] = 'keine echte Sicherung; RESUME-Kurzform missverständlich'
_M['M-17'][7] += ('; drei Arme auf der verlustfreien Hälfte von der Gegenprüfung nachgebaut, Ergebnis gleich (24/12/0, 24/4/0, '
                  '24/0/0, verdoppelt die berichteten Werte)')
_M['M-17'][11] = 'gering (die App analysiert Videos nur über das Vorschaubild, nicht über die Zeit)'
_M['M-21'][5] = 'ja laut Eigenangabe (kein öffentlicher Code)'
_M['M-22'][5] = 'ja laut Eigenangabe (kein öffentlicher Code)'
d.M[:] = [tuple(_M[m[0]]) for m in d.M]
d.HOECHSTE.update({'M-07': 'implementiert', 'M-10': 'ausgeführt laut Eigenangabe (teilweise)',
                   'M-12': 'ausgeführt laut Eigenangabe (teilweise)'})

# Phase-A-Befunde (GP Abschnitt 8)
_B = {b[0]: b for b in d.B}
_B['B-04'] = ('B-04', 'teilweise adressiert; durch N-09 zusätzlich gefährdet', 'N-05, N-09; M-16; '
              'ORACLE_RESEARCH_OFFENSIVE_20261213.md:23', 'erstmals ein Plan mit Abnahme (Prüfsummen, Wiederherstellungstest, '
              'unabhängiges Ziel) und ein Paketmanifest; Sicherung weiter offen, Termin knapp; Startbudget des Runners begrenzt')
_B['B-11'] = ('B-11', 'leicht gestützt (ein Datenpunkt), weiter Hypothese', 'M-24; RESUME_CURRENT.md:163',
              'Deepnote ohne GPU; Kaggle ungeprüft; die Breite der Offensive belegt die Hypothese nicht')
_B['B-12'] = ('B-12', 'unverändert; Voraussetzung geschaffen', 'M-10, M-11; automated_input_preflight.py:36',
              'Tore lehnen Video und PDF weiter ab; Werkzeuge installiert und an erzeugten Dateien geprüft; RAW nicht')
_B['B-24'] = ('B-24', 'unverändert', '-', 'betrifft die Rechte der Modell- und Methodenkandidaten; die Lizenzlage der '
              'T07-Referenzen steht bei M-05')
d.B[:] = [_B[b[0]] for b in d.B]

# Neue Eigentümerentscheidungen (GP Abschnitt 11)
d.E_NEU[:] = [
    ('E-12', 'Freigaberegel für Tor-Änderungen während eines Audits; ob Research-main Schutz und einen automatischen Testlauf '
             'bekommt, was die Vorgabe „keine neuen CI- oder Automationsdienste“ (Offensivplan :14) ändern würde', 'N-01'),
    ('E-13', 'Sicherungsumfang (nur zulässige Daten; Manifeste für personenbezogene Kandidaten), Ziel und Weg ohne Kosten '
             '(gemeinsam mit E-8, Tailscale) und reserviertes Startbudget des Runners; Sicherung und Wiederherstellungstest so '
             'früh wie möglich', 'N-05, N-09, B-04'),
    ('E-14', 'Entscheidungsvorlage: Fokus der restlichen Testzeit auf F1, F2 und die Blocker vor weiterer Breite über T01–T14; '
             'jeder neue Auftrag nennt Produktfrage und Umgebung', 'N-02, E-2'),
]

# Ergebnis der Gegenprüfung je Befund (Spalte „gegenpruefung“ in 21)
d.GP_URTEIL = {
    'N-01': 'bestätigt mit Korrektur (klein): Auslegung der Regel offengelegt; „ohne CI“ kein Regelverstoß',
    'N-02': 'bestätigt mit Korrektur (mittel): Videos über das Vorschaubild; T04 mit Produktbezug; hoch → mittel als Bewertung',
    'N-03': 'bestätigt mit Korrektur (klein): T12 zirkulär und nachgebaut; T03/T04 schwächer; Matrix und Commit-Titel korrigiert',
    'N-04': 'bestätigt mit Korrektur (klein): Widerspruch → Risiko; Selbstbegrenzung im Code; vier Felder ohne Negativtest',
    'N-05': 'bestätigt mit Korrektur (mittel): knapper Termin statt Widerspruch; hoch → mittel als Nachtrag zu B-04; Weg ergänzt',
    'N-06': 'bestätigt; ergänzt um falsche Commit-Nachrichten in drei Quittungen',
    'N-07': 'bestätigt mit Korrektur (klein): sieben von zehn Umgebungen ohne Abnehmer',
    'N-08': 'bestätigt mit Korrektur (klein): 138/75 statt 136/73; Register nur mit gelungenen Läufen',
    'N-09': 'neu aus der Gegenprüfung (GP-01), an der Quelle bestätigt',
}

# Delta-Prüfung 1: unabhängige Gegenprüfung (Wortlaut)

| Kopf | Inhalt |
|---|---|
| Prüfer | Claude Fable 5.2 (`claude-fable-5-2`), Unter-Agent, Denkstufe max laut Auftrag; ohne Kenntnis der Herleitung des Erstprüfers außer dessen Dateien 20 bis 25 |
| Beginn (UTC) | 2026-12-13T19:46:13Z |
| Ende (UTC) | 2026-12-13T20:11:02Z |
| Stände | Research alt `0ad28eab2f5728355b3b24c53694d53ae30e8021`, neu `main` = `c8d1e702b8e75dfee20ec28fc9563818e448936f` (46 Commits, 37 Dateien, lokal bestätigt mit `git rev-list --count` und `git diff --stat`); Medienzweig `434072b67a1e898c4a0b7acf899d2624b8ec1fa8`; iOS `cca53fa7dd995fa752735da4bbf5031a0b49564a` (lokal `git rev-parse HEAD`) |
| Arbeitsweise | nur lesend; `gh api` nur GET; lokale Unittests der Tore im entpackten Stand; keine Änderung außer dieser Datei |

Kürzel: `S` = `/home/claude/audit_work/delta/src/main` (entpackter Stand `c8d1e70`), `R` = `/home/claude/Albumist-Research`, `I` = `/home/claude/albumist-ios`.
Der Bericht wird laufend ergänzt; die Reihenfolge folgt der Priorität des Auftrags.

---

## 1. N-05 Sicherung und Frist

**Urteil: bestätigt mit Korrektur.** Der Kern stimmt (keine Sicherung von Korpora oder Rohartefakten außerhalb der VM; Sicherung erst für 04.–05.01. geplant). Der behauptete „Widerspruch“ ist aber überzeichnet, eine Formulierung zur IaC ist falsch, und zwei für die Frist wichtige Punkte fehlen (GP-01, GP-02). Schwere der Korrekturen: **mittel**.

Belege (alle im Stand `c8d1e70`, Dateien seit dem Pin unverändert: `git -C R diff --stat 0ad28ea c8d1e70 -- …/main.tf …/services.tf …/install_telemetry.sh …/private_task_runner.py …/worker_budget_guard.py …/pull_runner.py` ist leer):

| Aussage des Erstprüfers | Quelle | Ergebnis |
|---|---|---|
| Plan bis 08.01.2027, Ablauf 08.01. angenommen | `governance/ORACLE_RESEARCH_OFFENSIVE_20261213.md:2` („Planungszeitraum bis 08.01.2027“), `:5` („Bisher angenommener Ablauf 08.01.2027, Sicherung 04.01., Bereinigung 06.01.“) | stimmt; **aber dieselbe Zeile nennt die Bereinigung am 06.01.**, also passend zur IaC |
| Sicherung 04.–05.01., Bereinigung 06.–07.01. | `:23`, `:24` | stimmt |
| IaC 2027-01-06 | `main.tf:35` `trial_cleanup_deadline = "2027-01-06"` | stimmt, ist aber **nur ein Etikett ohne Uhrzeit**; `main.tf:224`: „Deadline tags are NOT shutdown automation.“ |
| Boot-Volume wird nicht erhalten | `main.tf:194` `preserve_boot_volume = false` | stimmt |
| Telemetrie 06.01.2027 22:59 UTC | `install_telemetry.sh:11` (Installationssperre), `:40` (`DEADLINE`), `:62` (Rückkehr ohne Arbeit) | stimmt |
| Runner endet zum selben Zeitpunkt | `private_task_runner.py:18`, `:56`; zusätzlich `pull_runner.py:19`, `:80`, `:104` | stimmt |
| Worker-Zulassung | `worker_budget_guard.py:9`, `:39-40`, `:49-50` | stimmt; genauer endet sie **vor** 22:59 UTC, weil `now + worker_max_minutes >= CLEANUP` schon blockiert |
| 88 Task-Skripte prüfen `t.DEADLINE` | `grep -l 't\.DEADLINE' *.py \| wc -l` → 88 von 99; alle 23 neuen Tasks enthalten die Prüfung (z. B. `oracle_offensive_dispatch_backup_v1.py:148`: Start nur, wenn `jetzt + 180 s < DEADLINE`) | stimmt |
| Index-Sicherung: 7 Einträge, 1.087 Byte, gleiche Platte | `oracle_offensive_dispatch_backup_v1.py:67-94` (`offsite_backup=False, corpus_backup=False`), `RESUME_CURRENT.md:166` | stimmt |

Korrekturen:

1. **„Widerspruch“ zu stark.** 08.01. ist im Plan der *angenommene Ablauf des Testzeitraums*, 06.01. der *selbst gesetzte Aufräumtermin*; beides sind verschiedene Größen, und der Plan nennt in `:5` selbst „Bereinigung 06.01.“. Der Sicherungszeitraum 04.–05.01. liegt **vor** der technischen Frist. Echte Unstimmigkeiten sind nur: (a) im Plan selbst `:5` (Sicherung 04.01., Bereinigung 06.01.) gegen die Tabelle `:23-24` (04.–05.01., 06.–07.01.); (b) der zweite Bereinigungstag 07.01. liegt nach der Selbstabschaltung von Runner und Telemetrie, an diesem Tag gibt es also weder Gesundheitsmeldung noch Task-Kanal. Phase A (B-04) führte den 06.01. bereits als Aufräumtermin.
   *Vorschlag Titel:* „Sicherung und Wiederherstellung weiter offen; der Plan legt sie auf die letzten zwei Tage vor der Selbstabschaltung des Task-Kanals (06.01.2027, 22:59 UTC = 23:59 MEZ) und plant einen Bereinigungstag danach.“
   *Vorschlag Klasse:* „Risiko oder Lücke (belegt)“ statt „Fehler oder Widerspruch (belegt)“; die Zählung in `24`, Abschnitt D, wird dann 2 Widersprüche, 6 Risiken oder Lücken.
2. **Falsche Formulierung in `24`, Abschnitt A, Tabelle:** „IaC endet 06.01. 22:59 UTC“. Die IaC beendet nichts; die Uhrzeit steht nur in Telemetrie, Runnern und Budgetwächter. Die VM läuft weiter und verbraucht Guthaben, bis der Eigentümer sie entfernt. *Vorschlag:* „Runner, Telemetrie und Worker-Zulassung enden am 06.01.2027 um 22:59 UTC (23:59 MEZ); die IaC trägt nur das Etikett `2027-01-06` und schaltet nichts ab (`main.tf:224`).“
3. **„Die einzige ausgeführte Wiederherstellung“ stimmt nicht.** `RESUME_CURRENT.md:136` nennt „Same-disk Mannheim restoration previously verified“ (Task `t07_mannheim_restore_v1.py`, vor dem Pin, ebenfalls gleiche Platte, „No off-host transfer“ `:2`). *Vorschlag:* „Die einzige im Delta ausgeführte Wiederherstellung …; davor gab es eine Wiederherstellung des Mannheim-Korpus, ebenfalls auf derselben Platte.“
4. **Zeitzone:** Der Bericht nennt nur UTC. Für den Eigentümer: 22:59 UTC = **23:59 MEZ am 06.01.2027**. Der Puffer zwischen dem Ende des 05.01. (MEZ) und der Frist beträgt 23 h 59 min, ab Ende des 04.01. 47 h 59 min; „ein bis zwei Tage“ stimmt.
5. **„hoch, P1 vor dem 20.12.“:** Das Risiko „hoch“ trägt bereits B-04 (Phase A: „hoch, P1, terminiert vor 06.01.2027“). N-05 zählt dasselbe Risiko ein zweites Mal als neuen hohen Befund. Der neue Anteil (später Termin, Tabellenfehler, 07.01. nach Selbstabschaltung) ist für sich **mittel**. *Vorschlag:* N-05 als Nachtrag zu B-04 führen, eigene Stufe „mittel“; B-04 bleibt „hoch, P1“. Der 20.12. ist eine **Empfehlung des Auditors**, keine Frist aus einer Quelle; in `24`, Abschnitt H („FRIST 20.12.2026“) so kennzeichnen: „Empfehlung: so früh wie möglich, spätestens deutlich vor dem 04.01.; die einzige belegte Frist ist der 06.01.2027, 23:59 MEZ.“ Ob eine Wiederherstellung auf einem zweiten Ziel in sieben Tagen ohne Kosten machbar ist, ist im Bericht nicht belegt (siehe GP-02).
6. **B-04 „verschärft“ ist nicht belegt** (siehe Abschnitt 8): Vor dem Delta gab es gar keinen Plan; jetzt gibt es einen mit Abnahme („Prüfsummen, Wiederherstellungstest, unabhängiges zulässiges Sicherungsziel; gleiche Festplatte ist keine externe Sicherung“, `:23`) und einer Budgetzeile aus dem Testguthaben („Datensicherung/Transfer 16 EUR“, `:12`).

Sicherung außerhalb der VM, die übersehen wurde? **Keine Sicherung von Korpora oder Rohartefakten gefunden.** Die Eigenangaben sagen das mehrfach selbst (`RESUME_CURRENT.md:136` „external/project-wide backup remains open“, `:151` „Restic not installed absent authorized independent backup destination“, `:163` „no offsite/corpus backup claim“, `:172` „External runtime/corpus backup destination still open“). Außerhalb der VM liegen nur: die Abschlussberichte jeder Task (jeweils ein Zweig im privaten Log-Repository, `publish()` in jeder Task), die Quittungen des Runners, das Paketmanifest (`RESUME_CURRENT.md:172`) und der Code im öffentlichen Repo. Nicht erwähnt hat der Erstprüfer zwei vorhandene Wege, siehe GP-02.

### GP-01 (neu): Das Journal des Runners fasst 128 Einträge; 97 sind verbraucht

- **Urteil:** neuer Befund, **schwer** (betrifft unmittelbar die Machbarkeit der Sicherung und jeder weiteren Arbeit auf der VM).
- **Beleg:** `private_task_runner.py:64-69`: `state` ist das lokale Journal `private-task-state.json`; `if len(state)>128: raise ValueError("journal")` und vor jedem neuen Start `if len(state)>=128: raise ValueError("journal full")`; ein Eintrag wird nie entfernt („At-most-once“, `:66`). Die Quittungsdatei ist genau dieses Journal (`:94`). `RESUME_CURRENT.md:139` nennt 77 Quittungen, `:181` „97 receipts“ und drei weitere eingereihte Tasks; `:169`: „receipts unchanged by compaction“, „No … local journal edits“. Die Verdichtung der Warteschlange (M-21) leert nur die 32 Plätze der Queue im Log-Repository, nicht das Journal auf der VM.
- **Folge:** Es bleiben 31 Starts, nach den drei eingereihten 28. Im Delta wurden 20 Starts in rund 80 Minuten verbraucht. Ist das Journal voll, endet jeder Lauf des Runners mit `PRIVATE_TASK_BLOCKED` (Exit 75), auch die für 04.–05.01. geplanten Tasks für Inventar, Sicherung und Wiederherstellung. Abhilfe verlangt einen Eingriff am Runner oder am Journal auf der VM, also einen privilegierten Schritt des Eigentümers (möglich über das eingeschaltete „Compute Instance Run Command“, `main.tf:187-192`), und berührt B-05. Der Schaden wäre also ein Stillstand zur Unzeit, kein Datenverlust; er muss vor dem Sicherungsfenster eingeplant sein.
- **Unsicherheit:** Dass „receipts“ im RESUME die Zahl der Journaleinträge meint, folgt aus `:94` und aus `:169`, ist aber ohne das private Repository nicht direkt prüfbar. Für `pull_runner.py:86-92` gilt dieselbe Grenze für Gesundheits-Tasks.
- **Vorgeschlagene Korrektur:** In `21` als eigener Befund (Vorschlag N-09, hoch, P1): „Der Task-Kanal ist auf 128 Starts über die Lebenszeit der VM begrenzt; 97 sind verbraucht. Ein Startbudget festlegen und Starts für Inventar, Sicherung und Wiederherstellung reservieren; Erweiterung des Journals nur als geprüfte Änderung am Runner.“ In `24`, Abschnitt H, Phase 0 aufnehmen; STOP weiterer Breite zusätzlich damit begründen.

### GP-02 (neu): Vorhandene Wege für ein Sicherungsziel fehlen im Befund; ihr Umfang kollidiert mit eigenen Regeln

- **Urteil:** neuer Befund, **mittel**.
- **Beleg:** (a) `services.tf:7-10`, `:25-36` definiert einen privaten Object-Storage-Bucket `albumist-research-trial-v1` (`prepare_object_storage` Standard `true`, „Plan-only draft“ `:2`); `main.tf:223` sagt dagegen „No worker, bucket …“. Ob der Bucket angelegt ist, ist nicht einsehbar; die Instanz hätte nach `main.tf:211` kein Schreibrecht darauf. (b) Die VM hat keine öffentliche Adresse und keinen Eingang (`main.tf:184`, Sicherheitsliste „no-inbound“); Daten verlassen sie heute nur über den Deploy-Schlüssel zum privaten Log-Repository. Ein vom Eigentümer eingerichteter privater Tailscale-Dienst existiert (`tasks/mission_control_tailscale_recover_v1.py:1`; Phase A, B-06, empfiehlt ihn zu begrenzen oder zu entfernen). (c) Der Plan verbietet die Übertragung privater oder abgeleiteter privater Mediendaten (`ORACLE_RESEARCH_OFFENSIVE_20261213.md:31`, `:33`); die 14.344 Fotokandidaten haben keine positive Datenschutzgrundlage (`RESUME_CURRENT.md:133`).
- **Folge:** „Sicherung auf einem zweiten Ziel bis 20.12.“ ist ohne benannten Weg nicht als machbar belegt. Ein Bucket im selben Mandanten ist kein vom Testzeitraum unabhängiges Ziel; ein Weg zum Gerät des Eigentümers braucht Tailscale oder einen Bucket mit Abruf durch den Eigentümer; beides sind Eigentümerschritte und IaC-Änderungen. Und der Sicherungsumfang braucht eine Entscheidung: Fotokandidaten ohne Datenschutzgrundlage sollten eher über gepinnte Manifeste neu beschaffbar bleiben als kopiert werden.
- **Vorgeschlagene Korrektur (Wortlaut für N-05, Abhilfe):** „Zuerst Inventar mit Größen und Einstufung je Datenart (öffentlich neu beschaffbar, abgeleitet, personenbezogen ohne Grundlage, Schlüssel). Gesichert werden nur zulässige Daten; für personenbezogene Kandidaten genügen Manifest und Hash-Liste. Als Ziel kommen ohne Kosten in Frage: Gerät des Eigentümers (Weg über den vorhandenen Tailscale-Dienst oder über den in `services.tf` vorbereiteten Bucket mit Abruf durch den Eigentümer; beides nur mit seiner Freigabe) oder für kleine Aggregate das private Log-Repository. Annahmen zu Oracle (kostenloser Objektspeicher, 30 Tage Karenz) sind vor der Entscheidung an der Primärquelle zu prüfen.“ E-13 und E-8 (Tailscale) gemeinsam entscheiden.

---

## 2. N-01 Direkt-Push des Tors `941eaad`

**Urteil: bestätigt mit Korrektur.** Tatsachen stimmen; die Einstufung als „belegter“ Widerspruch hängt an der Auslegung von „architectural merge“, und „ohne CI“ verstößt gegen keine Regel. Schwere der Korrekturen: **klein**.

| Aussage | Beleg | Ergebnis |
|---|---|---|
| Wortlaut der Regel | `RESUME_CURRENT.md:139` (Text; Überschrift `:138`): „Do not change frozen audit source commits or iOS; no architectural merge before audit reconciliation.“ | stimmt |
| Direkt-Push, kein Merge-Commit | `git -C R log -1 --format='%P' 941eaad` → ein Elternteil `4996d09`; `gh api …/commits/941eaad…/pulls` → `[]`; `…/check-runs` → `total_count 0`; `…/status` → 0 Statusmeldungen | stimmt |
| PR #4 offen | `gh api …/pulls/4` → `state open, draft true`, Kopf `434072b`, zuletzt geändert 16:48 UTC | stimmt |
| Blob-Gleichheit, 7 Dateien | `git show --stat 941eaad` (7 Dateien, +473/−4); `diff <(git ls-tree -r c8d1e70 …/master10k) <(git ls-tree -r 434072b …/master10k)` zeigt nur die zwei Quittungen `b784220f…` und `4a834b25…` zusätzlich im Zweig | stimmt |
| 18 + 20 + 16 lokal grün, 47 Ausführungen | selbst ausgeführt (Python 3.13.18): 18 OK, 18 OK, 16 OK, alle drei Module zusammen 47 OK, `input_gate_controls.py` → `PASS_SYNTHETIC_GATE_CONTROLS`, 20 | stimmt |
| Eigentümerfreigabe deckt den Schritt nicht ausdrücklich | `RESUME_CURRENT.md:178`: nur „Owner approved direct acceleration across T01–T14.“ Andere Freigaben sind wörtlich zitiert (`:145`: „Ok, kannst du loslegen“ für Phase eins auf dem vorhandenen Server); für die Übernahme nach `main` gibt es kein Zitat | stimmt |

Ergänzende Belege, die den Befund stützen und im Register fehlen:
- Die Regressions-Task, auf die sich die Integration stützt, schließt eine Freigabe selbst aus: `tasks/automated_gate_regression_v1.py:1` („no model dispatch or merge“) und `:34` („not actual media producer authentication, admission or merge authorization“). Ihr Abschluss ist 18:54:05 UTC, der Commit `941eaad` folgt um 18:55:05 UTC.
- `main` ist ungeschützt: `gh api repos/fuxinger/albumist-research/branches/main` → `protected: false`; `…/rulesets` → `[]`.
- „Exact eight candidate branch source blobs“ (`:178`) sind die sieben integrierten Dateien plus das unveränderte `sample_plan.py`; alle acht in der Task eingebetteten Quellen haben den Blob von Zweig und `main` (eigener Vergleich).
- Der Schutz des neuen Wegs liegt allein in der Statusprüfung der Verbraucher: `input_gate.py:121` gibt für beide Wege Exit 0 zurück, wenn der jeweils erwartete Status erreicht ist; `stage_adapter.py:22-24` ruft ohne die neuen Schalter auf und prüft danach den Status über `validate_gate`.

Korrekturen:
1. **„Widerspruch (belegt)“:** „architectural merge“ ist nirgends definiert. Die Auslegung des Erstprüfers ist naheliegend (zum Zeitpunkt der Regel war der Medienzweig der einzige offene Merge-Kandidat), bleibt aber Auslegung. *Vorschlag Zusatz bei „unsicherheit_gegenbeleg“:* „Ob die Übernahme von sieben Dateien eines Entwicklungs-Vorabtors ein ‚architectural merge‘ ist, legt die Quelle nicht fest; dagegen spricht nichts, dafür die eigene Abgrenzung der Regressions-Task (‚not … merge authorization‘).“
2. **„ohne CI“ ist kein Regelverstoß.** Die Eigenangaben schließen CI ausdrücklich aus (`RESUME_CURRENT.md:136` „No additional job, model authorization, merge, CI …“, `:178` „Existing CI workflows manual-dispatch only; no CI invoked“; Plan `:14` „Keine … neuen CI- oder Automationsdienste“). `24`, Abschnitt A („ein Merge ohne CI gegen die eigene Regel“) sollte lauten: „eine Übernahme nach `main` vor dem Audit-Abgleich, entgegen der eigenen Regel; ohne PR und, wie vom Eigentümer bisher gewollt, ohne CI“. Die Abhilfe „Push-CI“ braucht deshalb eine ausdrückliche Änderung der Vorgabe in Plan `:14` (E-12 sollte das nennen).
3. **„Der Prüfstand des Audits wurde während der Prüfung zum Hauptstand“** ist ungenau: Beide eingefrorenen Commits sind unverändert; kopiert wurde der Inhalt von sieben Dateien. *Vorschlag:* „Der Inhalt des geprüften Zweigs wurde während der Prüfung nach `main` übernommen; die eingefrorenen Stände blieben unverändert.“
4. Die fehlenden zwei Testquittungen sind kein Mangel der Integration (selbst erklärte Ergebnisse); nur der Hinweis „ohne dessen zwei Testquittungen“ sollte bleiben.

## 3. N-04 Routing-Kandidat

**Urteil: bestätigt mit Korrektur.** Der Code-Befund stimmt, die Einstufung als „Widerspruch (Darstellung gegen Code)“ ist zu hart. Schwere der Korrektur: **klein**.

- **Code:** `oracle_offensive_dispatch_backup_v1.py:51` prüft `p.get(k) is True` für `authenticated`, `quota_verified`, `cost_policy_verified`, `lease_inventory_verified`, `runtime_verified`, `profile_verified`; `:38` ebenso vier Wahrheitswerte des Auftrags. Kein Abruf, keine Signatur. Stimmt.
- **Was der Erstprüfer nicht nennt:** Der Code sagt das selbst und begrenzt die Wirkung: `:2` „Advisory only. Never launch providers …“, `:34` „Caller must authenticate all proofs and acquire durable lifetime lease“, und **jedes** Ergebnis trägt `dispatch_authorized=False, additional_personal_cost_authorized=False` (`:36`). Persönliche Kosten ungleich 0 blockieren (`:55`). Die behauptete Auswirkung („könnte Läufe … an kostenpflichtige Anbieter leiten“) setzt voraus, dass ein späterer Aufrufer dieses Feld missachtet.
- **RESUME:** `:163` (Text): „13 generated controls, authenticated fresh quota/leases/cost/profile/capacity/transfer-time gates, candidate-only no dispatch“. Das liest sich als Liste der Tor-Bedingungen (Feld `authenticated`, Frische 300 s, Kontingent, …), nicht zwingend als Behauptung einer erfolgten Authentifizierung; derselbe Satz sagt „generated controls“ und „candidate-only no dispatch“, `:166` „no real provider dispatch“, `:178` „full provider dispatch not enabled because current Kaggle quota/cost and lease evidence still missing“.
- **Zusatz:** Von den 13 Kontrollen prüft keine `authenticated=False`, `cost_policy_verified=False`, `runtime_verified=False` oder `existing_authorized_resource=False` (`:103-128`); das stützt den Kern des Befunds besser als die Wortwahl im RESUME.
- **Vorschlag Klasse und Wortlaut:** „Risiko oder Lücke (belegt), mittel, P2. Der Routing-Kandidat prüft nur vom Aufrufer gesetzte Wahrheitswerte; das sagt der Code selbst (‚Caller must authenticate all proofs‘) und er gibt nie eine Freigabe aus. Die Kurzform im RESUME (‚authenticated … gates‘) ist missverständlich, weil sie wie eine geprüfte Authentifizierung gelesen werden kann. Vier der Nachweisfelder haben keinen Negativtest.“ In `24`, Abschnitt G, Widerspruch (3) streichen oder als „missverständliche Kurzform“ führen. Dasselbe Muster steht seit Phase A in `worker_budget_guard.py:2,11-13` (B-03).

## 4. N-03 Zirkularität generierter Vergleiche

**Urteil: bestätigt mit Korrektur.** Für T12 voll belegt, für T03/T04 schwächer; zwei Einzelheiten sind falsch oder überzeichnet. Schwere: **klein**.

- **T12:** `t12_generated_scene_cascade_v2.py:48-76` erzeugt zehn Fallarten, `:99-113` enthält genau dafür ein Blitz-Veto (`flash_boundary`) und die Unterdrückung gleichmäßiger Helligkeitssprünge („Suppress uniform exposure steps“). Mit eigenem Nachbau geprüft (`/tmp/gp_scripts/t12_nachbau.py`, nur numpy, eigener Code nach den genannten Zeilen, ohne Kodierung; das entspricht den 40 verlustfreien FFV1-Clips): Pixel-Detektor TP 24 / FP 12 / FN 0 (F1 0,8; Falschtreffer 8 aus `flash`, 4 aus `brightness_step`), mit Blitz-Veto und Persistenz TP 24 / FP 4 (F1 0,9231; nur noch `brightness_step`), mit der Helligkeitsregel des Hybrid-Detektors FP 0 (F1 1,0); Histogramm TP 20 / FP 27 / FN 4. Verdoppelt für zwei Codecs ergibt das genau die berichteten 48/24/0, 48/8/0 und 48/0/0 (`RESUME_CURRENT.md:169`). Die zwei Sonderregeln entfernen also genau die Falschtreffer der zwei dafür erzeugten Fallarten. 48 wahre Schnitte = 8 + 16 + 8 + 16. Stimmt; Zeilenangaben des Erstprüfers stimmen. Damit sind drei der fünf Arme von M-17 für die verlustfreie Hälfte unabhängig nachgestellt (Kanten-Arm und x264-Hälfte nicht).
- **T03/T04:** `t03_t04_generated_comparison_v2.py:25-35` (Generator), `:62` (feste Schwellen), 32 × 6 = 192 Positive, 32 × 31 / 2 = 496 Negative, F1 = 384 / 404 = 0,9505. Die Regeln sind hier nicht erkennbar auf den Generator zugeschnitten; „teils zirkulär“ trifft nur T12. Das Robustheitspaket (`t03_t04_robustness_bundle_v1.py:81-82`) fügt nach Sicht auf die 20 Falschtreffer zwei neue Arme hinzu (`mutual_geometry`, `strict_hybrid`), auf einer anderen, aber vom selben Autor in derselben Sitzung gebauten Generatorfamilie (`:26-28`).
- **Korrektur 1, falsche Angabe:** „generierte 16×256×256-Matrix“. `RESUME_CURRENT.md:163`: „ONNX matrix kernel 16x256 times 256x256“, also ein Eingang 16 × 256 mal ein Gewicht 256 × 256 (passt zu 262.274 Byte ≈ 256 · 256 · 4). *Vorschlag:* „ein generiertes Matrixprodukt (16 × 256 mal 256 × 256)“.
- **Korrektur 2, überzeichnet (`24`, G, Widerspruch 4):** Von den genannten Commit-Titeln ist nur „real precision benchmarks“ (`be1e8df`) missverständlich. „Validate actual sequential OCR cascade …“ (`8230aa3`) betrifft einen echten Entwicklungslauf und dessen Parität, „Validate repaired video and OpenCV runtimes and measure **generated** ONNX precision/thread tradeoffs“ (`4fea816`) nennt die Grenze im Titel.
- **Zusatz (GP-03, klein):** Für beide v2-Experimente gibt es **keine v1 im öffentlichen Repo** (`git log --all -- '…/t12_generated_scene_cascade_v1.py' '…/t03_t04_generated_comparison_v1.py'` ist leer) und keinen RESUME-Eintrag dazu. Die Zusicherung „no threshold optimization on this evaluation“ (`t12…v2.py:38`) ist damit nicht prüfbar; die Schwellen (0,18; 0,30; 0,12; 0,08; 0,10; 0,09) haben keine genannte Herkunft. *Vorschlag Zusatz zu N-03:* „Vorgängerfassungen und Herkunft der Schwellen sind nicht öffentlich; ob auf denselben erzeugten Fällen abgestimmt wurde, ist nicht prüfbar.“

## 5. N-02 Produktbezug

**Urteil: bestätigt mit Korrektur.** Zählung und OCR-Aussage stimmen; „analysiert keine Videos“ ist zu absolut, die Stufe „hoch“ und das Abnahmekriterium sind nicht fair begründet. Schwere: **mittel**.

- **Zählung:** 23 neue Tasks = 11 Infrastruktur + 7 T07 + 2 T03/T04 + 1 T12 + 1 T02 + 1 Tor-Regression (`git diff --name-only --diff-filter=A 0ad28ea c8d1e70 -- …/tasks/`). Stimmt.
- **Texterkennung:** `I/App/Albumist/Platform/VisionAnalyzer.swift:383` `RecognizeTextRequest()`, `.accurate`, Sprachen `de-DE` und `en-US` (`:384-386`). Stimmt. Zusatz, der den Befund stützt: Text wird nur für Bildschirmfotos und dokumentartige Bilder gelesen, nie für Videos (`I/Sources/AlbumistCore/Analysis/AnalysisContracts.swift:254-258`); historische Fraktur-Zeitungen liegen damit auch inhaltlich weit vom Produkt.
- **Nah-Duplikate:** Stimmt. `VisionAnalyzer.analyzeContent` (`:329-354`) liefert Labels, Ästhetikwert und Nützlichkeitsbild, aber keinen Feature-Print; `VNGenerateImageFeaturePrintRequest` steht nur in einer Testsonde (`I/App/AlbumistTests/FilmProof/FilmProofTests+Probes.swift:43`). Genauer als im Bericht: Nicht-Ziel laut `I/docs/PRODUCT_SPEC.md:41` ist „Duplikate löschen“; eine Erkennung visueller Nah-Duplikate gibt es schlicht nicht. Der Vertrag hält das Feld `featurePrint` bereits vor (`AnalysisContracts.swift:171`, Anforderung in `I/Sources/AlbumistEngine/AnalysisPipeline.swift:1192`).
- **Videos, Korrektur:** `VisionAnalyzer.swift:330`: `guard asset.kind == .image || asset.kind == .video`. Die App klassifiziert bei Videos das **Vorschaubild** (Labels, Ästhetik); sie lädt keine Videodaten (`I/docs/AI_PIPELINE.md:20`) und hat keine Bild-für-Bild- oder Schnittanalyse (kein `AVAssetReader`, `AVAssetImageGenerator` oder Video-Prozessor im App-Code). *Vorschlag:* „… und analysiert Videos nur über ihr Vorschaubild, nicht über die Zeit.“ Dieselbe Ungenauigkeit steht in M-17 („App analysiert keine Videos“) und in Phase A, Zeile T12 (dort nicht zu ändern, aber im Nachtrag zu vermerken).
- **T04, Korrektur zu `24`, Abschnitt G:** „T03/T04: Nah-Duplikate sind im Produkt ein Nicht-Ziel; bis Version 1.1 zurückstellen“ wirft T04 mit T03 zusammen. T04 (technische Qualität) hat Produktbezug: `CalculateImageAestheticsScoresRequest` für Titelbilder und Nützlichkeitsbilder (`VisionAnalyzer.swift:348`); Phase A nennt dafür selbst die fehlende Validierung (04_suites, Zeile T04). *Vorschlag:* „T03 zurückstellen; T04 nur zusammen mit F2 (Apples Ästhetikwert) weiterführen.“
- **Fairness gegenüber T01–T14:** Der Plan des Eigentümers verlangt genau diese Arbeit: `ORACLE_RESEARCH_OFFENSIVE_20261213.md:33` „Alle T01–T14 bedarfsgerecht voranbringen, insbesondere automatisierte Medienqualifizierung, OCR-Routing, Video-/Filmanalyse, Hybridmethoden, unabhängige Referenzen“, und `RESUME_CURRENT.md:178` „Owner approved direct acceleration across T01–T14“. Belegt ist die Verteilung der Tasks und der Abstand zum Produkt 1.0; dass das ein Mangel „hoch, P1“ ist, ist eine **Bewertung des Auditors**, die an der offenen Entscheidung E-2 hängt. Drei weitere Punkte fehlen: (a) Auf der Linux-ARM-VM lassen sich F2 und E-3 gar nicht bearbeiten (Apple Vision läuft dort nicht), B-02 braucht zuerst eine Entscheidung; die Offensive konnte dort von den genannten Hebeln nur F1 und B-04 angehen. (b) Das Testguthaben verfällt ohnehin; knapp sind Aufmerksamkeit, Starts des Runners (GP-01) und Zeit, nicht Geld. (c) „Keiner bearbeitet … B-04“ widerspricht `23` (B-04 „teilweise adressiert“ durch M-16): Paketmanifest und Index-Wiederherstellung betreffen B-04, wenn auch nur am Rand.
- **Vorschlag Einstufung:** „Risiko oder Lücke (Bewertung des Auditors auf belegter Verteilung), mittel, P2; Entscheidungsvorlage E-14.“ **Vorschlag Abnahmekriterium** statt der Quote „7 von 10“: „Jeder neue Arbeitsauftrag nennt die Produktfrage oder den Befund, dem er dient, und die Umgebung, in der die Frage beantwortbar ist (Linux-VM: F1, B-04; macOS: F2, E-3; Eigentümer: B-02).“

---

## 6. N-06, N-07, N-08 und NS-01 bis NS-05

### N-06 Publikationscode kopiert, Sperrfehler per Konvention behoben
**Urteil: bestätigt.** Schwere der Ergänzung: klein.
- 99 Task-Skripte, 95 mit `porcelain.push`, 4 ohne (`private_channel_probe.py`, `private_poll_interval.py`, `userspace_tools.py`, `worker_permissions_probe.py`); am alten Pin waren es 76 Skripte (eigene Zählung mit `ls`, `grep -l`, `git ls-tree`).
- Fehlerursache am Code bestätigt: `t07_ocr_adaptive_cached_v1.py:145-146` fordert `telemetry.lock` blockierend an (`fcntl.LOCK_EX`), während `private_task_runner.py:57-59` sie hält; Exit 124 ist der Abbruch durch `timeout 180` (`private_task_runner.py:79`; Start 17:54:04, Ende 17:57:04 laut `RESUME_CURRENT.md:142`). Behebung nur als Kommentar in der Folgetask (`t07_ocr_adaptive_recover_v2.py:194`); Runner unverändert.
- **GP-04 (neu, klein), stützt N-06:** Der kopierte Publisher trägt falsche Beschriftungen in den privaten Belegkanal. Drei Tasks ohne Bezug zu OCR-Quellen veröffentlichen ihre Abschlussquittung mit der Commit-Nachricht „Private independent OCR source metadata preflight“: `automated_gate_regression_v1.py:26` (die Quittung, auf die sich die Integration N-01 stützt), `t03_t04_generated_comparison_v2.py` und `t03_t04_robustness_bundle_v1.py` (jeweils in `publish()`; dazu das Präfix `ocr-source-metadata-` für das Arbeitsverzeichnis). *Vorschlag Zusatz zu N-06:* „Beleg für die Folgen der Kopien: drei Quittungen tragen die Commit-Nachricht einer fremden Task.“

### N-07 Werkzeugausbau ohne Abnehmer
**Urteil: bestätigt mit Korrektur (klein).** Zahlen stimmen (`RESUME_CURRENT.md:172`: 10 Umgebungen, 904 Zuordnungen, 363 Archive, 685.138.344 Byte = 685,1 MB = 653,4 MiB; frei 47,1 → 39,025 GiB; drei Fassungen Werkzeugkette, drei Berlin, zwei Laufzeitprüfung; „use existing compute, no additional unnecessary software“ in `:178`). Korrektur: „ohne benannten Abnehmer“ gilt für **sieben** der zehn Umgebungen. `video-env` nutzt `t12_generated_scene_cascade_v2.py:9`, `vision-env` nutzen `t12…:10`, `t03_t04_generated_comparison_v2.py:7` und `t03_t04_robustness_bundle_v1.py:7`, `inference-env` nur die Messung in `oracle_offensive_runtime_validation_v2.py`. Ohne Abnehmer unter den Tasks: Bild, PDF, Analytik, scikit-learn/Optuna, PyTorch, Polars, Memray (`grep -l` über alle Tasks). *Vorschlag:* „… für sieben von zehn Umgebungen gibt es keinen Abnehmer.“

### N-08 „verified“ und private Hashes
**Urteil: bestätigt mit Korrektur (klein).**
- 99 Einträge, 92 „verified“, 7 „blocked“: `RESUME_CURRENT.md:181`. Stimmt.
- **Zahlenfehler:** Es sind **138** verschiedene 40-stellige Hashes, nicht 136, und **75** nicht in den beiden öffentlichen Repos, nicht 73. Das Skript `pins_pruefen.py:13` übersieht Hashes, die ohne Leerzeichen an ein Wort mit hexadezimalem Endbuchstaben stoßen: „Queue539c30824682424c6e379f7368f93f57af87dac9“ (`RESUME_CURRENT.md:166`) und „Queue73894f1cc0dbd143676145bd084b4da5925de5d2“ (`:151`). Eigene Zählung (`/tmp/gp_scripts/pins_gp.py`, 41-stellige Folgen aufgelöst): 63 öffentlich (31 Research-Commits, 30 Research-Blobs, 2 iOS-Commits; stimmt), 75 nicht öffentlich (15 als commit, 33 als blob bezeichnet, 27 ohne diese Bezeichnung). Einer der 75 ist keine private Angabe, sondern die öffentliche Hugging-Face-Revision `ff6c9d603c72…` (`:178`), hier nicht prüfbar. Betroffen: `21` (N-08), `24` (Rahmentabelle „73 von 136“, Abschnitt D), `25` (Abschnitt 5).
- 30 von 30 Tripeln aus Commit, Pfad und Blob: unabhängig nachgerechnet (`/tmp/gp_scripts/tripel_gp.py`): 23 automatisch, 7 über den jeweils nächstgenannten Commit; alle stimmen.
- **Zusatz, stützt N-08:** Seit dem Einfrieren kamen 16 Einträge ins private Register (83 → 99), alle „verified“; „blocked“ blieb bei 7 (`:136` bis `:181`, in `:178` „7 historical blocked“). Im selben Zeitraum endeten mindestens sieben Tasks fehlgeschlagen, blockiert oder nur teilweise: adaptive OCR v1 (Exit 124, `:142`), Werkzeugkette v1 (keine Installation, `:154`), Werkzeugkette v2 und Laufzeitprüfung v1 (Status `…_PARTIAL_OR_BLOCKED`, festgehalten in `oracle_offensive_dispatch_backup_v1.py:13,15`), Erweiterung (PARTIAL, `:166`), Berlin v1 (BLOCKED) und v2 (HTTP 406, `:181`). `:157` sagt selbst, es seien nur die gelungenen Läufe nachgetragen worden. Die Quote „92 von 99“ sagt deshalb nichts über die Erfolgsrate. *Vorschlag Zusatz:* „Das Register nimmt seit dem Einfrieren nur gelungene Läufe auf; gescheiterte und teilweise Läufe fehlen. Die Quote ist keine Erfolgsrate.“

### NS-01 Protokoll für die unabhängige OCR-Prüfung
**Urteil: bestätigt mit Korrektur (klein).** Die genannten Eigenschaften stehen im Dokument (`research/datasets/T07_INDEPENDENT_OCR_PROTOCOL_20261213.md:9-13, 19, 22-24`). „Vorregistriert“ ist zu stark: Das Dokument nennt sich „pre-data-access candidate“ (`:1`) und „not final execution manifest“ (`RESUME_CURRENT.md:175`); Startwert, Zahl der Wiederholungen, Auswertungscode und Stichprobenumfang sind ausdrücklich noch festzulegen (`:23`). *Vorschlag Titel:* „Entwurf eines Protokolls für eine unabhängige OCR-Prüfung, vor dem Datenzugriff festgehalten.“ Der Gegenstand ist deutsche Fraktur in historischen Zeitungen (`:6`), siehe N-02.

### NS-02 Lieferkette der Werkzeuge
**Urteil: bestätigt mit Korrektur (klein).** Zeilen stimmen (`oracle_offensive_toolchain_v3.py:10` Micromamba-SHA256, `:13` URL-Muster, `:56-59` Umleitung, `:74` Hash-Form, `:75` nur CPU, `:105`, `:139`). Dritte Restschwäche fehlt: Versionen und Archiv-Hashes sind **nicht im geprüften Quelltext festgelegt**; `GROUPS` nennt nur Paketnamen (`:16`; `oracle_offensive_toolchain_v2.py:15`; `oracle_offensive_extension_v1.py:16`), der Solver löst zur Laufzeit auf, und die SHA256 stammen aus derselben Kanalauskunft (`:65`). Die Prüfung sichert die Übertragung, nicht die Herkunft; welche Fassungen installiert wurden, steht nur im privaten Paketmanifest. *Vorschlag Zusatz:* „… Versionen und Hashes werden zur Laufzeit vom selben Kanal bezogen, nicht im Quelltext gepinnt.“ „Saubere Lieferkette“ besser „sorgfältig geprüfte Downloads“.

### NS-03 Netzzugriff für Referenzen
**Urteil: bestätigt.** `t07_berlin_reference_structure_v3.py:10-14` (feste URLs, Größe 813.883, MD5), `:20-21` und `:22` (keine Umleitung außer auf die drei festen Adressen), `:62-64` (kein DTD), `:100` (nur XML); `t07_independent_reference_metadata_v1.py:8-13` (feste Liste: ein HEAD, vier GET), `:24-25` (keine Umleitung). Hinweis: v3 lädt das Referenzarchiv mit den Transkriptionen (813.883 Byte) tatsächlich herunter; „nur Metadaten und XML, keine Bilder“ trifft zu. MD5 ist die Prüfsumme des Herausgebers; die Task hält zusätzlich SHA256 fest (`:175`).

### NS-04 Ehrliche Einträge, stimmige Kennzahlen
**Urteil: bestätigt mit Korrektur (klein).** Nachgerechnet: 7.451 / 51.948 = 14,3432 %; 5.600 / 51.948 = 10,7800 %; 1.552 + 1.667 = 3.219 Aufrufe; 139,6828 / 129,7509 = +7,654 %; F1 = 384 / 404 = 0,950495; TN = 496 − 20 = 476; T12-F1 1,0 / 0,9231 / 0,8 / 0,5556 / 0,0421; 370 + 333 + 201 = 904. **Eine Abweichung:** `RESUME_CURRENT.md:157` nennt „Relative CER reduction 24.8436%“; aus 7.451 und 5.600 folgt 24,8423 % (auch aus den gerundeten Raten 24,8424 %). `:145` nennt „~24.84%“. Der Erstprüfer hat auf vier Stellen gerechnet und die Abweichung nicht bemerkt. *Vorschlag:* „… arithmetisch stimmig bis auf die relative Minderung in `:157` (24,8436 % statt 24,8423 %, ohne Wirkung).“ „Jede Ergebnisangabe nennt ihre Grenzen“ stimmt für die gelesenen Einträge.

### NS-05 Entwicklungsstatus abgegrenzt
**Urteil: bestätigt.** `automated_input_preflight.py:13` (Status), `:35` (kein Holdout), `:36` (kein Video, kein PDF); `sample_plan.py:56`, `autonomous_runner.py:84`, `specialist_run.py:53` verlangen `PASS_INPUT_GATE_ONLY`; zusätzlich `stage_adapter.py:24` über `validate_gate`. Lokal: 18 / 18 / 16 Tests, 47 zusammen, 20 Kontrollen. Der Unterschied zum alten Stand ist klein und nachvollziehbar (`git diff 0ad28ea c8d1e70 -- …/input_gate.py …/frozen_media_reader.py`: neuer Schalter in `main()`, gleichwertige Hash-Funktion; `verify` unverändert).

## 7. `22_massnahmenstatus.csv`

**Urteil: bestätigt mit Korrektur.** Die Zählung (3 / 2 / 17 / 2 / 1 / 0) stimmt mit der Datei überein. Einzelne Stufen:

| Maßnahme | Stufe des Erstprüfers | Urteil | Vorschlag |
|---|---|---|---|
| M-01 | technisch verifiziert | bestätigt (eigene Tests, Blobvergleich); gilt für Python 3.13 lokal, die Oracle-Ausführung (3.11.18) bleibt Eigenangabe | Zusatz „lokal, nicht auf der Oracle-Laufzeit“ |
| M-07 | ausgeführt laut Eigenangabe | **zu hoch.** v1 BLOCKED, v2 HTTP 406 ohne Archivbytes, v3 offen (`RESUME_CURRENT.md:181`): Die Strukturprüfung selbst hat nie stattgefunden | „implementiert; zwei Ausführungen gescheitert, dritte offen“ |
| M-10, M-12 | ausgeführt laut Eigenangabe | bestätigt, aber „teilweise“ gehört in die Stufe (v1 ohne Installation; Erweiterung 4 von 6) | „ausgeführt laut Eigenangabe (teilweise)“ |
| M-13, M-15 | ausgeführt laut Eigenangabe; „teilweise: Code gelesen“ | bestätigt. Beide Kontrollsätze (12 und 13 erzeugte Fälle) wären lokal nachstellbar gewesen; das ist nicht geschehen (auch von mir nicht, weil der Auftrag nur die Tests der Tore erlaubt) | Hinweis „lokal nachstellbar, nicht nachgestellt“ |
| M-17 | ausgeführt laut Eigenangabe | bestätigt; „App analysiert keine Videos“ korrigieren (Abschnitt 5) | – |
| M-21, M-22 | ausgeführt laut Eigenangabe; „implementiert: ja“ | öffentlich gibt es dafür keinen Code; „implementiert“ ist ebenfalls nur Eigenangabe | Spalte „implementiert“: „laut Eigenangabe“ |
| M-02 bis M-06, M-08, M-09, M-11, M-14, M-16, M-18 bis M-20, M-23 bis M-25 | wie Datei | bestätigt (M-19, M-20: `:181` „all 3 new terminals pending“) | – |

Zu niedrig eingestuft ist nichts. „Wissenschaftlich validiert: 0“ stimmt.

## 8. `23_phase_a_befundstatus.csv`

**Urteil: bestätigt mit Korrektur (mittel).** 26 der 30 Zeilen sind belegt. Vier nicht:

| Befund | Status des Erstprüfers | Urteil | Vorschlag |
|---|---|---|---|
| B-04 | verschärft, teilweise adressiert | „verschärft“ ist mit dem Datumswiderspruch nicht belegt (Abschnitt 1); erstmals gibt es einen Plan mit Abnahme. Verschärft wird B-04 durch GP-01 (Startbudget) | „teilweise adressiert (Plan mit Abnahme, Paketmanifest); Termin knapp; neu: Startbudget des Runners (GP-01)“ |
| B-11 | gestützt | „Breite statt Fokus“ belegt die Hypothese (Pflichtumfang mit kostenloser Rechenleistung nicht erreichbar) nicht. Stützend ist nur ein Punkt: Deepnote ohne GPU (`RESUME_CURRENT.md:163`); Kaggle ist ungeprüft | „leicht gestützt (ein Datenpunkt), weiter Hypothese“ |
| B-12 | teilweise adressiert | B-12 betrifft die Tore; die sind unverändert und lehnen Video und PDF weiter ab (`automated_input_preflight.py:36`). Installierte Werkzeuge sind nur eine Voraussetzung | „unverändert; Voraussetzung geschaffen (Werkzeuge installiert, an erzeugten Dateien geprüft)“ |
| B-24 | teilweise adressiert (nur T07-Referenzen) | **Fehlzuordnung.** B-24 betrifft die Rechte der Modell- und Methodenkandidaten im Pool (Phase A: `owner_expanded_candidate_pool.json`, 390 offen), nicht die Lizenzen von Datensätzen | „unverändert“; die Lizenzlage der T07-Referenzen als eigener Hinweis bei M-05 |

Dazu ein innerer Widerspruch: `24`, Abschnitt A, nennt B-04 „unbearbeitet“, Abschnitt F und `23` nennen ihn „teilweise adressiert“.

---

## 9. `24_gesamtbericht_masterplan.md`

**Urteil: bestätigt mit Korrektur (mittel).** Das Gesamtbild trägt (nichts wissenschaftlich validiert; App und Medienzweig unverändert; Einträge im RESUME benennen ihre Grenzen). `20_delta_inventar.csv` enthält alle 46 Commits und 37 Dateien (eigener Abgleich mit `git rev-list` und `git diff --name-only`). Phase A ist unverändert: `sha256sum -c SHA256SUMS` meldet alle Dateien OK, die Prüfsumme der Datei selbst ist `2f09436d…f46660` wie angegeben. Die Schlussfolgerungen leiten **keine** wissenschaftliche Gültigkeit aus Softwarekontrollen oder erzeugten Daten ab; im Masterplan droht das aber an zwei Stellen (Punkte 9 und 12).

| Nr. | Stelle in `24` | Fehler oder Schwäche | Vorschlag im Wortlaut | Schwere |
|---|---|---|---|---|
| 1 | Rahmentabelle, „14 neue Einträge“ | Es sind 16 (`git diff -U0 0ad28ea c8d1e70 -- governance/RESUME_CURRENT.md \| grep -c '^+###'` → 16; 48 neue Zeilen, `:134-181`) | „16 neue Einträge“ | klein |
| 2 | Rahmentabelle und Abschnitt D, „73 von 136“ | 75 von 138 (Abschnitt 6, N-08) | „75 von 138 … nicht in den öffentlichen Repos (einer davon eine öffentliche Hugging-Face-Revision)“ | klein |
| 3 | Abschnitt A, Tabelle, „IaC endet 06.01. 22:59 UTC“ | IaC beendet nichts (Abschnitt 1) | siehe Abschnitt 1, Korrektur 2 | mittel |
| 4 | Abschnitt A, „Die vier Blocker … sind unbearbeitet“ gegen Abschnitt F, B-04 „teilweise adressiert“ | innerer Widerspruch | „… sind nicht gelöst; für B-04 gibt es jetzt einen Plan und ein Paketmanifest“ | klein |
| 5 | Abschnitt A, „ein Merge ohne CI gegen die eigene Regel“ | „ohne CI“ entspricht der Vorgabe des Eigentümers (Abschnitt 2) | siehe Abschnitt 2, Korrektur 2 | klein |
| 6 | Abschnitt B, „42 die Offensive (17:52 bis 19:10 UTC)“ | Die ersten vier dieser Commits (`bc526fd`, `4d2cbe9`, `e6a720b`, `90a45cc`, 17:52–17:58 UTC) gehören zur „Post-audit-freeze parallel development“; der Offensivplan `3a26ac4` stammt von 18:09 UTC | „42 nach dem Einfrieren (17:52 bis 19:10 UTC), davon 38 ab dem Offensivplan (18:09 UTC)“ | klein |
| 7 | Abschnitte D und H, N-05 und „FRIST 20.12.2026“ | Widerspruch überzeichnet; 20.12. ist eine Empfehlung; Ortszeit fehlt (Abschnitt 1) | „Empfehlung: Sicherung und Wiederherstellung so früh wie möglich; belegte Frist 06.01.2027, 23:59 MEZ (22:59 UTC)“ | mittel |
| 8 | Abschnitt G, Widersprüche (3) und (4) | (3) missverständliche Kurzform statt Widerspruch (Abschnitt 3); (4) nur ein Commit-Titel trifft (Abschnitt 4) | (3) „missverständliche Kurzform ‚authenticated … gates‘“; (4) „Commit-Titel ‚real precision benchmarks‘ (`be1e8df`)“ | klein |
| 9 | Abschnitt G, „OCR: Apples `RecognizeTextRequest` gegen Tesseract auf den unabhängigen Referenzen … produktnah und unabhängig zugleich“ | Die Referenzen sind historische Zeitungen in Fraktur und Antiqua (BnL vor 1878, Berlin). Die App liest Text nur auf Bildschirmfotos und dokumentartigen Bildern, mit Deutsch und Englisch (`I/…/VisionAnalyzer.swift:383-386`, `I/…/AnalysisContracts.swift:254-258`); Phase A nennt als fehlenden Nachweis die „Erkennungsrate auf echten Bildschirmfotos und Dokumenten“ (04_suites, T07). Produktnah wäre nur der Motor, nicht das Material | „OCR: Apples Motor auf rechtlich und datenschutzrechtlich geklärten Bildschirmfotos und Dokumenten (Produktbereich); historische Fraktur nur, wenn E-2 T07 in dieser Form behält. Ein Lauf auf macOS ist Stellvertreter für das iPhone.“ | mittel |
| 10 | Abschnitt G, „T03/T04: Nah-Duplikate sind im Produkt ein Nicht-Ziel; bis Version 1.1 zurückstellen“ | T04 hat Produktbezug; Phase A (E-2) nennt T03 und T12, nicht T04; Nicht-Ziel ist „Duplikate löschen“ (Abschnitt 5) | siehe Abschnitt 5 | klein |
| 11 | Abschnitt G (a) und Phase 2, macOS-Runner | Zwei Punkte fehlen: Das öffentliche iOS-Repo nutzt bereits gehostete Macs (`runs-on: xcode-27`, 16 Jobs; Abbild `xcode-27-arm64` laut `I/.github/toolchain.json`) unter der Regel „keine bezahlten Macs“; das Konto hat aber nur **fünf Macs zugleich** (`I/docs/TESTFLIGHT.md:212`, `:243-244`, `:628`), ein voller Bedienungsdurchgang belegt alle fünf (`:838`). Forschungsläufe auf dem Mac nähmen der Bau-Strecke Kapazität | „Mac-Läufe der Forschung nur kurz, einzeln und außerhalb voller Läufe der App; zuerst ein Kurzbeweis von wenigen Minuten (Regel 8 in `I/CLAUDE.md`); Ergebnis ist ein Stellvertreter, Endprüfung auf dem iPhone (Phase A, B-10)“ | mittel |
| 12 | Abschnitt H, Phase 2, Abnahme „vorab festgelegte Kennzahlen mit Intervallen“ für F1, F2 und OCR gemeinsam | Mischt Evidenzklassen: F1 mit synthetischen Szenarien ist eine Softwarekontrolle (Intervalle beschrieben nur den Generator); F2 auf dem macOS-Runner ist eine Ersatzmessung. Genau das verbietet N-03 für erzeugte Daten | „F1: Regelprüfung an erzeugten Szenarien als Linux-Kerntest im iOS-Repo, Stufe ‚technisch verifiziert‘, keine Trefferquote; F2 und OCR: Kennzahlen mit Intervallen nur auf zugelassenen echten Daten, macOS als Stellvertreter gekennzeichnet; ‚wissenschaftlich validiert‘ erst nach Messung auf dem iPhone oder unabhängigem Holdout“ | mittel |
| 13 | Abschnitt H, „Alle Schritte 0 EUR“ | Für drei Schritte nicht belegt oder an Bedingungen geknüpft: (a) Push-CI ist auf Linux im öffentlichen Repo kostenlos, widerspricht aber der Vorgabe „Keine … neuen CI- oder Automationsdienste“ (Plan `:14`) und braucht deren Änderung durch den Eigentümer; (b) Sicherungsziel und Weg sind nicht benannt (GP-02); (c) „Verkleinerung auf eine Always-Free-Form“ ist eine ungeprüfte Annahme (Formwechsel, Kapazität, Bedingungen nach Testende; hier nicht prüfbar) | je Schritt „0 EUR unter der Annahme …“ ergänzen; (c) als Prüfauftrag an der Primärquelle | mittel |
| 14 | Abschnitt H, Phase 1, „Publisher im Runner“ und „signierte Freigaben“ | Umbau des Runners bei 24 Tagen Restlaufzeit und höchstens 31 verbleibenden Starts (GP-01); sinnvoll nur, wenn der Kanal nach dem 06.01. weiterläuft | Reihenfolge: zuerst E-4 (Weiterbetrieb ja oder nein), dann Umbau; bis dahin nur Startbudget und Sicherung | mittel |
| 15 | Abschnitt H, Spalte „Zeitraum“ („bis 16.12.“, „bis 20.12.“, „bis 03.01.“) | Feste Zieltermine; die Projektregel lässt nur Schätzungen zu, Termine setzt der Eigentümer (`I/CLAUDE.md`, „Nie“: „Termine als Ziel setzen“). Phase 2 hängt zudem an offenen Entscheidungen (E-1, E-2, E-3) | Spalte „Reihenfolge und Schätzung“ mit „frühestens / spätestens“; einzige feste Marke 06.01.2027, 23:59 MEZ | klein |
| 16 | Abschnitt H, „GO Entwicklungsarbeit am Tor und am OCR-Protokoll“ gegen N-02 und „STOP weitere … Breite“ | Das OCR-Protokoll betrifft Tesseract auf Fraktur, also genau die Arbeit, die N-02 als produktfern einstuft | „GO für das Tor; OCR-Protokoll nur, wenn E-2 T07 in dieser Form behält“ | klein |
| 17 | Abschnitt G, „Bessere Alternativen“, T12 mit TRECVID | Kein Vorschlag des Auditors: steht bereits in `research/datasets/INDEPENDENT_REFERENCE_CANDIDATES_20261213.md:15-18` und `RESUME_CURRENT.md:169` | als „vom Eigentümer bereits vorgesehen“ kennzeichnen | klein |
| 18 | Abschnitt H, fehlt | Startbudget des Runners (GP-01) und Vervollständigung des Registers um gescheiterte Läufe (Abschnitt 6, N-08) | in Phase 0 aufnehmen | mittel |

Nicht prüfbar: „Auftrag des Eigentümers vom 13.12.2026, 19:22 UTC“ (Rahmentabelle; wäre 20:22 MEZ) und alle Angaben zu Oracle (Karenz, Always Free). Bestätigt über die GitHub-API: iOS-`main` = `cca53fa`, Research-`main` = `c8d1e70`, offene iOS-PRs #121 (Entwurf, 05:55 UTC) und #124 (14:03 UTC), Research-PR #4 offen, zwei Actions-Läufe am 09.12., beide Workflows nur `workflow_dispatch`.

## 10. Übersehene Befunde (Überblick) und Scan der 15 nur per Muster geprüften Tasks

Neue Befunde aus dieser Gegenprüfung:

| ID | Befund | Beleg | Schwere |
|---|---|---|---|
| GP-01 | Journal des Runners auf 128 Starts begrenzt, 97 verbraucht; gefährdet Sicherung und jede weitere Arbeit | Abschnitt 1 | schwer |
| GP-02 | Sicherungsziel: vorhandene Wege (Bucket in `services.tf`, Tailscale) nicht genannt; Sicherungsumfang kollidiert mit der Regel gegen Übertragung personenbezogener Mediendaten | Abschnitt 1 | mittel |
| GP-03 | v2-Experimente (T12, T03/T04) ohne öffentliche v1; Herkunft der Schwellen offen | Abschnitt 4 | klein |
| GP-04 | Falsche Commit-Nachricht in drei Abschlussquittungen durch kopierten Publisher | Abschnitt 6, N-06 | klein |
| GP-05 | Privates Register nimmt seit dem Einfrieren nur gelungene Läufe auf; „92 von 99“ ist keine Erfolgsrate | Abschnitt 6, N-08 | klein |
| GP-06 | macOS-Läufe der Forschung teilen die fünf Macs des Kontos mit der Bau-Strecke der App | Abschnitt 9, Nr. 11 | mittel |
| GP-07 | Zählfehler des Prüfskripts `pins_pruefen.py` (138 statt 136, 75 statt 73) und der RESUME-Einträge (16 statt 14); Abweichung 24,8436 % gegen 24,8423 % im RESUME | Abschnitte 6 und 9 | klein |
| GP-08 | `25_kommandos.md` nennt die Tests mit `-B`; im entpackten Stand liegen aber `__pycache__`-Dateien vom ersten Lauf (19:29:38 UTC, auch für die Testmodule). Der erste Lauf lief also offenbar ohne `-B` und hat im eigenen Arbeitsverzeichnis geschrieben (kein Repo betroffen) | `ls -la --time-style=full-iso S/research/testsuite/master10k/__pycache__` | klein |

Scan der 15 Tasks (eigene Muster über `S/…/tasks/`, dazu gezieltes Lesen von `automated_gate_regression_v1.py` ganz sowie der Netz-, Sperr- und Publikationsteile der übrigen):
- **Netz:** nur in den vom Erstprüfer genannten sechs Dateien; `oracle_offensive_toolchain_v1.py:91-92` folgt Umleitungen und prüft danach das Zielmuster, Größe und SHA256 (bestätigt). Keine weiteren Ziele.
- **Löschen, Prozesse, Rechte:** kein `rmtree`, `os.remove`, `kill`, `sudo`, `systemctl`, `crontab` (nur im Docstring als Ausschluss). Einzige Löschung in den 23 Tasks: `t12_generated_scene_cascade_v2.py:89` entfernt den selbst erzeugten Clip (unbedenklich; im Bericht nicht erwähnt).
- **Schlüssel und Geheimnisse:** keine Schlüssel oder Tokens im Code; alle Tasks nutzen aber `telemetry.SSH` mit dem Deploy-Schlüssel (wie N-06 und B-05).
- **Kosten:** kein Aufruf der OCI-Schnittstellen in den neuen Tasks; `route()` blockiert persönliche Kosten ungleich 0.
- **Fristen:** alle 23 mit `t.DEADLINE`. Acht Tasks starten abgekoppelte Arbeiter (`start_new_session`); dort prüfen Starter und Arbeiter beide, dass die feste Laufzeitgrenze vor der Frist endet, und der Arbeiter läuft unter `timeout` (z. B. `t12_generated_scene_cascade_v2.py:154`, `:173`, `:177`). Sauber gelöst; kein Befund.
- **Datenschutz:** `t02_candidate_evidence_binding_v1.py:9-15, 23-28` liest nur lokale Manifeste mit gepinnten SHA256, keine Bilddaten; Bericht nur Zählungen (bestätigt). Die Referenz-Tasks senden den Projektnamen im User-Agent an Dritte (`…/t07_berlin_reference_structure_v3.py:31`, `…/t07_independent_reference_metadata_v1.py:30`); bei öffentlichem Repo ohne Belang.
- **Falsche Erfolgsmeldungen:** keine gefunden. `automated_gate_regression_v1.py:53` verlangt mindestens 34 Tests ohne Auslassung; die Regression führt nur die drei Testmodule aus, nicht die 20 Kontrollen des alten Tors (`:45`). „SUCCEEDED“ des Starters bleibt bei abgekoppelten Arbeitern nur eine Startquittung (B-05); das RESUME trennt das sauber („launcher SUCCEEDED …, NOT installation success“, `:151`).

---

## 11. Urteile im Überblick

| Prüfpunkt | Urteil | Schwere der Korrektur |
|---|---|---|
| N-05 | bestätigt mit Korrektur: kein belegter Widerspruch, sondern knapper Termin; „IaC endet“ falsch; „einzige Wiederherstellung“ falsch; 20.12. ist Empfehlung; als Nachtrag zu B-04 „mittel“ | mittel |
| N-01 | bestätigt mit Korrektur: Tatsachen stimmen; Auslegung der Regel offenlegen; „ohne CI“ ist kein Regelverstoß | klein |
| N-04 | bestätigt mit Korrektur: Code stimmt; Klasse „Risiko“, nicht „Widerspruch“ | klein |
| N-03 | bestätigt mit Korrektur: T12 belegt und teils nachgestellt; Matrixangabe und Commit-Titel korrigieren | klein |
| N-02 | bestätigt mit Korrektur: Videos werden über das Vorschaubild analysiert; Stufe „mittel“, Bewertung des Auditors; Abnahmekriterium ändern | mittel |
| N-06 | bestätigt | – |
| N-07 | bestätigt mit Korrektur: sieben von zehn Umgebungen ohne Abnehmer | klein |
| N-08 | bestätigt mit Korrektur: 138 und 75 statt 136 und 73; Register nimmt nur gelungene Läufe auf | klein |
| NS-01 | bestätigt mit Korrektur: Entwurf, noch nicht vollständig vorregistriert | klein |
| NS-02 | bestätigt mit Korrektur: Versionen und Hashes nicht im Quelltext gepinnt | klein |
| NS-03 | bestätigt | – |
| NS-04 | bestätigt mit Korrektur: 24,8436 % gegen 24,8423 % | klein |
| NS-05 | bestätigt | – |
| `22` | bestätigt mit Korrektur: M-07 zu hoch; M-10, M-12 „teilweise“; M-21, M-22 „implementiert“ nur Eigenangabe | klein |
| `23` | bestätigt mit Korrektur: B-04, B-11, B-12 umformulieren; B-24 Fehlzuordnung | mittel |
| `24` | bestätigt mit Korrektur: 18 Punkte, davon 8 mittel | mittel |
| E-12 bis E-14 | E-12: Vorgabe aus Plan `:14` nennen; E-13: mit E-8 und Sicherungsumfang verbinden, Startbudget ergänzen; E-14: als Entscheidungsvorlage, ohne Quote | mittel |
| Neu | GP-01 (schwer), GP-02 und GP-06 (mittel), GP-03, GP-04, GP-05, GP-07, GP-08 (klein) | – |

Widerlegt wurde kein Befund im Kern. Nicht prüfbar blieb nichts von den acht N-Befunden; nicht prüfbar sind die unten genannten Punkte.

## 12. Ungeprüft oder nicht prüfbar

- Alle privaten Belege (Log-Repository, Quittungen, Register, Paketmanifest, Belegindex): nicht eingesehen. Jede „ausgeführt“-Angabe bleibt Eigenangabe; Ausnahme ist der eigene Nachbau von drei T12-Armen auf der verlustfreien Hälfte.
- Angaben zu Oracle (Ende des Testzeitraums, 30 Tage Karenz, Always Free, kostenloser Objektspeicher, Formwechsel, ob der Bucket aus `services.tf` existiert) und zu GitHub (Preise und Grenzen für Macs): keine Netzziele außer der GitHub-API erlaubt; nur projektinterne Belege genutzt.
- Zeitpunkt und Wortlaut des Eigentümerauftrags (19:22 UTC) und alle Eigentümerzitate im RESUME.
- `20_delta_inventar.csv`: nur Vollständigkeit geprüft, nicht Kategorie, Prüfstatus und Detail je Zeile.
- `22`: die Zeilenangaben zu M-03 und M-04 (`t07_ocr_adaptive_cached_v1.py:22-49, 88-97`; `t07_ocr_live_cascade_v1.py:94-100, 153`) nicht nachgelesen.
- Von den 15 nur per Muster geprüften Tasks ganz gelesen: `automated_gate_regression_v1.py`; in Teilen: `t03_t04_robustness_bundle_v1.py`, `oracle_offensive_toolchain_v1.py` (Download), `t07_independent_reference_metadata_v1.py` (Netz), `t07_ocr_adaptive_cached_v1.py` (Sperre), `oracle_offensive_runtime_validation_v2.py` (ONNX). Weiter nur per Muster: `oracle_offensive_controls_v1.py`, `oracle_offensive_extension_v1.py`, `oracle_offensive_runtime_validation_v1.py`, `oracle_offensive_toolchain_v2.py`, `oracle_portable_runtime_manifest_v1.py`, `oracle_software_inventory_v1.py`, `oracle_worker_reconcile_v1.py`, `t07_berlin_reference_structure_v1.py`, `…_v2.py`.
- Die Kontrollsätze der Tasks (`--selftest`) wurden nicht ausgeführt, weil der Auftrag nur die Tests der Tore erlaubt.
- Die drei Audit-Dokumente und `INDEPENDENT_REFERENCE_CANDIDATES_20261213.md` nur überflogen.
- T12: Kanten-Arm, voller Hybrid-Detektor und die x264-Hälfte nicht nachgestellt. T03/T04: nichts nachgestellt (OpenCV fehlt lokal).
- iOS: nur die drei Aussagen aus N-02 (Texterkennung, Nah-Duplikate, Videos) und die Mac-Angaben aus `docs/TESTFLIGHT.md`; sonst nichts.
- Phase A selbst nicht erneut geprüft, nur als Bezug gelesen (Unversehrtheit über `SHA256SUMS` bestätigt).

## 13. Gesamteinschätzung

Die Delta-Prüfung des Erstprüfers ist in den Tatsachen verlässlich: Alle acht Befunde halten im Kern, die Quellpins, Zählungen und Kennzahlen stimmen bis auf kleine Zählfehler, und nirgends wird aus Softwarekontrollen oder erzeugten Daten eine wissenschaftliche Gültigkeit behauptet. Überzeichnet sind zwei Einstufungen (N-05 als belegter Widerspruch und zweiter hoher Befund neben B-04, N-02 als hoher Mangel statt als Entscheidungsvorlage), vier Statuszeilen zu Phase A sind nicht belegt, und der Masterplan nennt für Sicherung, macOS-Läufe und Push-CI weder den Weg noch die Bedingungen, unter denen sie ohne Kosten und ohne Konflikt mit eigenen Vorgaben machbar sind. Wichtigster neuer Punkt ist das Startbudget des Runners (128 Journaleinträge, 97 verbraucht): Es begrenzt die restliche Arbeit auf der VM härter als das Datum und gehört vor jeder weiteren Breite in den Plan.


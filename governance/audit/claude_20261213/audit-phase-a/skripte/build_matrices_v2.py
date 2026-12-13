import csv, json, os, re, collections
OUT='/mnt/project-files/audit-phase-a'
inv=list(csv.DictReader(open('/home/claude/audit_work/out/tree_inventory.csv')))
R_V={'governance/METHODIK.md','governance/REVIEWED_SAMPLE_PLAN.md','governance/TEST_ARCHITECTURE_CONTRACT.md','governance/CAMPAIGN_10K.md',
 'governance/CAMPAIGN_30K_EXTENSION.md','governance/ARCHITECTURE_CAMPAIGN.md','governance/ADAPTIVE_FUSION_RESEARCH_PROTOCOL.md','governance/ROADMAP.md',
 'research/testsuite/master10k/input_gate.py','research/testsuite/master10k/sample_plan.py','research/testsuite/master10k/coverage_launch_gate.py',
 'research/testsuite/master10k/autonomous_runner.py','research/provider/oci_trial_master_v1/private_task_runner.py'}
R_T={'research/testsuite/master10k/stage_adapter.py':'Z.1-40','research/testsuite/master10k/validate_expanded_coverage.py':'Z.43',
 'research/testsuite/master10k/extract_approved.py':'Muster: Pins','research/testsuite/master10k/model_weight_review_20261211.md':'Anfang',
 'research/provider/oci_trial_master_v1/worker_budget_guard.py':'Z.1-30','research/provider/oci_trial_master_v1/main.tf':'Muster: shape/region',
 'research/datasets/README.md':'Z.1-60','research/testsuite/master10k/privacy_review_authenticated.py':'Muster: HMAC','research/testsuite/master10k/campaign_runner.py':'Muster: Status',
 'research/datasets/abo/README.md':'vollständig','research/datasets/mdn-video/README.md':'vollständig',
 'research/provider/oci_trial_master_v1/install_telemetry.sh':'Z.6, 40-44 (Hauptprüfer nachgeprüft)',
 'research/provider/oci_trial_master_v1/install_private_channel.sh':'Z.4, 23, 29 (Hauptprüfer nachgeprüft)',
 'research/provider/oci_trial_master_v1/tasks/mission_control_tailscale_prepare_v2.py':'Z.50, 72 (Hauptprüfer nachgeprüft)',
 'research/provider/oci_trial_master_v1/tasks/mission_control_install_v1.py':'Z.90-91, 99, 118 (Hauptprüfer nachgeprüft)',
 'research/testsuite/master10k/runner_30k_threshold_receipt.json':'runner_sha256 gegen gepinnten Runner geprüft',
 'governance/RESUME_CURRENT.md':'AUSNAHME: nur Diff-Zeilen der Commits 0ad28ea und f8fd8da (Start- vs. Abschlussbeleg)'}
R_G={'governance/RECOVERY_PLAN_30K.md':'Gegenprüfer: Beschaffungsplan, kein Wiederherstellungsplan','research/provider/oci_trial_migration_preflight.py':'Gegenprüfer: lesende Kapazitätsabfrage',
 'research/testsuite/master10k/runner_30k_threshold_controls.py':'Gegenprüfer: Z.30'}
R_M={'governance/roadmap.json','research/testsuite/coverage.json','research/testsuite/master10k/expanded_test_coverage.json',
 'research/testsuite/master10k/owner_expanded_candidate_pool.json'}
R_Z_PREFIX=('governance/history/','governance/independent_data_audit/')
R_Z={'governance/QUICK_RESUME.md','governance/APP_INTEGRATION_MASTERPLAN.md','STATUS.md','governance/Albumist_NEUER_CHAT_BX290.md',
 'governance/CHAT_KONTINUITAET_BX290.md','governance/RESUME_BX290.md','governance/CURRENT_STATE.json'}
M_V={'research/testsuite/master10k/automated_media_evidence.py','research/testsuite/master10k/automated_input_preflight.py',
 'research/testsuite/master10k/automated_input_preflight_test_receipt.json','research/testsuite/master10k/automated_media_evidence_test_receipt.json'}
M_X={'research/testsuite/master10k/test_automated_media_evidence.py','research/testsuite/master10k/test_automated_input_preflight.py',
 'research/testsuite/master10k/test_automated_input_cli.py','research/testsuite/master10k/input_gate_controls.py'}
I_V={'README.md','CLAUDE.md','SECURITY.md','STATUS.md','docs/PRODUCT_SPEC.md','docs/ARCHITECTURE.md','docs/PRIVACY.md','docs/AI_PIPELINE.md','docs/ROADMAP.md',
 '.github/ui-report-only.json','.github/ui-evidence-unreadable.json','App/Albumist/Resources/PrivacyInfo.xcprivacy'}
I_T={'App/Albumist/Platform/PhotoKitLibrary.swift':'Z.600-720, 760-890 + Funktionsliste','Sources/AlbumistCore/Execution/ChangeExecutor.swift':'Z.735-830, 1225-1300',
 'Sources/AlbumistCore/Planning/ChangePlan.swift':'Z.18-40','App/Albumist/Platform/SamplePhotos.swift':'Z.225-300','Sources/AlbumistCore/Samples/SampleLibrary.swift':'Z.274-298',
 'App/Albumist/Platform/SystemServices.swift':'Muster: CLGeocoder','.github/workflows/asc-feedback.yml':'Z.1-100, Muster','.github/workflows/codeql.yml':'Muster',
 '.github/deprecations.json':'Muster','.github/toolchain.json':'Anfang','App/project.yml':'Muster: Info.plist','docs/TEST_COVERAGE_MAP.txt':'Kopf',
 'docs/TEST_PLAN.md':'nur Überschriften','.github/feedback-recipient.pem':'nur Kopfzeile (Zertifikat)','.github/station-proof-key.pem':'nur Kopfzeile (öffentlicher Schlüssel)',
 'docs/KNOWN_LIMITATIONS.md':'Überschriften; Z.149-175, 256-267, 397-404, 471-534','docs/DECISIONS.md':'nur Suche: Z.132, 135, 139, 159 (E30-16, E30-17, E30-21, E30-40)',
 'App/Albumist/App/Shortcuts.swift':'Z.1-40','App/AlbumistUITests/AccessibilityUITests.swift':'Z.1-40, 650-675, 965-985',
 'App/Albumist/Platform/VisionAnalyzer.swift':'Muster: Vision-APIs, Revision (Z.348)','Sources/AlbumistCore/Domain/MediaAsset.swift':'Muster: burstIdentifier (Z.46, 64)',
 'App/AlbumistTests/FilmProof/FilmProofTests+Probes.swift':'Muster: FeaturePrint (Z.43)','Sources/AlbumistEngine/AnalysisPipeline.swift':'Muster: labelsVersion (Z.295)',
 'App/Albumist/Map/World/Film/FilmPictures.swift':'Muster: Saliency (Z.356)','App/Albumist/Platform/Purchases.swift':'Muster: Verifizierung, Testfreischaltung',
 'App/Albumist/Platform/UITestSupport.swift':'Muster: #if DEBUG'}
I_G={'.github/scripts/ui_evidence.py':'Gegenprüfer: Z.397-401, 425','App/AlbumistUITests/DeviceConditionUITests.swift':'Gegenprüfer: test03',
 'Tests/AlbumistEngineTests/DeviceConditionRunTests.swift':'Gegenprüfer: Z.119','App/Albumist/Model/AppModel.swift':'Gegenprüfer: Z.3620'}
I_M={'build/core.log':'Muster-Scan auf Geheimnisse/Pfade (0 Treffer)','Tests/AlbumistEngineTests/Fixtures/UpdateFromBuild41/albumist.sqlite':'Aggregat (synthetische IDs)',
 'Tests/AlbumistEngineTests/Fixtures/UpdateFromBuild48/albumist.sqlite':'Aggregat (synthetische IDs)'}
I_NEXT={'docs/TESTFLIGHT.md':'Nächster Schritt: Tore/Wiederholungen prüfen',
 'docs/ALBUM_MATCHING.md':'Nächster Schritt: T10-Logik','docs/DATA_MODEL.md':'Nächster Schritt: Migrationen/Datenintegrität'}
I_Z_PREFIX=('docs/review/',); I_Z={'docs/BEFUNDE-STATUS.md','docs/IMPROVEMENTS.md','docs/CHANGELOG.md'}
MEDIA=('.jpg','.jpeg','.png','.heic','.mp4','.webm','.mov','.svg','.zip','.sqlite')
def strang(repo,p):
    if repo.startswith('albumist-ios'):
        if p.startswith(('Tests/','App/AlbumistTests','App/AlbumistUITests')) or p.startswith('build/'): return 'E'
        if p.startswith('.github/'): return 'F/E'
        if p in ('docs/PRIVACY.md','SECURITY.md') or 'xcprivacy' in p: return 'G'
        if p.startswith(('docs/launch','website','design')): return 'A/H'
        if p.startswith(('Sources/','App/')): return 'B/G/H'
        if p.startswith('tools/') or p.startswith('scripts/'): return 'F'
        return 'A/E/J'
    if p.startswith('governance/'): return 'J/A/E'
    if p.startswith('research/testsuite/'): return 'E/C'
    if p.startswith(('research/provider/','research/compute/','.github/')): return 'F'
    if p.startswith('research/datasets/'): return 'D'
    if p.startswith('research/BX'): return 'C'
    return 'J'
def status(repo,p):
    if repo=='albumist-ios':
        if p in I_V: return 'V vollständig gelesen',''
        if p in I_T: return 'T teilweise gelesen',I_T[p]
        if p in I_M: return 'M maschinell ausgewertet',I_M[p]
        if p in I_G: return 'G gegengeprüft (vom Gegenprüfer gelesen)',I_G[p]
        if p in I_NEXT: return 'O offen (nicht gelesen)',I_NEXT[p]
        if p in I_Z or p.startswith(I_Z_PREFIX): return 'Z zurückgestellt (frühere KI-Bewertung/Planungsstand)','Phase-A-Unabhängigkeit'
        if p.endswith('.swift') and p.startswith(('Tests/','App/AlbumistTests','App/AlbumistUITests')): return 'M maschinell ausgewertet','Testzählung (@Test/func test)'
        if p.endswith('.swift') and p.startswith(('App/Albumist/','Sources/')): return 'S Muster-Scan','PhotoKit-Schreib- und Netz-APIs'
        if p.lower().endswith(MEDIA): return 'B Binärdatei: nur Pfad/Blob','keine Medienansicht'
        return 'I nur inventarisiert','Pfad/Blob/Größe'
    if repo=='Albumist-Research@media-branch':
        if p in M_V: return 'V vollständig gelesen',''
        if p in M_X: return 'X lokal ausgeführt','Tests nachgestellt (18+20+16 OK)'
        if p=='research/testsuite/master10k/input_gate.py': return 'V vollständig gelesen','Diff gegen 0ad28ea'
        if p=='research/testsuite/master10k/frozen_media_reader.py': return 'T teilweise gelesen','Z.1-60'
        return 'I nur inventarisiert','gleich oder ohne Bezug zum Diff'
    if p in R_V: return 'V vollständig gelesen',''
    if p in R_T: return 'T teilweise gelesen',R_T[p]
    if p in R_G: return 'G gegengeprüft (vom Gegenprüfer gelesen)',R_G[p]
    if p in R_M or (p.startswith('research/datasets/') and p.endswith(('manifest.json','.tsv'))) or (p.startswith('research/datasets/git2000') and p.endswith('.json')):
        return 'M maschinell ausgewertet','Parser/Zählung/Lizenzfelder'
    if p in R_Z or p.startswith(R_Z_PREFIX): return 'Z zurückgestellt (frühere KI-Bewertung/Planungsstand)','Phase-A-Unabhängigkeit'
    if p.lower().endswith(MEDIA): return 'B Binärdatei: nur Hash/Manifest-Abgleich','keine Medienansicht'
    return 'I nur inventarisiert','Pfad/Blob/Größe'
rows=[]; n=collections.Counter()
for r in inv:
    st,det=status(r['repo'],r['path']); key={'albumist-ios':'I','Albumist-Research':'R','Albumist-Research@media-branch':'M'}[r['repo']]
    n[key]+=1; eid=f"EV-{key}-{n[key]:04d}"
    rows.append(dict(evidenz_id=eid,repo=r['repo'],commit=r['commit'][:12],pfad=r['path'],blob=r['blob'],bytes=r['size'],fachstrang=strang(r['repo'],r['path']),pruefstatus=st,detail=det))
ext=[('EV-X-0001','GitHub API','0264697 (PR #123 Kopf, Tree = cca53fa)','check-runs','','','E/F','M maschinell ausgewertet','UI verdict (full) success; macOS build/tests success; CodeQL swift skipped (by design)'),
('EV-X-0002','GitHub API','cca53fa','check-runs + actions/runs','','','E/F','M maschinell ausgewertet','Push auf main: Linux/SwiftLint success, macOS-Job skipped'),
('EV-X-0003','GitHub API','-','repos/*: visibility/permissions','','','F/G','M maschinell ausgewertet','beide Repos public; Token admin/push'),
('EV-X-0004','GitHub API','-','environments (iOS)','','','G','N nicht prüfbar','Proxy verweigert Pfad (HTTP 403)'),
('EV-X-0005','GitHub API','-','codeql.yml runs','','','E','M maschinell ausgewertet','letzter Swift-Lauf ebec0db (workflow_dispatch 13.12.)'),
('EV-W-0001','Web','abgerufen 13.12.2026','https://docs.oracle.com/iaas/Content/GSG/Tasks/signingup_topic-What_Happens_When_the_Promotion_Expires.htm','','','F','V gelesen','30 Tage Karenz, danach bezahlte Ressourcen zurückgefordert'),
('EV-W-0002','Web','abgerufen 13.12.2026','https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm','','','F','V gelesen','Always Free Ampere: A1.Flex, 2 OCPU/12 GB; A2 nicht genannt'),
('EV-W-0003','Web','abgerufen 13.12.2026','https://registry.opendata.aws/amazon-berkeley-objects/','','','D','V gelesen','ABO: CC BY 4.0 (2023 von CC BY-NC geändert)'),
('EV-W-0004','Web','abgerufen 13.12.2026','https://developer.apple.com/support/app-privacy-on-the-app-store','','','G','V gelesen','„You are not responsible for disclosing data collected by Apple.“'),
('EV-W-0005','Web','Suchergebnis 13.12.2026','https://huggingface.co/apple/mobileclip2_coca_dfn2b_s13b_context77/blob/main/README.md','','','D','T Titel/Metadaten','Lizenzkennung apple-amlr'),
('EV-W-0006','Web','abgerufen 13.12.2026','https://support.apple.com/guide/iphone/find-your-travel-photos-and-videos-iph7cce5d7a2/ios','','','A/H','T Metadaten','Fotos gruppiert Reisen in Sammlungen; Versionsauswahl iOS 27/26/18'),
('EV-W-0007','Web','abgerufen 13.12.2026','https://9to5mac.com/2026/06/16/heres-everything-new-for-apple-photos-in-ios-27/','','','A/H','V gelesen (Zusammenfassung)','Stand 04.11.2026: Album-Organisation, Stichwörter, Diashow als Video'),
('EV-W-0008','Web','abgerufen 13.12.2026','https://9to5google.com/2026/12/01/google-photos-video-maker-upgrades/','','','A/H','V gelesen (Zusammenfassung)','Video maker: Prompt-Auswahl, Vorlagen, Beat-Matching; Verarbeitungsort nicht genannt'),
('EV-W-0009','Web','abgerufen 13.12.2026','https://www.polarsteps.com/news/polarsteps-launches-summer-2026-release-new-tools-for-planning-privacy-and-sharing','','','A/H','V gelesen (Zusammenfassung)','09.06.2026: Trip Reels mit dynamic map flyovers'),
('EV-W-0010','Web','abgerufen 13.12.2026','https://apps.apple.com/app/id721334305','','','A/H','V gelesen (Zusammenfassung)','FindPenguins: 3D flyover videos kostenlos; Datenschutzangaben mit verknüpftem Standort und Nutzerinhalten'),
('EV-W-0011','Web','abgerufen 13.12.2026','https://docs.github.com/en/billing/concepts/product-billing/github-actions','','','F','V gelesen (Zusammenfassung)','Standard-Runner in öffentlichen Repos kostenlos; macOS nicht ausdrücklich genannt'),
('EV-W-0012','Web','Suchergebnis 13.12.2026','https://support.apple.com/guide/iphone/play-memory-movies-iphee2ee53fe/ios','','','A/H','T Titel/Metadaten','Apple Support: Rückblick-Filme in Fotos abspielen'),
('EV-N-0001','Belegindex','-','separat bereitgestellter datensparsamer Belegindex','','','E/F','N nicht vorhanden','lag zum Start nicht im Projekt'),
('EV-N-0002','Privates Log-Repo / Oracle / Deepnote / Kaggle / ChatGPT-Automationen','-','Ausführungsquittungen, Rohberichte','','','E/F','N nicht zugänglich','kein Zugriff'),
('EV-N-0003','TestFlight / App Store Connect / Geräte-MetricKit','-','Gerätemessungen, Tester-Feedback','','','B/H/F','N nicht zugänglich','kein Zugriff')]
for e in ext: rows.append(dict(zip(['evidenz_id','repo','commit','pfad','blob','bytes','fachstrang','pruefstatus','detail'],e)))
with open(f'{OUT}/01_quellen_abdeckungsmatrix.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
summ=collections.Counter((r['repo'],r['pruefstatus'].split(' ')[0]) for r in rows)
E=json.load(open('/home/claude/audit_work/pin/research/testsuite/master10k/expanded_test_coverage.json'))
def evclass(e):
    if e['state']=='blocked_existing_product_use_terms': return 'blockiert (Nutzungsbedingungen)'
    if e['route']: return 'Teilroute im Code vorhanden, nicht konfirmatorisch'
    return 'nur Designinventar, keine Ausführungsroute'
with open(f'{OUT}/02_inventar_477.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['eintrag_id','name','art','herkunft','register_status','route','aufgaben','anzahl_aufgaben','evidenzklasse_audit','wiss_status','audit_pruefstatus'])
    for e in E['entries']:
        w.writerow([e['id'],e['name'],e['kind'],e['source'],e['state'],e['route'] or '',';'.join(e['tasks']),len(e['tasks']),evclass(e),'nicht bestätigt','Register maschinell geprüft; Identität/Lizenz/Lauf nicht einzeln geprüft'])
nxt={'T01':'native Formattests HEIC/ProRAW/Live/Video im iOS-CI statt Python-Gate (B-12)','T14':'Gerätemessung iPhone SE (3. Gen.) und iPhone 18 Pro (B-21)',
 'T02':'zuerst Original und Apple Vision kalibrieren (B-10), nach Datenschutz-Weg (B-02)','T06':'zuerst Original und Apple Vision kalibrieren (B-10), nach B-02',
 'T07':'zuerst Original und Apple Vision kalibrieren (B-10); OCR-Beleg über Belegindex prüfen (B-20)','T11':'zuerst Original und Apple Vision kalibrieren (B-10), nach B-02',
 'T05':'Validierungsweg klären (B-27, E-9)','T13':'Validierungsweg klären (B-27, E-9)','T12':'App v1 analysiert keine Videos: zurückstellen oder Eigentümerentscheidung (B-11, E-2)'}
with open(f'{OUT}/03_verpflichtungen_1876.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['verpflichtung_id','eintrag_id','name','aufgabe','register_status','route','evidenzklasse_audit','wiss_status','fehlender_nachweis','naechste_pruefung'])
    for e in E['entries']:
        for t in e['tasks']:
            w.writerow([f"{e['id']}|{t}",e['id'],e['name'],t,e['state'],e['route'] or '',evclass(e),'nicht bestätigt',
                'Identität/Lizenz/Laufzeit-Eignung; zugelassene Daten; unabhängige Referenz; Lauf mit Rohbeleg',
                nxt.get(t,'erst nach Daten-/Datenschutz-Weg (B-02) und Priorisierung (B-11)')])
print('rows', len(rows)); print(sorted(summ.items()))

# Externes Archivregister

Die folgenden Dateien werden nicht als große Binärdateien in Git übertragen. Vollständige historische Originale verbleiben im kumulativen Masterarchiv; keine aufwendige Migration beschlossen. Die Prüfsummen wurden lokal am 2026-12-09 erneut geprüft.

| Datei | SHA256 | Befund |
|---|---|---|
| Albumist_MASTERARCHIV_CP41-100_BX225.zip | `37e7f046b949bd94fd8a61518a1b9b50fb7de7f04f320881db1b49f6eac7febe` | Außenhash und 43/43 Manifestpositionen, eingebetteter BX220 geprüft |
| Albumist_CLAUDE_ULTRA_TEILUEBERGABE_01_BX215_U2.zip | `b71e7d794d538a9fd2ebc675b12a37c8b22dee303c8505813a7bedb73ec8e1aa` | Außenhash erneut geprüft; aktuelle Teilübergabe |

Historischer Quellen-Pin: `6b3646546a98bddc542591f2c8f9427b814389b4` (1220 Dateien laut bisherigen Archivprüfungen; heute nicht erneut vollständig geprüft). Historische BX145-Außenhashabweichung dokumentiert, ungelöst. Keine Behauptung neuer vollständiger historischer Auditprüfung. Prüfsummen und Archive beim Owner zusätzlich dauerhaft sichern.

## BX230 – 2026-12-09
- `Albumist_MASTERARCHIV_CP41-100_BX230.zip` — SHA256 `655e4e57313e7855a3f70b4c9c011bb1f3eff2d9edea4d316b5f38708086a926`, 224360550 Bytes, 23/23 Manifestpositionen korrekt; BX225 byteidentisch enthalten. 1220/1220 historische Originalquellen erneut geprüft. Vollständige Versuchsdaten und Logs extern im Masterarchiv; historische BX145-Abweichung weiterhin offen. Kein neuer Produktrelease.

## BX235 – 2026-12-09
- Albumist_MASTERARCHIV_CP41-100_BX235.zip — SHA256 c830354072a3bac0c941a91577cbacfd680b7978dcb26123f9094728047e2b79, 224387709 Bytes, 13/13 Manifestpositionen korrekt, BX230 byteidentisch enthalten. Vollständige 960 Aussagezeilen, 12 Stressfälle, Protokolle und Originalprüfer im Archiv. Keine neuronale Abnahme.

## BX240 – 2026-12-09
- Albumist_MASTERARCHIV_CP41-100_BX240.zip — SHA256 `9425c898918bc75ffdad23bb173760043ef6a7b94f5bcfec0d4cbc41bdcd7615`, 224469331 Bytes, 21/21 Manifestpositionen korrekt, BX235 byteidentisch enthalten. Vollständige synthetische Rohresultate, zwei Vorregistrierungen, Code, Logs, unabhängiger Prüfer. DINOv2 Runner-Messungen im Bericht, maschinenlesbares Original-JSON aus GitHub-Log zusätzlich im Forschungsrepository. Historischer BX145-Konflikt offen.

## BX245 – 2026-12-09
- Albumist_MASTERARCHIV_CP41-100_BX245.zip — SHA256 `ee2c050b32082d401cbe48064cd00ec8df8fcda7803bad8224a9ebea38e65b4d`, 223990294 Bytes, 16/16 Manifestpositionen korrekt; BX240 byteidentisch enthalten. Originale Pixel-Rohresultate, Vorregistrierungen, unabhängige Metrikprüfung und Programme im Masterarchiv. Historischer BX145-Konflikt unverändert.

## BX245-Z1 / BX250 — separates Forschungsdelta
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX250.zip` — SHA256 `99baed528053677ceec86e2d007360f4ffbbc943fd8add5e1eb94701df7c8de3`, 1092880 Bytes, 35/35 Manifestpositionen geprüft. Enthält komplette neue Rohdaten, Protokolle, Testprogramme, Berichte und Prüfroutine. Vorgänger BX245 ist Git-seitig bestätigt (271483762b91ebb928b7c2054848e5c5fb5c761c), zugehöriges Original-Masterarchiv SHA256 `ee2c050b32082d401cbe48064cd00ec8df8fcda7803bad8224a9ebea38e65b4d` lokal nicht verfügbar. BX240 erneut geprüft; kein neuer kumulativer Master behauptet. Vor späterer Konsolidierung BX245 unverändert beschaffen und mit Delta verknüpfen. Historischer BX145-Konflikt offen.

## BX255 – separates erweitertes Forschungsdelta
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX255.zip` — SHA256 `a0c1c34447d54afe265be0b439c339547895babab86d947b2b69d02f20e975f8`, 1183450 Bytes, 19/19 Manifestprüfungen. Enthält BX250-Delta (35/35 erneut verifiziert) byteidentisch und neue Rohdaten, Vorregistrierungen, Code und Prüfungen. Original BX245-Master bleibt lokal fehlend; keine geschlossene kumulative Masterkette behauptet. Historischer BX145-Konflikt offen.

## BX260–270 — erweiterte Forschungsdeltas
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX260.zip` — SHA256 `9d6f4b4443b15d3c9d7a8b289d2dba6aa594bb3c199a864730cedfa352d71c81`, 1265479 Bytes, 28/28 Manifestpositionen.
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX265.zip` — SHA256 `1a7d0aaf38dcc57e49d47c7b272065b08441a84223067236c9b8af6462dc123d`, 1282083 Bytes, 10/10 Manifestpositionen.
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX270.zip` — SHA256 `00f112615f01685048dd4aa81cf40e1c2d034709f33e7a5fa2a3fb353bb3afe7`, 1310686 Bytes, 13/13 Manifestpositionen. Jede Delta enthält byteidentisch den Vorgänger; neueste enthält BX255/260/265 verschachtelt. Vollständige Rohdaten, Prüfungen, Protokolle und Programme. BX240-Master und BX255-Delta erneut verifiziert. BX245 Original-Master weiterhin lokal fehlend; historische BX145-Abweichung offen.

## BX275–290 — erweiterte Forschungsdeltas
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX275.zip` — SHA256 `c681e02964dfdce7b82f5dc152b6b0177bdfa8f3fdccb300e61f7ec6058e5b23`, 1320579 Bytes, 15/15 Manifestpositionen.
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX280.zip` — SHA256 `bc470fb3372b89eb36cec48458685cea9aff3af4305aa9d01bc6cc2408525846`, 1941570 Bytes, 13/13 Manifestpositionen.
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX285.zip` — SHA256 `103e0a682ce8ef297566f74deba490deca53688c12aab9f02f8fe7b5f47b59ee`, 3107481 Bytes, 11/11 Manifestpositionen.
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX290.zip` — SHA256 `f2b7d9110cca109e7b42076225a44450ce8284aecc5040fd2f5451c76a2ed9d3`, 3924577 Bytes, 14/14 Manifestpositionen. Vorgänger je byteidentisch eingebettet; neues Delta enthält alle Deltas seit BX245-Z1. Rohdaten, Prüfprotokolle, Code, fehlgeschlagene Builds erhalten. BX240/BX270 erneut geprüft, Original BX245 fehlt lokal, historischer BX145-Konflikt offen.

## BX275–290 — erweiterte Forschungsdeltas
- BX275: `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX275.zip` SHA256 `c681e02964dfdce7b82f5dc152b6b0177bdfa8f3fdccb300e61f7ec6058e5b23`, 1320579 Bytes, 15/15 Manifestpositionen.
- BX280: `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX280.zip` SHA256 `bc470fb3372b89eb36cec48458685cea9aff3af4305aa9d01bc6cc2408525846`, 1941570 Bytes, 13/13.
- BX285: `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX285.zip` SHA256 `103e0a682ce8ef297566f74deba490deca53688c12aab9f02f8fe7b5f47b59ee`, 3107481 Bytes, 11/11.
- BX290: `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX290.zip` SHA256 `f2b7d9110cca109e7b42076225a44450ce8284aecc5040fd2f5451c76a2ed9d3`, 3924577 Bytes, 14/14. Alle neun Delta-Manifeste von BX250 bis BX290 erneut geprüft (158 Positionen); BX240 21/21 erneut geprüft. Vorgänger byteidentisch eingebettet. Kein Ersatz für fehlenden BX245 Originalmaster. Historischer BX145 Konflikt bleibt offen.

## Wiederaufnahmepaket BX290
- Albumist_WIEDERAUFNAHME_BX290.zip — SHA256 `50a21ebc36f749701f5a24a4327a4e06dfaca21ca59e373e6f1934c155c2e269` lokal erneut bestätigt. Enthält BX240-Master, BX290-Delta, Startakte, Prüfroutine, Prüfbefund und Manifest. ZIP bleibt separat; keine vollständige Masterkette wegen BX245-Lücke. Anweisungsdatei byteidentisch in governance/Albumist_NEUER_CHAT_BX290.md (10851 Bytes, Git-Blob ac301162f0d731b40cfdc5f1884c9e652a3d9c75).

## BX295–305 — erweiterte Forschungsdeltas (2026-12-09)
- BX295: Albumist_FORSCHUNGSDELTA_BX245-Z1_BX295.zip — SHA256 `351cc24b80f23c453c5b072d51af93bf5e971018318f3af3cb4e236638a68c08`, 3953120 Bytes, 11/11 Manifestpositionen.
- BX300: Albumist_FORSCHUNGSDELTA_BX245-Z1_BX300.zip — SHA256 `235a2d7a9e07d763f1c21184f90d7ecadbaf2da0b8efd7a255f8d7322c976814`, 3963836 Bytes, 11/11.
- BX305: Albumist_FORSCHUNGSDELTA_BX245-Z1_BX305.zip — SHA256 `0ef8acf08a5c0dd85a7b80d875a3cb1a84a300516a0bf09aff0ae7f412394449`, 3977549 Bytes, 12/12. Alle zwölf Deltas 192/192 Manifestpositionen erneut geprüft; Vorgänger byteidentisch eingebettet. Rohdaten, PREREG, Code, Logs, Prüfer und Wiederaufnahmeprotokoll extern; kompakte Berichte in Git. Originalmaster BX245 weiter fehlend, BX145 Konflikt offen. Keine vollständige Masterkette.

## BX310 — Teilcheckpoint
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310.zip — SHA256 `7a16f1a494c0665c52f78f151515f5187974025527be67550d7403f364c61580`, 3997290 Bytes, 11/11 Manifestpositionen, BX305 byteidentisch enthalten. 12 Vorgängerdeltas 192/192 erneut geprüft. Original BX245 fehlt, BX145 Konflikt offen.

## BX310-Z1 — ergänzende Originalvergleichsforschung
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z1.zip — SHA256 `536185142bd35d54c719c94b0f086acd946f0a0653a286def2d9ec2cd29a3ea6`, 4492237 Bytes, 18/18 neue Manifestpositionen, 13 Vorgänger 203/203 erneut geprüft, insgesamt 221. BX310 byteidentisch eingebettet; keine neue Paketnummer, keine vollständige Masterkette.

## BX310-Z2 — ergänzende Vorschauauswahlforschung
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z2.zip — SHA256 `c4d59bfb93fe1824a2699f6cecaef0aa1d95fe44667ca37b588be7ebd66badb2`, 8230883 Bytes, 18/18 neue Manifestpositionen, 14 Vorgängerstufen 221/221 erneut geprüft, insgesamt 239. BX310-Z1 byteidentisch eingebettet. Keine neue Paketnummer oder vollständige Masterkette.


## BX310-Z3 – 2026-12-09
- `Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z3.zip` — SHA256 `46e7bcc20bf71c925e30210cc3f3d9a3831d7bf30123f4b8e0a539a592b49080`, 8269479 Bytes. 18 neue und 239 Vorgänger-Manifestpositionen verifiziert, 16 verschachtelte Ebenen. BX310-Z2 byteidentisch. BX245-Original fehlt weiterhin, BX145-Außenhashabweichung offen.

## BX310-Z4 — Rasterabhängigkeit und Gegenexperiment
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z4.zip — SHA256 `2a223d5bf850677d1a12586f6f2fd0a1f07e452cbee9510f2d4e6ec8c3e21778`, 9703766 Bytes, 28/28 neue, 257/257 Vorgängerpositionen (16 Stufen), insgesamt 285. Z3 byteidentisch eingebettet. BX245 fehlt, BX145 Konflikt offen.

## BX310-Z5 — AlbumMatcher-Überlappungsprüfung
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z5.zip — SHA256 `9f17184085ad01eff11236734b1a210b04a9ef75cf7bbd083b87785fe438dc61`, 9957507 Bytes, 21/21 neue, 285/285 Vorgänger (17 Stufen), gesamt 306. Z4 byteidentisch enthalten; BX245-Lücke und BX145-Konflikt offen.

## BX310-Z6 — effizienter Überlappungskandidat
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z6.zip — SHA256 `2eaae92f13fe4551ac4fdbb453f0c84431fce6b442b1a5453ae38c19e56ea731`, 12053781 Bytes, 38/38 neue, 306/306 Vorgänger (18 Stufen), gesamt 344. Z5 byteidentisch enthalten; BX245-Lücke und BX145-Konflikt offen.

## BX310-Z7 — Mehrdeutigkeit bei Albumergänzungen
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z7.zip — SHA256 `d791b5da9bad7db37b0c00deccd8a554de6c2c0e40b05905bcde2879ff5791c4`, 11701496 Bytes, 22/22 neue, 344/344 Vorgänger (19 Stufen), gesamt 366. Z6 byteidentisch eingebettet; BX245-Lücke und BX145-Konflikt offen.

## BX310-Z8 — Zusammenführungsvorschläge und transitive Brücken
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z8.zip — SHA256 `6aa8c26057bc354cb067eec142a1476a071c8bd8b35d6932cd7a3f0229057690`, 11863190 Bytes, 19/19 neue, 366/366 Vorgänger (20 Stufen), gesamt 385. Z7 byteidentisch enthalten; BX245-Lücke und BX145-Konflikt offen.

## BX310-Z9 — Schutzregeln in Merge-Entwürfen
- Albumist_FORSCHUNGSDELTA_BX245-Z1_BX310-Z9.zip — SHA256 `0fb028ac362c501e847828da617cfa689c43b82edcebb16ec8291b50d61a0087`, 11910455 Bytes, 36/36 neue, 385/385 Vorgänger (21 Stufen), gesamt 421. Z8 byteidentisch; BX245-Lücke und BX145-Konflikt offen.


## BX310-T1 — Forschungs-Testsuite
- `Albumist_TESTSUITE_BX310_T1.zip` — 24.330.034 Bytes, SHA256 `5639deb3104547500c5ad845bd2f82aefbc6f9f64e69ed63c2bff2e37c5384b3`, 144/144 Manifestpositionen. Z9 byteidentisch eingebettet. Enthält Runner, Prüfprotokolle, neu erzeugte Ergebnisdateien, Vergleich und Inventur; kein Originalquellcode. Lokale Datei, nicht als ZIP in Git hochgeladen. Historische BX245-Lücke/BX145-Abweichung unverändert.


## BX310-T2 — Git-Testmigration
- `Albumist_TESTS_T2.bundle` — 13.068.009 Bytes, SHA256 `34240e61a8f3de31965f767bbcaba0cf4ebf033c1a059f1cecde700819ccd517`, Root-Commit `e66078beca7ae2ccfe727a7178da4d858d41f4c5`. 411 Dateien, darunter 399 verifizierte historische Testdateien (26 Verzeichnisse/106 Programme), T2 lokale Rohdaten und Nachweise. Git bundle verify und lokaler Cherry-Pick tatsächlich bestanden. Kein Originalproduktquellcode. Noch NICHT remote importiert. Pipelinecode separat in Git. BX245-Lücke/BX145-Abweichung offen.


## BX310-T4 — natürliche Stereo-Gegenprobe
- `Albumist_T4_STEREO_TESTDELTA.zip` — 45.117 Bytes, SHA256 `378d9d81f2e31a685e8847f8d76b5d368747f4107b012e8414c8dd2d8e223cba`, 31/31 neue Manifestpositionen. Ergänzungsdelta, T1/T2 per Hash referenziert, nicht eingebettet. Tatsächlich als Binärdatei in Git unter research/testsuite/stereo-copy/evidence/T4_STEREO_TESTDELTA.zip gespeichert, Blob 4553d32c2076505b6a18f5d7361e6f2864dc40b8 bestätigt. Keine ursprünglichen Mediendateien oder Originalproduktquelle darin.

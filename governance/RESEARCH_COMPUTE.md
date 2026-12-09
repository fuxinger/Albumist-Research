# Forschungs-Teststrecke

Owner-Klarstellung 2026-12-09: CI-Verbot nur im produktiven Albumist-Repository. Gezielte Forschungstests im separaten Repo erlaubt. Keine Zusatzkosten ohne Freigabe. Keine App-Builds, kein Originalrepo-Write, kein Work/Claude Code ohne Freigabe.

Empfehlung: Forschung privat belassen. Keine Veröffentlichung von Forschung, Originalcode, Sicherheitsbefunden oder Produktstrategie. Falls überhaupt nötig, ein separates öffentliches generisches Benchmark-Repo nur nach expliziter Freigabe konkreter Inhalte und Lizenzprüfung; kein Umstellen der Sichtbarkeit des bestehenden Forschungsrepos.

Erster geplanter Pilot: manuell ausgelöster Linux-Workflow, zulässige gepinnte Modellartefakte laden, Abhängigkeiten und Hashes prüfen, echte Inferenz an rechtmäßig nutzbaren öffentlichen Testdaten, Zeit und RAM für Setup/Download/Inferenz getrennt erfassen. Keine Qualitätsabnahme aus Smoke-Test. Danach vorregistrierte Modellvergleiche. Keine automatischen Push-/PR-/Zeitplan-Trigger. Minimale Berechtigungen, keine privaten Medien oder Geheimnisse. Keine redundanten Volltests; Laufzeitbegrenzung und Kostenprüfung. Keine automatische Veröffentlichung.

Kosten: Standardrunner in privaten Repos nutzen das enthaltene Compute-Kontingent, Mehrverbrauch ggf. kostenpflichtig; Standardrunner öffentlich kostenlos, größere Runner ggf. kostenpflichtig auch öffentlich. Speicher separat prüfen. Keine Ausführung ohne gesicherte Kostenlage oder Owner-Freigabe. Tatsächliches Kontingent, Kostenstopp, Runner-Verfügbarkeit und Workflow-Dispatch-Zugriff noch nicht bestätigt.

Quellen (abgerufen 2026-12-09): https://docs.github.com/en/billing/concepts/product-billing/github-actions ; https://docs.github.com/en/actions/concepts/billing-and-usage ; https://docs.github.com/en/actions/reference/runners/github-hosted-runners .

Status: reine Richtlinienkorrektur; noch kein Workflow oder Lauf angelegt, kein neuer BX-Checkpoint.

Nachtrag: manueller Pilot in research/compute/ und .github/workflows/research-model-smoke.yml; Standard-Linux-CPU, 20 Minuten Job-Limit, genau ein Modell, keine automatischen Trigger. Kostenbestätigung vor Start erforderlich; Bestätigungsfeld kein technischer Kostenstopp. Keine Modellabnahme.

2026-12-09 context-limit follow-up: see research/compute/CONTEXT_LIMIT_AUDIT_2026-12-09.md. Local DNS/runtime blockers confirmed; actual context usage not measurable. Prefer authorized isolated checkout/runtime, or the already gated manual pilot; no execution approval inferred from the context audit.

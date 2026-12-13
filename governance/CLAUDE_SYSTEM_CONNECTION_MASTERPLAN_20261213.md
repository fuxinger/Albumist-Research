# Albumist — Masterplan für sämtliche Claude-Systemanschlüsse
**13.12.2026 · Anschlussphase, keine Betriebsfreigabe · Ansprechpartner: ursprünglicher Claude-Entwicklungschat**

## 1. Ziel und verbindlicher Auftrag
Claude soll dieselben relevanten Albumist-Systeme wie ChatGPT nutzen können, soweit dies über vorhandene sichere Schnittstellen, das bestehende Konto und tatsächlich verfügbare Berechtigungen möglich ist. Bestehende App-Verbindungen und Prozesse bleiben unverändert. Persönliche Anmeldungen/Autorisierungen ausschließlich durch den Eigentümer. **Jetzt nur verbinden, keine Audits, Verbindungstests, Analysen, Jobstarts, Installationen, neuen Server, Workflows, Automationen oder Zusatzkosten.** Keine pauschale Erweiterung auf fremde Workspaces/Repositories. Kein Zugriff auf private Medien, daraus abgeleitete private Daten oder Secrets.

Die spätere operative gemeinsame Nutzung wird erst nach der Auswertung der drei unabhängigen Claude-Prüfberichte und der anschließenden Master-Übergabe an den Original-Claude abgestimmt. Diese Anleitung ist kein vierter Prüfauftrag.

## 2. Anschlussmatrix und konkrete Reihenfolge

| System | Jetzt | Später, nach Freigabe |
|---|---|---|
| GitHub albumist-ios | vorhandene Anbindung unverändert | bestehende App-Arbeit und CI-Regeln |
| GitHub Albumist-Research | bestehende GitHub-Verbindung um dieses Repo erweitern, zunächst lesend | Research-Branches und gezielte Review-/Auftragsrechte |
| Deepnote | offizieller Remote-MCP, vorhandener Workspace, OAuth | Statistik, CPU-Experimente, Notebook- und Ergebnisübergabe |
| Kaggle | offizieller Remote-MCP, vorhandenes Konto, OAuth | gemeinsame GPU/TPU-Kampagnen |
| Oracle Cloud | vorhandenen GitHub-basierten Aufgabenkanal als Anschlussweg verwenden; keine neue direkte OCI-Verbindung | gemeinsamer kontrollierter Dispatcher |
| Albumist-Research-Logs (privat) | keine pauschale Freigabe; gezielte Freigabeentscheidung nötig | autorisierte Status-/Auftrags-/Belegschnittstelle |
| GitHub Actions | bestehenden App-Zugang beibehalten, Research-Workflow-Dokumentation über Repo verfügbar | gezielt freigegebene Läufe/Run-IDs |
| Apple/Xcode/native Testumgebung | bestehende App-Strecke beibehalten | gemeinsame Testnachweise und native Produktabnahme |
| TestFlight/App Store Connect | bestehende App-Freigaben beibehalten | kontrollierte Freigabestrecke |
| ChatGPT-Automationen | vorhandene Automationen unverändert; kein direkter Claude-Connector vorausgesetzt | ggf. gemeinsame Git-Auftragsschnittstelle, nachgewiesene Trigger |
| Forschungsdaten/Artefakte | nur bereits zulässige Research-Quellen über bestehende Zugänge | gepinnte, rechtlich und datenschutzrechtlich qualifizierte Pakete |

## 3. Einrichtung ohne zusätzliche Infrastruktur

### 3.1 Claude-Oberfläche und Identität
Im ursprünglichen Claude-Entwicklungskontext bleiben, nicht den unabhängigen Auditkontext für operative Zugriffe erweitern. Öffne https://claude.ai/customize/connectors. Bevorzugt den offiziellen Connector aus dem Verzeichnis, alternativ benutzerdefinierten Remote-MCP hinzufügen (in der Oberfläche als Hinzufügen/Custom/Web o.ä.; Beschriftungen können variieren). Claude verbindet Remote-MCP aus seiner Cloud, nicht vom iPhone aus. Kein lokaler Server erforderlich. Anmeldung via offizieller Provider-Seite/OAuth, Berechtigungsdialog lesen und nur den vorgesehenen Account/Workspace autorisieren. Keine Secrets im Chat. Wenn zu breite Zugriffsrechte zwingend verlangt werden: Anschluss nicht erzwingen, Blocker nennen. Keine kostenpflichtigen Alternativen.

Falls der Original-Claude in Claude Code statt Claude Chat arbeitet, dieselben offiziellen MCP-Endpunkte nur in dessen tatsächlich unterstützter Umgebung hinzufügen. Die Chat-Anbindung gilt nicht zwangsläufig für alle Claude-Code-Sitzungen oder Unteragenten. Vorhandene Konfiguration nicht überschreiben, keine globalen Schreib-/Bypass-Rechte, keine ungefragte lokale Installation. Bei Bedarf die offiziellen Anmelde-/MCP-Funktionen der vorhandenen Oberfläche benutzen; Authentifizierung durch Eigentümer.

### 3.2 GitHub
- Bestehendes albumist-ios unverändert lassen. GitHub-Integration bzw. vorhandene GitHub-App-Installation um fuxinger/Albumist-Research erweitern. In Claude-Projekt über GitHub-Quellen hinzufügen: https://github.com/fuxinger/Albumist-Research .
- Nur das zusätzliche benötigte Repository auswählen; nicht alle Repositories. Jetzt lesen, keine Commits, Issues, PRs, Merges, CI-Dispatches oder Workflow-Änderungen aufgrund dieses Auftrags. Falls der Connector technisch breitere Rechte hat, Nutzung weiterhin auf lesende Anschlussphase begrenzen; Prompt ist kein technischer Berechtigungsersatz.
- GitHub-Projektwissen/Dateisynchronisation und Claude Code GitHub-App sind unterschiedliche Zugangswege. Lesender Projektzugriff bedeutet nicht Git-Schreib-, Actions- oder Release-Autorität.
- Das private Logs-Repository nicht automatisch hinzufügen. Repository-Zugriff kann den gesamten Inhalt offenlegen, nicht nur einen gewünschten Statuspfad. Eigentümer entscheidet nach Datenklassifizierung ausdrücklich über die erforderliche Freigabe; bis dahin freigegebene Ergebnisreferenzen nutzen. Keine privaten Rohlogs, IDs, Medien oder abgeleiteten privaten Daten in öffentliches Repo kopieren.

### 3.3 Deepnote
- Name: Deepnote – Albumist; Remote-MCP: **https://deepnote.com/mcp**.
- Offizielle Deepnote-Anmeldung per OAuth; vorhandenen Albumist-Workspace verwenden. Keine API-Schlüssel im Chat, keine neue Organisation, kein Upgrade oder neuer Workspace. Offizieller MCP erbt die Rechte der angemeldeten Identität und kann auch schreiben, ausführen, planen und löschen. Daher nur Anschluss autorisieren, Aktionen nicht ausführen; falls passende eingeschränkte Workspace-Rechte verfügbar sind, bevorzugen.
- Vorhandene Basic-Umgebung beibehalten. Kein Notebook-Start, Machine-Wechsel, Publish, Schedule oder Löschen. Später tatsächliche Gratis-Kapazität, Jobs und Ressourcen gemeinsam disponieren; kein Anspruch auf zusätzliche parallele Maschinen.

### 3.4 Kaggle
- Name: Kaggle – Albumist; Remote-MCP: **https://www.kaggle.com/mcp**.
- Offiziellen Kaggle-Connector bevorzugen, sonst benutzerdefinierten MCP mit der obigen URL hinzufügen. OAuth-Anmeldung des bereits genutzten Kaggle-Kontos (nicht neues Konto zur Kontingentvermehrung). Automatische OAuth-Konfiguration nutzen, soweit unterstützt. Client-ID/Secret nur falls offizieller Dialog ausdrücklich benötigt und dokumentiert; nicht erfinden oder in Chat/Git einfügen. Wenn OAuth nicht verfügbar oder scheitert, nur Blocker melden, kein neuer Token/Proxy ohne separate Freigabe.
- Kein Notebook erstellen/ändern/ausführen, keine GPU/TPU aktivieren, keine Datasets veröffentlichen oder hochladen. Bestehende ChatGPT-Verbindung unverändert. Gemeinsames Konto bedeutet gemeinsame begrenzte Accelerator-Kapazität; aktuelle Quoten vor späterem Dispatch tatsächlich ermitteln, nicht historische Zahlen fortschreiben.

### 3.5 Oracle Cloud
- Kein zusätzlicher SSH-, Root-, OCI-Admin- oder generischer MCP-Shell-Zugang. Keine Schlüssel kopieren, keine IAM-, Netzwerk-, Firewall- oder Serveränderung.
- Bereits vorhandener Oracle-Master wird über GitHub-basierte gepinnte Research-Tasks und kontrollierte private Queue angesprochen. Öffentliche technische Einstiegsdokumentation: [Oracle-Offensive](./ORACLE_RESEARCH_OFFENSIVE_20261213.md), [App-Integration](./APP_INTEGRATION_MASTERPLAN.md), [Kooperation](./DUAL_AI_COLLABORATION_MASTERPLAN_20261213.md).
- Research-Git-Zugang ist der erste Anschluss; er allein gibt Claude noch keine Serverstatus-/Compute- oder Queue-Rechte. Der operative Zugriff wird später über eine abgestimmte Auftrags-/Statusschnittstelle bereitgestellt. Kein zweiter Runner und keine direkte konkurrierende produktive Queue-Schreibberechtigung. Der bestehende Runner führt gepinnten Python-Code aus, ist keine allgemeine Sandbox. Keine Freitextbefehle automatisch ausführen.
- Später: ein autorisierter Dispatcher, eindeutige Aufträge/Claims, gepinnte Inputs, Ressourcen-/Kosten-/Datengates, echte Terminalbelege, keine fremden Jobs abbrechen. Gleiche funktionale Compute-Möglichkeiten, nicht gleiche administrative Vollrechte. Detaillierter privater Oracle-Anbindungsplan liegt dem Eigentümer vor; nur autorisierte Freigabe, nicht Voraussetzung zum jetzigen Anschluss.

### 3.6 GitHub Actions, Apple, TestFlight
- Bestehende Claude-App-Entwicklungs-/CI-/TestFlight-Anbindungen nicht neu installieren oder erweitern. Keine neue Claude-GitHub-Action, API-Abonnements, Mac-Maschine, Runner, Signierschlüssel oder Upload-Token. Keine Workflow-Ausführung.
- Research-GitHub-Zugriff ermöglicht Lesen der dortigen Dokumentation, aber nicht automatisch Workflow-Dispatch. Später vorhandene autorisierte Linux-/Mac-/UI-/Stress-Gates mit tatsächlichen Run-/Commit-Pins nutzen.
- Apple-Account, Signierung, TestFlight und Release verbleiben bei bestehenden autorisierten Rollen und Abläufen. Keine Apple-ID, Codes, Zertifikate oder privaten API-Schlüssel in Chat/Git. Keine zusätzlichen App-Store-Connect-Rechte nur für gemeinsame Forschung. Native iPhone-Tests sind nicht durch Oracle/Linux ersetzbar.
- Keine neue Verbindung zu privaten iPhone-Medien oder persönlichen Daten. Bestehende Regeln zur App-Privatsphäre und keine manuellen Bild-/Film-/Frameprüfungen.

### 3.7 ChatGPT-Automationen und gemeinsames Gedächtnis
Die vorhandene Forschungskoordination und das Qualitätsaudit bleiben unverändert. Kein neuer Zeitplan, keine Claude-Routine, kein Event-Trigger oder kostenpflichtiger API-Aufruf aufgrund dieses Anschlussauftrags. Git ist gemeinsames Projektgedächtnis, kein Beweis direkter Chat-zu-Chat-Kommunikation. Später nur nach Auditabgleich und Pilot: autorisierte Git-Aufträge, eindeutige Zuständigkeiten und atomare Claims, Status/Belege, Reconciliation, deduplizierte Ereignisse, klare Kosten-/Datengrenzen. Kein automatischer Start durch beliebige Kommentare.

## 4. Claude-Unteragenten und spätere gemeinsame Compute-Nutzung
Viele spezialisierte Claude-Unteragenten sind ein wichtiger Vorteil. Agentenanzahl, fachliche App-Stränge und tatsächliche Compute-Jobs sind drei getrennte Größen. Der Koordinator bündelt die Requests seiner Unteragenten, die innerhalb eines freigegebenen Strangs unabhängig arbeiten können. Eindeutige Task-IDs, nicht überlappende Schreibbereiche, getrennte Branches/Worktrees und eine gemeinsame Auftragsverwaltung. Keine Tokens/Administrationsrechte je Agent, keine konkurrierenden Runner. Bestehende App-Grenze von zwei aktiven Strängen und Denkstufen-/Fable-Regeln bleiben. Agenten und Hardware nicht 1:1 an 18 vorgeschlagene logische Arbeitsplätze binden. Spätere Parallelität nach realer Kapazität, Abhängigkeit, Qualität, Kontingent und Kosten messen; jetzt keine Agenten für Prüfungen starten.

## 5. Status und Grenzen der Anschlussphase
Claude meldet nur: bereits vorhanden / neu autorisiert laut sichtbarem Anschlussdialog / Eigentümer-Anmeldung erforderlich / blockiert (konkreter Grund). Kein Testlauf, Inventar-Audit oder neue Analyse zur Bestätigung. Erfolgreicher OAuth-Dialog allein beweist weder operative Tool-Verfügbarkeit in jedem Agenten noch Job-Ausführung. Bei späterer Freigabe wird tatsächlicher Zugriff gezielt verifiziert. Keine Pass-/Fail-Bescheinigungen ohne Test. Falls eine Verbindung nicht selbstständig eingerichtet werden kann, direkt zur offiziellen Einstellungsseite führen und genau notwendige Mitwirkung nennen. Keine Konto-/Passwortweitergabe, keine Upgrade-Angebote akzeptieren.

## 6. Kompakter Auftrag an Original-Claude
Lies diese Anschlussanleitung und verbinde ausschließlich die fehlenden vorhandenen Albumist-Systeme: Albumist-Research über die bestehende GitHub-Anbindung, Deepnote und Kaggle über ihre offiziellen Remote-MCP-Endpunkte. Bereite die vorhandene GitHub-basierte Oracle-Anbindung vor, ohne neue Serverzugriffe oder Queue-Rechte. Behalte albumist-ios, GitHub Actions, Apple-Entwicklungsumgebung und TestFlight unverändert; private Logs nur nach gezielter gesonderter Freigabe. Bitte mich ausschließlich um notwendige persönliche Anmeldungen oder Autorisierungen. Keine Audits, Analysen, Verbindungstests, Agentenprüfungen, Jobstarts, Code-/Queue-/Infrastrukturänderungen, neuen Automationen oder zusätzlichen Kosten. Berichte nur Anschlussstatus und notwendige Mitwirkung. Operative Rechte, gemeinsame Compute-Nutzung und Agentenkoordination werden im späteren gemeinsamen Masterplan festgelegt.

## 7. Offizielle Quellen (13.12.2026)
- Claude: https://support.claude.com/en/articles/11176164-use-connectors-to-extend-claude-s-capabilities ; https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp ; https://support.claude.com/en/articles/10167454-use-the-github-integration ; https://code.claude.com/docs/en/overview ; https://code.claude.com/docs/en/claude-code-on-the-web
- Deepnote: https://deepnote.com/docs/deepnote-mcp ; https://deepnote.com/docs/playbook-least-privilege-data-access
- Kaggle: https://www.kaggle.com/docs/mcp ; https://www.kaggle.com/blog/kaggles-official-mcp-server
- OCI: https://docs.oracle.com/en-us/iaas/Content/Security/Reference/iam_security_topic-IAM_Security_Policies.htm
- Apple: https://developer.apple.com/help/app-store-connect/manage-your-team/overview-of-accounts-and-roles ; https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-api/

Status: Dokument erstellt; keine Verbindungen in Claude eingerichtet, keine persönlichen Berechtigungen überprüft oder verändert, keine Tests/Jobs gestartet. Allgemeine Produktdokumentation beweist keine kontospezifischen Entitlements. Bestandteil der späteren Master-Übergabe.

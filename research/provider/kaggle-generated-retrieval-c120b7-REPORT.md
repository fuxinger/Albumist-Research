# R-FORSCHUNG/r1 – synthetischer GPU-Modellpilot: Abschluss

15.12.2026, 10:35 MEZ. Quelle: gepinnter [Startcode](https://github.com/fuxinger/Albumist-Research/blob/185e18d2da86dd6670bb57bdc7fffee10deebf95/research/provider/kaggle_generated_retrieval_dispatch_v1.py) und [Nur-Lese-Verifikator](https://github.com/fuxinger/Albumist-Research/blob/d6120f49f38881a966d72bab0bf860512975afed/research/provider/kaggle_generated_retrieval_verify_v1.py); Terminalbeleg im privaten Logs-Repo geprüft und zurückgelesen. Privater Standard-T4, Version 1, beide Modellpins und Safetensors-Digests geprüft, 48 künstliche Bilder (16 Galerie, 32 Abfragen); keine privaten Daten und kein neuer GPU-Auftrag bei der Ergebnisprüfung. 222 unabhängige Ranglisten-/Metrik-Kontrollen. Die 32 Abfragen sind je zwei Varianten von nur 16 Identitäten, nicht 32 unabhängige Identitäten.

| Arm | Top 1 / 32 | Top 5 / 32 | MRR | Form Top 1 / 32 | Varianten 1 / 2 (je 16) |
|---|---:|---:|---:|---:|---:|
| neural_fusion | 22 | 32 | 0.825521 | 32 | 14 / 8 |
| siglip2 | 21 | 32 | 0.786458 | 32 | 16 / 5 |
| dinov2 | 19 | 31 | 0.744048 | 29 | 9 / 10 |
| hybrid | 18 | 31 | 0.750000 | 30 | 13 / 5 |
| dhash | 5 | 24 | 0.359513 | 17 | 3 / 2 |
| histogram | 2 | 10 | 0.218127 | 8 | 1 / 1 |

DINOv2 feature_dim 384, SigLIP2 768; peak CUDA allocated 137.0 / 1500.7 MiB. Erste Inferenz enthält Warm-up und ist kein fairer Durchsatzvergleich. Die fixe neuronale Fusion liegt bei Top1 nur um einen Treffer vor SigLIP2; die zwei Transformationstypen reagieren unterschiedlich. Ein Vorteil in dieser Spielzeug-Fixierung beweist keine Überlegenheit in realen Alben, keine native iPhone-Latenz/Energie/Qualität und keine statistische Signifikanz. Kein Modellbeschluss. Nächster Forschungsentwurf: gepinnter unabhängiger und legaler öffentlicher Testbestand mit gruppenweisem Holdout, stärkere klassische Baselines, MobileCLIP als gerätenaher Vergleich, getrennte Abfrage-Slices, gepaarte Unsicherheitsanalyse und Ablation; erst tatsächliche kostenlose Quote und bestehende Freigaben vor neuem Lauf prüfen. Bisherige Quotenmessung vor GPU-Start ist nicht mehr aktuell; keine erneute Einreichung und keine Rechnung als geprüft behauptet.

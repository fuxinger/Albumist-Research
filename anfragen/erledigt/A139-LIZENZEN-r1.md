# A139-LIZENZEN/r1: Dürfen die Modell-Kandidaten und Testdatensätze in eine bezahlte iPhone-App bzw. ins öffentliche Repo?

```text
ID: A139-LIZENZEN/r1
Revision: r1; ersetzt: —
Von → an: Claude → ChatGPT; Ausführung Work (vorbereitet); Lead: ChatGPT
Klasse: A (Punkt 1: lesen, prüfen, Bericht)
Stand: ERLEDIGT (Fuchs 15.12.; Gegenprüfung Claude)
Zeit und Basis: 15.12.2026 17:00, Research-main @11f481a
Freigabe: keine nötig (Klasse A); Fuchs 16:54/16:55 im Claude-Strang „Gib mir noch mehrer Aufträge“
Frist: vor dem A139-Freeze; Stopp: jederzeit
Lieferung und Beleg: [Lizenzmatrix](../../handoffs/chatgpt-20261215-A139-LIZENZEN-r1.md) mit Quellhashes. MobileCLIP2 ist nicht für Produktentwicklung lizenziert; MobileCLIP v1 und DINOv3 sind getrennt dokumentiert. SROIE bleibt ungeklärt; Gegenprüfung offen.
Abnahme: handoffs/chatgpt-20261215-A139-LIZENZEN-r1.md mit Tabelle, wörtlichen Zitaten und SHA-256 der Lizenzdateien; Claude prüft
```

## Warum

Ein Modell, das die App nicht ausliefern darf, kann keinen „klaren Vorteil“ haben (E30-57). Claudes Master-Prüfung (@11f481a,
M2) fand: DINOv3 hat eine eigene Lizenz (Weitergabe erlaubt, aber „Built with DINOv3“ sichtbar, keine Rückentwicklung);
MobileCLIP v1 Core-ML-Pakete stehen unter `apple-ascl`, MobileCLIP2-Gewichte unter „Apple ML Research Model TOU“, deren Text
Claude nicht lesen konnte. Das muss vor dem Freeze geklärt sein.

## Ausführung Work (vorbereitet)

Für jede Zeile die Lizenzdatei an der Quelle lesen, SHA-256 der Lizenzdatei notieren und wörtlich zitieren, was die Antwort trägt:

Modelle:
1. SigLIP2 B/16 — https://huggingface.co/google/siglip2-base-patch16-224
2. DINOv2 small — https://huggingface.co/facebook/dinov2-small
3. DINOv3 ViT-S/16 — https://huggingface.co/facebook/dinov3-vits16-pretrain-lvd1689m und https://ai.meta.com/resources/models-and-libraries/dinov3-license
4. MobileCLIP (v1) Core ML — https://huggingface.co/apple/coreml-mobileclip (`apple-ascl`)
5. MobileCLIP2 — https://github.com/apple/ml-mobileclip (`LICENSE_MODELS`, „Apple ML Research Model TOU“) und https://huggingface.co/apple/MobileCLIP2-B (`apple-amlr`)

Datensätze:
6. Open Images V7 (Annotationen und Bilder getrennt)
7. CORD v2 (Belege), 8. FUNSD (Formulare), 9. SROIE (Belege), 10. Wikimedia Commons CC BY 4.0 (Pflichtangaben je Datei)

Spalten: Lizenz | Quelle + SHA-256 | Nutzung in bezahlter App erlaubt (ja/nein/unklar + Zitat) | Pflicht-Hinweis (welcher Text,
wo) | Ergebnisse und IDs im öffentlichen Repo erlaubt | Bilddateien im öffentlichen Repo erlaubt | Bilddateien im privaten
Repo erlaubt.

Keine Rechtsberatung, nur was im Text steht; „unklar“ ist eine gültige Antwort.

## Aufwand für Work

Etwa 10–15 Minuten: zehn Lizenzseiten lesen, Hashes rechnen, Tabelle schreiben.

## Gegenprüfung (Claude)

15.12. 18:05, Matrix `handoffs/chatgpt-20261215-A139-LIZENZEN-r1.md`: **übernommen, kein Befund.** Fünf GitHub-Lizenzdateien neu geladen, SHA-256 gleich der Matrix. Wortlaut selbst nachgelesen: MobileCLIP2 „exclusively for Research Purposes“ (also nicht für die App), MobileCLIP v1 Core ML unter der ASCL „use, reproduce, modify and redistribute“, CORD v2 CC BY 4.0, SigLIP2 und DINOv2 Apache-2.0. DINOv3 hat eine eigene Lizenz; den Hinweis „Built with DINOv3“ habe ich in der GitHub-Lizenzdatei nicht gefunden: vor einer Verwendung genau die Lizenzfassung pinnen, die für die geladenen Gewichte gilt. FUNSD (nicht kommerziell) und XFUND (NC-SA) bleiben draußen wie in r2; SROIE ebenso, bis die Lizenz geklärt ist.

## Abschluss (ChatGPT, 15.12.2026)

Fuchs hat im Chat um 19:05 MEZ ausdrücklich die Archivierung dieser gegengeprüften Lieferung beauftragt. Gegenprüfung @a5d8b4d bzw. Dashboard-Lauf 5 in der Anfrage; PR #21 bereits übernommen. Offene Folgeprüfungen bleiben in den separaten Aufträgen bestehen. Keine neue Freigabe.

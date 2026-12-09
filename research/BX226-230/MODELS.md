# Modellrollen und technische Konkurrenz
Quellenabruf 2026-12-09; keine vollständige SOTA-Rangliste, keine neue Gewichts-/Produktfreigabe.

| Kandidat | Rolle | Status |
|---|---|---|
| Apple Vision ClassifyImageRequest + separate FeaturePrint API | Native Klassifikation / visueller Referenzarm | SDK/Device fehlen; kein Lauf |
| Google SigLIP2 Base/16 224 | Mehrsprachige Bild-Text-Semantik | Apache-2.0 laut Karte; Revision 0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e als Kandidat; konkrete Gewichte/Tokenizer/Hashes fehlen |
| DINOv2 ViT-S/14 | Visuelle Instanz / Korrespondenz | Apache-2.0 auch Gewichte laut Projekt; HF Revision 8c0210022ead0e9012784aecff426ff6613bf835, nicht lokal verfügbar |
| DINOv3 ConvNeXt-Tiny / ViT-S | neuere visuelle Merkmale | separate Lizenz; konkretes Gate offen |
| Meta Perception Encoder | Bild-/Text-/Video-Referenz | LICENSE.PE und konkrete Checkpoint-Kette prüfen |
| SSCD disc_mixup | Copy-Spezialist | MIT-Code; Gewichtsrechte und Bytes offen |
| MobileCLIP2-B | nur dokumentierter mobiler Vergleich | Research-Lizenz schließt Produktentwicklung aus; nicht ausgeführt, nicht vorgeschlagen |
| ORB/SIFT OpenCV | klassische Pixelkorrespondenz | tatsächlich ausgeführt, zusätzlich selbst implementierte Hash-/HSV- und logistische Fusion |

DNS-Fehler für HF SigLIP2 config, PyTorch MobileNetV3, Meta SSCD. Alternative Downloadversuche für gepinnte SigLIP2 config und DINOv2 safetensors erfolglos. transformers/onnxruntime und Apple SDK fehlen. Kein neues neuronales Modell ausgeführt. Rechte für Code, Gewicht, Tokenizer, Konverter, Daten und Derivate getrennt; I35-01 unverändert.

## Öffentliche Quellen
- https://developer.apple.com/documentation/vision/classifyimagerequest
- https://developer.apple.com/documentation/vision/generateimagefeatureprintrequest
- https://github.com/google-research/big_vision
- https://huggingface.co/google/siglip2-base-patch16-224/tree/0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e
- https://github.com/facebookresearch/dinov2/blob/main/README.md
- https://github.com/facebookresearch/dinov2/blob/main/LICENSE
- https://huggingface.co/facebook/dinov2-small
- https://github.com/facebookresearch/dinov3/blob/main/LICENSE.md
- https://github.com/facebookresearch/perception_models
- https://github.com/facebookresearch/perception_models/blob/main/LICENSE.PE
- https://github.com/facebookresearch/sscd-copy-detection
- https://github.com/facebookresearch/sscd-copy-detection/blob/main/LICENSE
- https://huggingface.co/apple/MobileCLIP2-B/blob/main/LICENSE
- https://docs.opencv.org/4.x/d5/d6f/tutorial_feature_flann_matcher.html
- https://ai.meta.com/datasets/disc21-dataset/
- https://github.com/RAIVNLab/sugar-crepe
- https://github.com/ilias-vrg/ilias
- https://scikit-image.org/docs/stable/api/skimage.data.html
- https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_sample_images.html

## Konkurrenz – tatsächlich gelesene Quellcode-/Dokumentationsansichten
Immich sucht Duplikatkandidaten über smart_search.embedding mit Vektordistanz, einstellbare Distanz und Filter; Review/Keep-Vorschläge und Berechtigungen bei Auflösung. Keine gemessene Immich-Fehlerrate, kein Nachbau oder Einsatz. Dies liefert einen technischen Vergleichsansatz, aber ähnliche Embeddings sind kein Beweis derselben Aufnahme.
- https://github.com/immich-app/immich/blob/main/server/src/repositories/duplicate.repository.ts
- https://github.com/immich-app/immich/blob/main/server/src/services/duplicate.service.ts
PhotoPrism dokumentiert verschiedene lokale, Server- und Cloud-Klassifikationswege; Nextcloud Recognize getrennte Objekt-, Landmark- und Videoaufgaben.
- https://github.com/photoprism/photoprism-docs/blob/develop/docs/user-guide/ai/index.md
- https://github.com/nextcloud/recognize
Apple Photos dokumentiert natürliche Suchbeschreibungen, Erinnerungsfilme und Duplikate; keine Vermutung über proprietäre Modellarchitektur.
- https://support.apple.com/en-mide/guide/iphone/iphf7de217f0/ios
- https://support.apple.com/en-la/102260
Alle main/develop-Webansichten nicht als unveränderliche Pins ausgeben. Kein kommerzieller App-Hands-on-Vergleich.

# BX256–270 — Block 1 partial checkpoints
- [BX256–260 OCR](bx260/REPORT.md)
- [BX261–265 evidence fusion](bx265/REPORT.md)
- [BX266–270 integrated countercheck](bx270/REPORT.md)
- [Compact measurements and raw hashes](summary.md)
17 original research files verified against local Git blob hashes. Full raw outputs/logs and additional verifier in the external nested delta BX270 (archive index); not all raw data replicated in Git. All experiments on generated documents and/or synthetic location evidence, actual Tesseract 5.5.0 with known language and restricted lexicon; no new neural inference. Versions OpenCV 4.13.0, NumPy 2.3.5, installed DejaVuSans and traineddata hashes in raw output.
Reproduce from directory structure bx260/265/270 (extract nested deltas into common root): cd bx260; python probe.py results.json; python stress.py stress.json; python iteration2.py iteration2.json; python deskew.py deskew.json; python verify_deskew.py deskew.json verify_deskew.json. cd ../bx265; python fusion.py ../bx260/results.json fusion.json. cd ../bx270; python graph.py ../bx260/iteration2.json graph.json; python verify.py .. verify.json. Deskew timing nondeterministic; raw data hashes refer to archived exact results. No product acceptance. Existing BX245 master missing locally, delta does not replace it.

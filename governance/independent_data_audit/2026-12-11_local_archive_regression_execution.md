# Local archive regression execution — 2026-12-11

Executed `python -m unittest -v test_archive_resume_local` in a local Linux sandbox against downloader blob `f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6` and test blob `00319c2d596583d311e485ccc3654b7799c8dd99` (test commit `3b0916ad5d4f64db224dfba3995c49369de7c9b1`). Direct raw GitHub retrieval failed DNS resolution; source was reconstructed from retrieved text and both Git blob hashes matched before execution.

Result: 1 test passed; simulated committed bytes increased from 8 to 16, corruption rejected, zero admitted images. No real data, network download, Oracle execution, new resources or scientific model tests. This establishes only the tested local behavior; storage reserve, interruption between data fsync and state update, publisher change and timeout cases remain open.

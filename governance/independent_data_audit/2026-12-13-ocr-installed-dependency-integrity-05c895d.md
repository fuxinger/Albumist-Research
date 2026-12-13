# Independent OCR reproducibility audit — 2026-12-13

Scope: public source and independently generated synthetic files only. No private receipts, corpus material, derived private data or private identifiers in this report. Baseline main 5cb7f761ee298c4bb0dca7024d452a71c03ba5d1. Target research/provider/oci_trial_master_v1/tasks/t07_ocr_runtime_isolated_v2.py, blob 05c895d007bdf2af2a1a4561c7d0c62da86eae75, source commit 78133ae0cf250ea151497b74a058e89909ca9e9d.

## Finding A — archive verification does not establish installed dependency integrity

The installed_metadata stage verifies package metadata name/version/build and available digests, plus the size and SHA256 of cached archives. It does not read the installed payload files listed in conda-meta records. The runtime stage separately hashes the engine and selected language files, not its loaded libraries. The English smoke test is valuable but does not exercise all library functionality.

Actual isolated Python 3.13.5 execution of the metadata block (from meta=list(...) through report.update(...), comments omitted), and unchanged need/sha helpers, on one synthetic package row and temporary paths. Worker preflight, real package count, runtime, telemetry and installation were NOT executed. No actual package was installed. Four cases, in sequence:

| Case | Observed metadata-stage result |
|---|---|
| Baseline synthetic archive and installed file | accepted, archives=1 |
| Changed installed lib/libfixture.so | accepted, archives=1 |
| Missing installed lib/libfixture.so | accepted, archives=1 |
| Same-size changed cached archive | rejected CACHED_ARCHIVE_HASH |

For all three accepted cases: installed_version_build_matches_plan=True, package_archives_sha256_verified=1, missing_sha_metadata=0, missing_md5_metadata=0. This is a scope limitation, not evidence of actual runtime corruption. A missing required library could independently fail the later smoke test; the probe does not claim whole-worker acceptance.

### Reproduce locally without running the worker

Extract the exact metadata block from the pinned source by line boundaries; dedent and execute it in a temporary namespace as below. No telemetry or subprocess invocation.

```python
import hashlib, json, tempfile, textwrap
from pathlib import Path
from t07_ocr_runtime_isolated_v2 import need, sha
import t07_ocr_runtime_isolated_v2 as m
src = Path(m.__file__).read_text()
start = src.index("            meta=list(")
end = src.index("            stage='runtime'", start)
block = textwrap.dedent(src[start:end])
with tempfile.TemporaryDirectory() as d:
    prior = Path(d)
    prefix = prior/'env'
    (prefix/'conda-meta').mkdir(parents=True)
    (prefix/'lib').mkdir()
    cache = prior/'mamba-root'/'pkgs'
    cache.mkdir(parents=True)
    raw = b'archive fixture'
    archive = cache/'libfixture.conda'
    archive.write_bytes(raw)
    row = dict(name='libfixture', version='1', build='0',
               url='https://conda.anaconda.org/conda-forge/linux-aarch64/libfixture.conda',
               size=len(raw), md5=hashlib.md5(raw).hexdigest(),
               sha256=hashlib.sha256(raw).hexdigest())
    lib = prefix/'lib'/'libfixture.so'
    lib.write_bytes(b'original dependency')
    (prefix/'conda-meta'/'libfixture.json').write_text(json.dumps(
        dict(row, files=['lib/libfixture.so'])))
    def check():
        ns = dict(PRIOR=prior, PREFIX=prefix, rows=[row], need=need,
                  sha=sha, json=json, report={})
        exec(block, ns)
        return ns['report']
    assert check()['package_archives_sha256_verified'] == 1
    lib.write_bytes(b'changed dependency')
    assert check()['package_archives_sha256_verified'] == 1
    lib.unlink()
    assert check()['package_archives_sha256_verified'] == 1
    archive.write_bytes(b'x'*len(raw))
    try:
        check()
    except ValueError as e:
        assert str(e) == 'CACHED_ARCHIVE_HASH'
    else:
        raise AssertionError('modified archive accepted')
```

## Finding B — historical language execution is not exercised

Static source inspection: the model inventory hashes selected traineddata files, including historical alternatives, while the sole generated smoke invokes -l eng --psm 7 and compares ASCII text. A hash is not a successful historical language load or a functional check. No language-model quality is inferred. No additional OCR was executed for this audit.

## Small next step for coordinator

Before comparative OCR measurement, add a read-only runtime fingerprint of actual resolved libraries and relevant loaded files, pin the execution environment and verify the installed file inventory where trustworthy per-file digests are available. Account for legitimate prefix relocation; do not compare unrelocated package bytes naively. Record missing digest coverage separately. Add bounded language-specific smoke for the selected German and historical models, including a recorded model load and pinned fixture, clearly separate from corpus accuracy and scientific admission. No reinstall, new acquisition or remote execution is requested by this audit. Preserve the existing successful English smoke evidence at its proper scope.

No changes to scientific gates, owner authorization, mandates, metrics, queues, resources or research/product code. No paid resources used.

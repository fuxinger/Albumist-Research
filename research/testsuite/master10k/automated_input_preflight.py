"""Development-media input preflight; never a model launch receipt."""
import io
import json
import warnings
from pathlib import Path
from collections import Counter
from PIL import Image, ImageFile
from automated_media_evidence import validate, sha, hexpin, need
from frozen_media_reader import FrozenMediaReader

SCHEMA = 'albumist-automated-input-v1'
CONTRACT = 'albumist-automated-input-contract-v1'
STATUS = 'PASS_AUTOMATED_DEVELOPMENT_PREFLIGHT_ONLY'
MAX_BYTES = 128 * 1024**2
MAX_PIXELS = 100_000_000


def verify(manifest_raw, root, contract_raw, trusted_contract_sha256):
    """The expected contract hash must be supplied by a trusted caller,
    never derived from an untrusted manifest or producer receipt.
    No holdout bytes or unsupported media are opened by this function.
    """
    need(hexpin(trusted_contract_sha256) and
         sha(contract_raw) == trusted_contract_sha256, 'contract digest')
    c = json.loads(contract_raw)
    need(c.get('schema') == CONTRACT and c.get('scope') == 'development-only'
         and c.get('manifest_sha256') == sha(manifest_raw), 'contract scope')
    m = json.loads(manifest_raw)
    need(m.get('schema') == SCHEMA and m.get('frozen') is True,
         'manifest scope')
    rows = m.get('rows')
    need(isinstance(rows, list) and rows, 'empty media scope')
    # Reject the entire request before opening any media, not a partial pass.
    for r in rows:
        need(r.get('split') in ('dev', 'validation'), 'holdout prohibited')
        need(r.get('kind') not in ('video', 'pdf'), 'decoder not supported')
        need(type(r.get('bytes')) is int and 0 < r['bytes'] <= MAX_BYTES,
             'media byte limit')
    report = validate(rows, root, c['evidence'], c['policy'])
    need(report['status'] == 'AUTOMATED_EVIDENCE_STRUCTURE_VERIFIED',
         'evidence status')
    counts = Counter()
    need(not ImageFile.LOAD_TRUNCATED_IMAGES, 'truncated image mode')
    with FrozenMediaReader(Path(root)) as reader:
        for r in rows:
            raw = reader.bytes(r)
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw)) as im:
                    need(im.width * im.height <= MAX_PIXELS, 'pixel limit')
                    need(getattr(im, 'n_frames', 1) == 1, 'multiframe unsupported')
                    im.verify()
                with Image.open(io.BytesIO(raw)) as im:
                    im.load()
            counts[r['kind']] += 1
    return dict(status=STATUS, manifest_sha256=sha(manifest_raw),
                contract_sha256=trusted_contract_sha256,
                policy_sha256=report['policy_sha256'],
                evidence_sha256=report['evidence_sha256'],
                rows=len(rows), decoded=len(rows), kinds=dict(counts),
                manual_media_review=False, holdout_used=False,
                model_tests_authorized=False, scientific_admission=False)

#!/usr/bin/env python3
"""Verify only materialized research corpus assets. No network or media execution."""
import hashlib
import json
from pathlib import Path
import sys


def verify(repo: Path) -> dict:
    repo = repo.resolve()
    datasets = repo / 'research' / 'datasets'
    seen = set()
    counts = {}
    errors = []
    manifests = sorted(datasets.glob('*/manifest.json'))
    if not manifests:
        raise ValueError('No corpus manifests found')
    for manifest in manifests:
        kind = manifest.parent.name
        records = json.loads(manifest.read_text(encoding='utf-8'))['files']
        counts[kind] = {'files': 0, 'bytes': 0}
        for record in records:
            rel = record['path']
            try:
                path = (repo / rel).resolve()
                if not path.is_relative_to(manifest.parent.resolve()) or rel in seen:
                    raise ValueError('duplicate or out-of-corpus path')
                seen.add(rel)
                data = path.read_bytes()
                if len(data) != record['bytes']:
                    raise ValueError('size mismatch')
                if hashlib.sha256(data).hexdigest() != record['sha256']:
                    raise ValueError('SHA-256 mismatch')
                blob = b'blob ' + str(len(data)).encode('ascii') + b'\0' + data
                if hashlib.sha1(blob).hexdigest() != record['sha']:
                    raise ValueError('Git blob mismatch')
                if path.suffix.lower() == '.jpg' and not data.startswith(b'\xff\xd8'):
                    raise ValueError('JPEG signature mismatch')
                if path.suffix.lower() == '.mp4' and data[4:8] != b'ftyp':
                    raise ValueError('MP4 signature mismatch')
                if path.suffix.lower() == '.webm' and not data.startswith(b'\x1a\x45\xdf\xa3'):
                    raise ValueError('WebM signature mismatch')
                counts[kind]['files'] += 1
                counts[kind]['bytes'] += len(data)
            except (OSError, ValueError, KeyError) as exc:
                errors.append({'path': rel, 'error': str(exc)})
    return {'counts': counts, 'errors': errors}


if __name__ == '__main__':
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
    result = verify(root)
    print(json.dumps(result, indent=2))
    sys.exit(bool(result['errors']))

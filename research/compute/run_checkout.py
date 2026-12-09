#!/usr/bin/env python3
"""Run the entire registered pipeline in a clean, pinned local checkout; print only evidence pointers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checkout', type=Path, required=True)
    p.add_argument('--expected-head', required=True)
    p.add_argument('--out', type=Path, required=True)
    for key in ('source', 'pin', 'decoder', 'model', 'model-half', 'prepared', 'resume', 'delta'):
        p.add_argument('--' + key, type=Path)
    p.add_argument('--jobs', type=int, choices=range(1, 5), default=3)
    p.add_argument('--timeout', type=int, default=1800)
    a = p.parse_args()
    root, out = a.checkout.resolve(), a.out.resolve()
    if not re.fullmatch(r'[0-9a-f]{40}', a.expected_head) or a.timeout <= 0:
        p.error('full lowercase Git SHA and positive timeout required')
    if root == out or root in out.parents:
        p.error('evidence directory must be outside checkout')
    if git(root, 'rev-parse', '--show-toplevel') != str(root):
        p.error('checkout must be repository root')
    if git(root, 'rev-parse', 'HEAD') != a.expected_head or git(root, 'status', '--porcelain', '--untracked-files=all'):
        p.error('HEAD mismatch or dirty checkout')
    script = root / 'research/testsuite/pipeline.py'
    base = [sys.executable, str(script), '--root', str(root)]
    env = dict(os.environ)
    env.pop('PYTHONOPTIMIZE', None)
    registry = json.loads(subprocess.check_output(base + ['--list'], cwd=root, env=env))
    expected = registry['profiles']['all']
    if not expected or len(expected) != len(set(expected)) or set(expected) != set(registry['stages']):
        p.error('invalid complete stage registry')
    out.mkdir(parents=True, exist_ok=False)
    cmd = base + ['--profile', 'all', '--out', str(out / 'run'), '--jobs', str(a.jobs), '--timeout', str(a.timeout)]
    for key in ('source', 'pin', 'decoder', 'model', 'model-half', 'prepared', 'resume', 'delta'):
        v = getattr(a, key.replace('-', '_'))
        if v is not None:
            cmd += ['--' + key, str(v.resolve())]
    (out / 'command.json').write_text(json.dumps(cmd, indent=2) + '\n')
    with (out / 'execution.log').open('wb') as log:
        rc = subprocess.run(cmd, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    report = out / 'run/pipeline.json'
    errors, records = [], []
    expected_aux = set()
    if any(x.startswith('archive-') for x in expected) and a.prepared is None:
        expected_aux.add('prepare')
    if 'archive-fresh' in expected and (a.source is None or a.pin is None):
        expected_aux.add('restore-source')
    try:
        data = json.loads(report.read_text())
        records = data['stages']
        ids = [r['id'] for r in records]
        if data['profile'] != 'all' or data['omitted'] or len(ids) != len(set(ids)) or set(ids) != set(expected) | expected_aux:
            errors.append('incomplete or inconsistent stage coverage')
        if any(r['status'] not in ('PASS', 'FAIL', 'BLOCKED') for r in records):
            errors.append('invalid status')
    except (OSError, ValueError, KeyError, TypeError) as e:
        errors.append('unreadable report: ' + type(e).__name__)
        records = []
    counts = {k: sum(r.get('status') == k and r.get('id') in expected for r in records) for k in ('PASS', 'FAIL', 'BLOCKED')}
    auxiliary = {r['id']: r.get('status') for r in records if r.get('id') in expected_aux}
    if git(root, 'rev-parse', 'HEAD') != a.expected_head or git(root, 'status', '--porcelain', '--untracked-files=all'):
        errors.append('checkout changed during execution')
    if bool(rc) != any(r.get('status') != 'PASS' for r in records):
        errors.append('return code/status disagreement')
    files = sorted(x for x in out.rglob('*') if x.is_file() and not x.is_symlink())
    manifest = {str(x.relative_to(out)): {'sha256': digest(x), 'bytes': x.stat().st_size} for x in files}
    m = out / 'manifest.json'
    m.write_text(json.dumps(manifest, sort_keys=True, indent=2) + '\n')
    summary = {'head': a.expected_head, 'expected': len(expected), 'counts': counts, 'auxiliary': auxiliary, 'returncode': rc,
               'nonpass': [r.get('id') for r in records if r.get('status') != 'PASS'], 'errors': errors,
               'manifest_sha256': digest(m), 'files': len(manifest),
               'pass': not errors and rc == 0 and counts['PASS'] == len(expected),
               'scope': 'Registered pipeline only; not scientific or product acceptance'}
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, separators=(',', ':')))
    return 0 if summary['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())

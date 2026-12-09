#!/usr/bin/env python3
"""Offline, pinned, leaf-balanced bulk import. No network, push, CI or product writes."""
import argparse
import csv
import hashlib
import io
import json
import os
import re
import subprocess
from collections import defaultdict, deque
from pathlib import Path
from PIL import Image, ImageFile

SOURCE = 'spMohanty/PlantVillage-Dataset'
PIN = '7f7ecc7e1eaca78107e3affe7cb5abd9427e139a'
BASE = Path('research/datasets/git2000/plantvillage')
LICENSE = 'CC BY-SA 3.0'
SEED = 'albumist-plantvillage-breadth-v1'
MEDIA = re.compile(r'\.(?:jpe?g|png|webp|tiff?|bmp|mp4|webm)$', re.I)
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
ImageFile.LOAD_TRUNCATED_IMAGES = False

def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], env=ENV)

def tree(root, *args):
    result = {}
    for entry in git(root, 'ls-tree', '-z', *args).split(b'\0'):
        if not entry:
            continue
        info, path = entry.split(b'\t', 1)
        mode, kind, sha = info.decode('ascii').split()
        result[path.decode('utf-8')] = (mode, kind, sha)
    return result

def map_rows(raw):
    out = {}
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        name, leaf = row.get('File Name', ''), row.get('Leaf #', '')
        if not name or not re.fullmatch(r'[1-9]\d*(?:\.0+)?', leaf or ''):
            continue
        g = str(int(leaf.split('.')[0]))
        if name in out and out[name] != g:
            raise ValueError('conflicting leaf map: ' + name)
        out[name] = g
    return out

def plan(rgb, maps, class_trees, excluded_leaves, excluded_blobs):
    groups = defaultdict(list)
    for p, (mode, kind, sha) in rgb.items():
        parts = p.split('/')
        if len(parts) != 4 or parts[:2] != ['raw', 'color'] or mode != '100644' or kind != 'blob':
            continue
        cls, name = parts[2:]
        if cls not in maps or cls not in class_trees or not re.search(r'\.jpe?g$', name, re.I) or '___' not in name:
            continue
        if any('..' in x or '\\' in x for x in (cls, name)):
            raise ValueError('unsafe path')
        if sha in excluded_blobs:
            continue
        map_sha, mp = maps[cls]
        group = mp.get(name.split('___', 1)[1])
        leaf = cls + ':' + group if group else None
        if not leaf or leaf in excluded_leaves:
            continue
        groups[leaf].append(dict(sourcePath=p, sourceBlob=sha, leaf=leaf, **{'class': cls}, mapBlob=map_sha, sourceTree=class_trees[cls]))
    rank = lambda s: hashlib.sha256((SEED + '\0' + s).encode()).hexdigest()
    queues = defaultdict(list)
    for leaf, candidates in groups.items():
        queues[candidates[0]['class']].append(min(candidates, key=lambda x: rank(x['sourcePath'])))
    qs = {c: deque(sorted(rows, key=lambda x: rank(x['leaf']))) for c, rows in queues.items()}
    chosen, used = [], set(excluded_blobs)
    while any(qs.values()):
        for cls in sorted(qs):
            if qs[cls]:
                x = qs[cls].popleft()
                if x['sourceBlob'] not in used:
                    chosen.append(x)
                    used.add(x['sourceBlob'])
    return chosen

def checked_photo(raw, expected):
    blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    if blob != expected or not raw.startswith(b'\xff\xd8') or not raw.endswith(b'\xff\xd9'):
        raise ValueError('bad source blob or non-JPEG')
    with Image.open(io.BytesIO(raw)) as im:
        if im.format != 'JPEG' or im.mode != 'RGB' or im.size != (256, 256):
            raise ValueError('unexpected image contract')
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
    return hashlib.sha256(raw).hexdigest()

def clean(root):
    if git(root, 'status', '--porcelain', '--untracked-files=normal'):
        raise RuntimeError('destination dirty; inspect before importing')

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', required=True, type=Path, help='Local source Git object store containing exact pinned commit and selected blobs')
    ap.add_argument('--dest', required=True, type=Path, help='Local Albumist-Research checkout on main')
    ap.add_argument('--limit', type=int, default=50)
    ap.add_argument('--batch-size', type=int, default=50)
    ap.add_argument('--commit', required=True, action='store_true', help='Explicitly create local commits; never push')
    a = ap.parse_args()
    if not 1 <= a.limit <= 2000 or not 1 <= a.batch_size <= 50:
        ap.error('limit 1..2000, batch-size 1..50')
    src, dst = a.source.resolve(), a.dest.resolve()
    if src == dst or git(src, 'rev-parse', PIN + '^{commit}').decode().strip() != PIN:
        raise RuntimeError('source pin mismatch')
    if git(dst, 'branch', '--show-current').decode().strip() != 'main' or not (dst / 'governance/METHODIK.md').is_file() or not (dst / BASE / 'PROTOCOL.md').is_file():
        raise RuntimeError('expected research main checkout, with protocol')
    clean(dst)
    existing = tree(dst, '-r', 'HEAD')
    excluded_blobs = {v[2] for p, v in existing.items() if v[1] == 'blob' and MEDIA.search(p)}
    excluded_leaves, hashes = set(), set()
    for f in (dst / BASE).glob('batch-*.json'):
        m = json.loads(f.read_text())
        if (m['source'], m['ref'], m['license']) != (SOURCE, PIN, LICENSE):
            raise RuntimeError('existing provenance mismatch')
        for r in m['records']:
            excluded_leaves.add(r['leaf']); hashes.add(r['sha256'])
    old = dst / 'research/datasets/git2000'
    for f in old.glob('batch-*.json'):
        hashes.update(r['sha256'] for r in json.loads(f.read_text())['items'])
    if (old / 'bulk-manifest.json').exists():
        hashes.update(r['sha256'] for r in json.loads((old / 'bulk-manifest.json').read_text()))
    prior = dst / 'research/datasets/git1000/PROGRESS.json'
    if prior.exists():
        for f in json.loads(prior.read_text())['newBatches']:
            hashes.update(re.findall(r'\b[0-9a-f]{64}\b', (dst / f).read_text(), re.I))
    rawtree = tree(src, '-r', PIN, 'raw/color', 'leaf_grouping/filtered_leafmaps')
    class_trees = {k: v[2] for k, v in tree(src, PIN + ':raw/color').items() if v[1] == 'tree'}
    maps = {}
    for p, v in rawtree.items():
        if p.startswith('leaf_grouping/filtered_leafmaps/') and p.endswith('.csv') and v[1] == 'blob':
            cls = Path(p).stem
            maps[cls] = (v[2], map_rows(git(src, 'cat-file', 'blob', v[2])))
    chosen = plan(rawtree, maps, class_trees, excluded_leaves, excluded_blobs)
    if len(chosen) < a.limit:
        raise RuntimeError(f'only {len(chosen)} eligible known leaf groups, requested {a.limit}')
    for start in range(0, a.limit, a.batch_size):
        clean(dst)
        batch, records = [], defaultdict(list)
        for x in chosen[start:min(start + a.batch_size, a.limit)]:
            raw = git(src, 'cat-file', 'blob', x['sourceBlob'])
            sha = checked_photo(raw, x['sourceBlob'])
            if sha in hashes:
                raise RuntimeError('duplicate SHA256; inspect rather than inflate')
            hashes.add(sha)
            cls = x['class']
            p = BASE / 'photos' / cls / Path(x['sourcePath']).name
            if (dst / p).exists():
                raise RuntimeError('existing destination')
            batch.append((p, raw))
            records[cls].append(dict(path=p.as_posix(), sourcePath=x['sourcePath'], sourceBlob=x['sourceBlob'], sha256=sha, bytes=len(raw), leaf=x['leaf'], **{'class': cls}))
        for cls, rs in records.items():
            x = next(q for q in chosen[start:min(start + a.batch_size, a.limit)] if q['class'] == cls)
            p = BASE / ('batch-bulk-' + cls + '-' + rs[0]['sha256'][:12] + '.json')
            m = dict(source=SOURCE, ref=PIN, license=LICENSE, author='Mohanty, Hughes and Salathé; PlantVillage', mapBlob=x['mapBlob'], sourceTree=x['sourceTree'], records=rs)
            batch.append((p, (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode()))
        for p, raw in batch:
            if (dst / p).exists():
                raise RuntimeError('path collision')
            (dst / p).parent.mkdir(parents=True, exist_ok=True)
            (dst / p).write_bytes(raw)
        git(dst, 'add', '--', *(p.as_posix() for p, _ in batch))
        git(dst, 'commit', '-m', f'Import {sum(map(len, records.values()))} pinned PlantVillage original RGB photos')
        head = git(dst, 'rev-parse', 'HEAD').decode().strip()
        for rs in records.values():
            for r in rs:
                if git(dst, 'rev-parse', head + ':' + r['path']).decode().strip() != r['sourceBlob']:
                    raise RuntimeError('commit readback mismatch')
        clean(dst)
        print(json.dumps({'localCommit': head, 'photos': sum(map(len, records.values())), 'scope': 'local commit only, no push or scientific admission'}), flush=True)

if __name__ == '__main__':
    main()

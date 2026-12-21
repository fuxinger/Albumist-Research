"""Aggregate offline LEB refurbishment pages. Never retrieve or print media or names."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

RESIDENTIAL = {'Private Residential', 'Public Residential'}
SECTORS = RESIDENTIAL | {'Commercial', 'Public', '-'}
RANGE = re.compile(r'<div id="topprojectcount"><b>Showing</b> (\d+) - (\d+)<span> of (\d+) projects')
CARD = re.compile(r'<div class="imgcont"><a href="viewproject.php\?id=(\d+)"[^>]*><img src="([^"]+)"')


def parse_page(html):
    bounds, = RANGE.findall(html)
    start, end, total = map(int, bounds)
    chunks = CARD.split(html)[1:]
    if not 1 <= start <= end <= total or len(chunks) != 3 * (end-start+1):
        raise ValueError('incomplete page')
    records = []
    for i in range(0, len(chunks), 3):
        key, src, block = chunks[i:i+3]
        heading, = re.findall(r'<h3><a href="viewproject.php\?id=(\d+)"', block)
        kind, = re.findall(r'<b>Project type</b></td><td>([^<]+)', block)
        sector, = re.findall(r'<b>Sector</b></td><td>([^<]+)', block)
        if key != heading or kind != 'Refurbishment' or sector not in SECTORS:
            raise ValueError('unexpected project or filter')
        linked = src.startswith(f'media/projects/{key}/thumbs/')
        if not linked and src != 'img/project-no-image-supplied.gif':
            raise ValueError('unknown preview type')
        records.append((int(key), sector, linked))
    return start, total, records


def inventory(pages):
    records, total = {}, None
    for html in pages:
        start, n, rows = parse_page(html)
        if start != len(records)+1 or total not in (None, n):
            raise ValueError('gap or changed inventory')
        total = n
        for key, sector, linked in rows:
            if key in records:
                raise ValueError('duplicate project')
            records[key] = (sector, linked)
    if len(records) != total:
        raise ValueError('missing pages')
    sectors = Counter(s for s, _ in records.values())
    previews = Counter(s for s, ok in records.values() if ok)
    canonical = ''.join(f'{k}\t{s}\t{int(ok)}\n' for k, (s, ok) in sorted(records.items()))
    return dict(projects=total, sectors=dict(sectors), preview_links=dict(previews),
                residential=sum(sectors[k] for k in RESIDENTIAL),
                residential_with_link=sum(previews[k] for k in RESIDENTIAL),
                sha256=hashlib.sha256(canonical.encode()).hexdigest(), qualified_groups=None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', type=Path, nargs='+')
    args = parser.parse_args()
    result = inventory(p.read_text(encoding='utf-8') for p in args.pages)
    print(json.dumps(result, indent=2, sort_keys=True))

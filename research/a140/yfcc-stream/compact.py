"""Compact private spool for the pinned YFCC SQLite parser. No downloader.
Only synthetic execution approved here. Real source requires private encrypted route,
source/schema/licence pins and approval. The spool is pseudonymised, not anonymous.
"""
import datetime as dt
import hashlib
import json
import mmap
import os
import shutil
import struct
from contextlib import ExitStack
from pathlib import Path
from itertools import groupby
from stream import exact, parse_page, require, u16, u32, Invalid

ROW = struct.Struct('>I32s20sqddB')  # page, full user HMAC, event HMAC, naive us, lat/lon float64, acc
LEAF = struct.Struct('>IHHH')
INDEX = struct.Struct('>Q')
U32 = struct.Struct('>I')
U16 = struct.Struct('>H')
EPOCH = dt.datetime(1970, 1, 1)
DEFAULT_CAP = 8 * 1024**3
BUCKET_CAP = 64 * 1024**2
MAX_GROUP = 100000


class Limit(Invalid):
    pass


class Budget:
    def __init__(self, cap):
        require(type(cap) is int and cap > 0)
        self.cap, self.used, self.peak = cap, 0, 0
    def add(self, n):
        if self.used + n > self.cap:
            raise Limit('logical spool budget exceeded')
        self.used += n
        self.peak = max(self.peak, self.used)
    def write(self, f, data, bucket_cap=None):
        if bucket_cap is not None and f.tell() + len(data) > bucket_cap:
            raise Limit("bucket budget exceeded during write")
        self.add(len(data))
        require(f.write(data) == len(data))


def newfile(p):
    return os.fdopen(os.open(p, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600), 'w+b')


def pack_row(page, row):
    user, eid, t, lat, lon, acc = row
    delta = dt.datetime.fromisoformat(t) - EPOCH
    us = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    return ROW.pack(page, bytes.fromhex(user), bytes.fromhex(eid[2:]), us, lat, lon, acc)


def unpack_row(raw):
    page, uid, eid, us, lat, lon, acc = ROW.unpack(raw)
    return page, (uid.hex(), 's-' + eid.hex(), (EPOCH + dt.timedelta(microseconds=us)).isoformat(), lat, lon, acc)


def records(f, width):
    while True:
        raw = f.read(width * 4096)
        if not raw:
            break
        require(len(raw) % width == 0)
        for i in range(0, len(raw), width):
            yield raw[i:i + width]


def marked(bits, page):
    return bool(bits[page >> 3] & (1 << (page & 7)))


def mark(bits, page):
    require(not marked(bits, page))  # cycle or multiple incoming reachable edges
    bits[page >> 3] |= 1 << (page & 7)


def bucket_files(directory, prefix, stack):
    return [stack.enter_context(newfile(directory / f'{prefix}{i:02x}.bin')) for i in range(256)]


def header_preflight(first, expected_bytes=None):
    """Header-only diagnostic; no user rows, not validation of the whole snapshot."""
    require(len(first)==100 and first[:16]==b'SQLite format 3\0')
    ps=u16(first,16); ps=65536 if ps==1 else ps
    require(512<=ps<=65536 and ps&(ps-1)==0 and first[18:20]==b'\1\1' and u32(first,56)==1 and u32(first,52)==0)
    require(u32(first,24)==u32(first,92) and ps-first[20]>=480)
    pages=u32(first,28); free=u32(first,36); trunk=u32(first,32)
    require(pages>=2 and free<=pages-2 and ((free==0 and trunk==0) or (free>0 and 2<=trunk<=pages)))
    if expected_bytes is not None: require(pages*ps==expected_bytes)
    return dict(page_size=ps,pages=pages,source_bytes=pages*ps,freelist_pages=free,
                freelist_bytes=free*ps,freelist_fraction=free/pages,
                minimum_index_bytes=8*(pages+1)+(pages+8)//8)


def scan_compact(source, directory, key, photo_marker, expected_sha256=None,
                 expected_bytes=None, cap=DEFAULT_CAP, bucket_cap=BUCKET_CAP):
    """One forward source read; bounded disk spool. On failure remove only own directory.
    Same selected fields / overflow skip policy as r1. Budget covers logical file bytes,
    not filesystem blocks, encryption overhead or final timeline export. No network I/O.
    """
    require(isinstance(key, bytes) and len(key) >= 32 and type(photo_marker) is int)
    require(type(bucket_cap) is int and bucket_cap > 0)
    first = exact(source, 100)
    require(first[:16] == b'SQLite format 3\0')
    ps = u16(first, 16); ps = 65536 if ps == 1 else ps
    require(512 <= ps <= 65536 and ps & (ps - 1) == 0 and first[18:20] == b'\1\1' and u32(first, 56) == 1 and u32(first, 52) == 0)
    require(u32(first, 24) == u32(first, 92))
    u = ps - first[20]; require(u >= 480)
    pages = u32(first, 28); require(pages >= 2)
    if expected_bytes is not None:
        require(pages * ps == expected_bytes)
    preflight = header_preflight(first, expected_bytes)
    budget = Budget(cap)
    # map: 0 invalid/unparsed, 1 leaf, >=2 offset into children file plus 2
    map_size = 8 * (pages + 1)
    bits_size = (pages + 8) // 8
    budget.add(map_size + bits_size)
    directory = Path(directory)
    directory.mkdir(mode=0o700)  # exclusive; never delete existing paths
    try:
        h = hashlib.sha256(first)
        with ExitStack() as stack:
            idx = stack.enter_context(newfile(directory / 'index.bin')); idx.truncate(map_size)
            mapping = stack.enter_context(mmap.mmap(idx.fileno(), map_size))
            leaf = stack.enter_context(newfile(directory / 'leaf.bin'))
            edges = stack.enter_context(newfile(directory / 'edges.bin'))
            buckets = bucket_files(directory, 'u', stack)
            candidate_count = 0
            h.update(exact(source, ps - 100))
            for page in range(2, pages + 1):
                buf = exact(source, ps); h.update(buf)
                if buf[0] not in (5, 13):
                    continue
                try:
                    typ, children, rows, total, skip, invalid = parse_page(buf, page, u, pages, key, photo_marker)
                except (Invalid, UnicodeError):
                    continue
                if typ == 5:
                    INDEX.pack_into(mapping, page * 8, edges.tell() + 2)
                    budget.write(edges, U16.pack(len(children)) + b''.join(U32.pack(c) for c in children))
                else:
                    INDEX.pack_into(mapping, page * 8, 1)
                    budget.write(leaf, LEAF.pack(page, total, skip, invalid))
                    for row in rows:
                        raw = pack_row(page, row)
                        budget.write(buckets[raw[4]], raw, bucket_cap)
                        candidate_count += 1
            require(not source.read(1))
            digest = h.hexdigest()
            if expected_sha256 is not None:
                require(digest == expected_sha256)
            bits = bytearray(bits_size); mark(bits, 2); pending = [2]
            while pending:
                page = pending.pop()
                ptr, = INDEX.unpack_from(mapping, page * 8)
                require(ptr != 0)
                if ptr == 1:
                    continue
                edges.seek(ptr - 2)
                n, = U16.unpack(exact(edges, 2)); require(n > 0)
                for (child,) in struct.iter_unpack('>I', exact(edges, n * 4)):
                    require(2 <= child <= pages)
                    mark(bits, child); pending.append(child)
            leaf.seek(0); total = skipped = filtered = 0
            for raw in records(leaf, LEAF.size):
                p, n, s, f = LEAF.unpack(raw)
                if marked(bits, p):
                    total += n; skipped += s; filtered += f
            # Independent global uniqueness check of the same 160-bit event IDs as r1.
            # Partition temporary IDs by their first byte; no raw row IDs are stored.
            count = 0
            with ExitStack() as ids_stack:
                ids = bucket_files(directory, 'e', ids_stack)
                for f in buckets:
                    f.seek(0)
                    for raw in records(f, ROW.size):
                        p, = U32.unpack_from(raw)
                        if marked(bits, p):
                            eid = raw[36:56]; budget.write(ids[eid[0]], eid, bucket_cap); count += 1
                for f in ids:
                    if f.tell() > bucket_cap:
                        raise Limit('event-ID bucket too large')
                    f.seek(0); ordered = sorted(records(f, 20))
                    require(all(a != b for a, b in zip(ordered, ordered[1:])))
            require(count + skipped + filtered == total)
            for f in buckets:
                if f.seek(0, os.SEEK_END) > bucket_cap:
                    raise Limit('user bucket too large for bounded export')
            # bits_size was reserved before source read.
            with newfile(directory / 'reachable.bin') as f:
                require(f.write(bits) == bits_size)
        for name in ('index.bin', 'leaf.bin', 'edges.bin'):
            (directory / name).unlink()
        for p in directory.glob('e??.bin'):
            p.unlink()
        stats = dict(bytes=pages * ps, page_size=ps, rows=total, overflow_needed=skipped,
                     filtered=filtered, eligible=count, input_sha256=digest, row_bytes=ROW.size,
                     peak_logical_spool_bytes=budget.peak, bucket_cap=bucket_cap)
        require(candidate_count >= count)
        stats.update(freelist_pages=preflight['freelist_pages'], pages=pages,
                     candidate_rows=candidate_count, unreachable_candidate_rows=candidate_count-count)
        stats['retained_data_bytes'] = sum(p.stat().st_size for p in directory.iterdir())
        with newfile(directory / 'manifest.json') as f:
            budget.write(f, json.dumps(stats, sort_keys=True).encode())
        return stats
    except BaseException:
        shutil.rmtree(directory)
        raise


def selection_counts():
    return dict(eligible_events=0, short_groups=0, short_events=0,
                oversized_groups=0, oversized_events=0, json_limit_groups=0, json_limit_events=0,
                exported_groups=0, exported_events=0)


def select_group(n, span_us, counts, min_days=180):
    counts['eligible_events'] += n
    reason = 'short' if span_us < min_days * 86400 * 1000000 else 'oversized' if n > MAX_GROUP else 'exported'
    counts[reason + '_groups'] += 1
    counts[reason + '_events'] += n
    return reason


def iter_groups(directory, min_days=180, bucket_cap=BUCKET_CAP, counts=None):
    """Stream per-user groups in HMAC order, exactly sorted by naive time and event ID.
    One bounded bucket in memory. Only after completed scan. No JSON or network export.
    Supply selection_counts() for explicit exclusions; without it oversize fails clearly.
    """
    require(type(min_days) is int and min_days >= 180)
    directory = Path(directory)
    require(directory.is_dir() and directory.stat().st_mode & 0o077 == 0)
    manifest = json.loads((directory / 'manifest.json').read_text())
    require(manifest['row_bytes'] == ROW.size)
    bits = (directory / 'reachable.bin').read_bytes()
    report = counts if counts is not None else selection_counts()
    require(report == selection_counts())
    for i in range(256):
        p = directory / f'u{i:02x}.bin'
        if p.stat().st_size > bucket_cap:
            raise Limit('user bucket too large')
        with p.open('rb') as f:
            rows = sorted((raw[4:36], ROW.unpack(raw)[3], raw[36:56], raw)
                          for raw in records(f, ROW.size) if marked(bits, U32.unpack_from(raw)[0]))
        for uid, group in groupby(rows, key=lambda x: x[0]):
            values = list(group)
            reason = select_group(len(values), values[-1][1]-values[0][1], report, min_days)
            if reason == 'oversized' and counts is None:
                raise Limit('oversized user: selection counters required')
            if reason == 'exported':
                yield uid.hex(), [unpack_row(x[3])[1] for x in values]
    require(report['eligible_events'] == manifest['eligible'])

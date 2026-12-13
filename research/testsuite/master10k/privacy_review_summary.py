"""Local aggregate of the pinned V2 review ledger; never admits media or exports IDs.

The caller must supply independently trusted packet/mapping pins and principal
assignments. Stored rows are importer evidence, not proof of human independence.
Use a trusted private directory and database; this is not a security sandbox.
"""
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path


HEX = re.compile(r'[0-9a-f]{64}\Z')
SLOTS = ('A', 'B')
DECISIONS = ('clear', 'restricted', 'uncertain')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def pin(raw):
    return hashlib.sha256(raw).hexdigest()


def hex_id(x):
    return type(x) is str and HEX.fullmatch(x) is not None


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def mapping_index(raw, expected):
    need(type(raw) is bytes and 0 < len(raw) <= 2 * 1024 * 1024 and
         hex_id(expected) and pin(raw) == expected, 'mapping pin')
    maps = json.loads(raw, object_pairs_hook=unique)
    need(type(maps) is dict and set(maps) == set(SLOTS), 'mapping slots')
    indexes = {}
    for slot in SLOTS:
        entries = maps[slot]
        need(type(entries) is dict and 0 < len(entries) <= 1280, 'mapping count')
        index = {}
        for token, row in entries.items():
            need(hex_id(token) and type(row) is dict, 'mapping item')
            media = row.get('media_sha256')
            need(hex_id(media) and media not in index, 'media uniqueness')
            need(row.get('split') in ('dev', 'validation') and
                 type(row.get('group')) is str and bool(row['group']), 'group/split scope')
            index[media] = row
        indexes[slot] = index
    need(not set(maps['A']) & set(maps['B']) and indexes['A'] == indexes['B'],
         'independent token scope or metadata conflict')
    return indexes['A']


def summarize(db_path, mapping_raw, pins, principals):
    need(type(pins) is dict and all(hex_id(pins.get(k)) for k in ('A', 'B', 'mapping')),
         'trusted pins')
    need(type(principals) is dict and set(principals) == set(SLOTS) and
         all(type(p) is str and p and p.strip() == p for p in principals.values()) and
         principals['A'] != principals['B'], 'principal assignments')
    index = mapping_index(mapping_raw, pins['mapping'])
    path = Path(db_path)
    need(path.is_file() and not path.is_symlink(), 'existing private ledger required')
    decisions = defaultdict(dict)
    submissions = defaultdict(set)
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        rows = db.execute('''SELECT media_sha256,principal,slot,decision,
            packet_sha256,mapping_sha256,submission_sha256
            FROM privacy_v2_decisions LIMIT 2561''').fetchall()
        need(len(rows) <= 2 * len(index), 'unexpected ledger rows')
        for media, principal, slot, decision, packet, mapping, submission in rows:
            need(media in index and slot in SLOTS and principal == principals[slot] and
                 packet == pins[slot] and mapping == pins['mapping'] and
                 hex_id(submission) and decision in DECISIONS, 'ledger binding')
            need(slot not in decisions[media], 'duplicate media slot')
            decisions[media][slot] = decision
            submissions[slot].add(submission)
    # The importer commits a complete packet atomically; partial or mixed rows
    # indicate an inconsistent ledger, not partial valid reviewer coverage.
    for slot in SLOTS:
        count = sum(slot in d for d in decisions.values())
        need(count in (0, len(index)) and len(submissions[slot]) <= 1,
             'partial or mixed submission')
    dispositions = Counter()
    groups = defaultdict(list)
    group_splits = defaultdict(set)
    for media, metadata in index.items():
        d = decisions.get(media, {})
        if len(d) != 2:
            state = 'awaiting_two_reviews'
        elif d['A'] == d['B'] == 'clear':
            state = 'clear_agreement_not_admission'
        elif d['A'] == d['B'] == 'restricted':
            state = 'restricted_agreement'
        else:
            state = 'needs_adjudication'
        dispositions[state] += 1
        groups[metadata['group']].append(state)
        group_splits[metadata['group']].add(metadata['split'])
    return dict(schema='albumist-local-privacy-review-summary-v1',
                sampled_media=len(index), distinct_provisional_groups=len(groups),
                groups_spanning_splits=sum(len(v)>1 for v in group_splits.values()),
                statistical_independence_verified=False,
                repeated_group_rows=len(index)-len(groups),
                groups_with_multiple_sampled_media=sum(len(v)>1 for v in groups.values()),
                groups_with_mixed_dispositions=sum(len(set(v))>1 for v in groups.values()),
                complete_reviewer_packets=sum(bool(submissions[s]) for s in SLOTS),
                paired_reviews=sum(len(d)==2 for d in decisions.values()),
                dispositions=dict(sorted(dispositions.items())),
                group_clearance_authorized=False, population_prevalence_estimated=False,
                scientific_release=False, admitted_images=0)

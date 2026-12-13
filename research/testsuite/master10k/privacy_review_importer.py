"""Local-only privacy pilot v2 importer. No scientific admission or export.

Caller must supply trusted receipt pins and an authenticated principal from
the local access layer, never from submission JSON. Keep ledger private.
"""
import hashlib
import json
import re
import sqlite3

SCHEMA = "albumist-local-privacy-pilot-v2"
SLOTS = ("A", "B")
DECISIONS = ("clear", "restricted", "uncertain")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def hex_id(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def parse(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def import_review(db_path, packets, mapping, pins, submission,
                  authenticated_principal, trusted_slot_principals):
    """Import one complete submission atomically.

    packets: dict A/B of original file bytes; mapping: original file bytes.
    pins: trusted terminal receipt local_packet_digests.
    submission: JSON bytes with schema, reviewer_slot, packet_sha256,
    mapping_sha256, decisions (token -> privacy decision).
    trusted_slot_principals: trusted local configuration, not reviewer input.
    Returns submission digest only. No media or group disposition is inferred.
    """
    require(set(packets) == set(SLOTS), "packet slots")
    require(set(trusted_slot_principals) == set(SLOTS), "principal slots")
    principals = list(trusted_slot_principals.values())
    require(all(isinstance(p, str) and p.strip() == p and p for p in principals)
            and len(set(principals)) == 2, "independent principal configuration")
    for key, raw in [*packets.items(), ("mapping", mapping)]:
        require(hex_id(pins.get(key)) and digest(raw) == pins[key], "pin mismatch")
    maps = parse(mapping)
    require(isinstance(maps, dict) and set(maps) == set(SLOTS), "mapping slots")
    media_sets = {}
    for slot in SLOTS:
        packet = parse(packets[slot])
        require(packet["schema"] == SCHEMA and packet["reviewer_slot"] == slot
                and packet["status"] == "PENDING_INDEPENDENT_REVIEW"
                and packet["decisions"] is None, "original packet metadata")
        tokens = [item["review_id"] for item in packet["items"]]
        require(0 < len(tokens) <= 1280 and all(hex_id(t) for t in tokens)
                and len(set(tokens)) == len(tokens), "packet tokens")
        require(all(item["kind"] == "privacy" for item in packet["items"]), "item kind")
        require(set(tokens) == set(maps[slot]), "mapping token coverage")
        media = [entry["media_sha256"] for entry in maps[slot].values()]
        require(all(hex_id(h) for h in media) and len(set(media)) == len(media),
                "media uniqueness")
        require(all(entry["split"] in ("dev", "validation")
                    for entry in maps[slot].values()), "split scope")
        media_sets[slot] = set(media)
    require(not (set(maps["A"]) & set(maps["B"]))
            and media_sets["A"] == media_sets["B"], "blind scope")
    answer = parse(submission)
    require(set(answer) == {"schema", "reviewer_slot", "packet_sha256",
                            "mapping_sha256", "decisions"}, "submission fields")
    slot = answer["reviewer_slot"]
    require(slot in SLOTS and answer["schema"] == SCHEMA
            and authenticated_principal == trusted_slot_principals[slot],
            "authenticated reviewer mismatch")
    require(answer["packet_sha256"] == pins[slot]
            and answer["mapping_sha256"] == pins["mapping"], "submission pins")
    decisions = answer["decisions"]
    require(isinstance(decisions, dict) and set(decisions) == set(maps[slot])
            and all(v in DECISIONS for v in decisions.values()), "decision coverage")
    receipt = digest(submission)
    db = sqlite3.connect(db_path, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS privacy_v2_decisions (
            media_sha256 TEXT NOT NULL, principal TEXT NOT NULL,
            slot TEXT NOT NULL CHECK(slot IN ('A','B')),
            decision TEXT NOT NULL CHECK(decision IN ('clear','restricted','uncertain')),
            packet_sha256 TEXT NOT NULL, mapping_sha256 TEXT NOT NULL,
            submission_sha256 TEXT NOT NULL,
            PRIMARY KEY(media_sha256, principal),
            UNIQUE(media_sha256, mapping_sha256, slot))""")
        db.executemany("INSERT INTO privacy_v2_decisions VALUES (?,?,?,?,?,?,?)",
                       [(maps[slot][t]["media_sha256"], authenticated_principal,
                         slot, v, pins[slot], pins["mapping"], receipt)
                        for t, v in decisions.items()])
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()
    return receipt

"""Local-only token-to-media resolver. No transport, export or admission.

The trusted local access layer supplies the authenticated principal, verified
receipt pins, assignment and a read-only media reader. Do not expose this
function directly as a network endpoint or give reviewers the mapping.
"""
import hashlib

from privacy_review_importer import digest, hex_id, parse, require, SCHEMA

MAX_MEDIA_BYTES = 64 * 1024 * 1024


def resolve_local_media(*, principal, slot_principals, token, packets, mapping,
                        pins, retained_raw, retained_pin, read_local_media,
                        display_local):
    """Resolve one own-slot token and pass verified bytes to a trusted local view.

    read_local_media accepts a SHA256, not a path; it must read only from the
    existing local corpus with its own read bounds. display_local must be a
    trusted local viewer, not a network or file-export callback.
    No media identifier, mapping, bytes or viewer result is returned.
    """
    require(set(slot_principals) == {"A", "B"} and
            all(isinstance(p, str) and p and p.strip() == p
                for p in slot_principals.values()) and
            slot_principals["A"] != slot_principals["B"], "slot assignment")
    require(isinstance(principal, str) and principal in slot_principals.values(),
            "unauthorized principal")
    slot = next(s for s, p in slot_principals.items() if p == principal)
    require(hex_id(token), "token format")
    require(set(packets) == {"A", "B"}, "packet slots")
    for key, raw in [*packets.items(), ("mapping", mapping)]:
        require(isinstance(raw, bytes) and hex_id(pins.get(key)) and
                digest(raw) == pins[key], "packet or mapping pin")
    maps = parse(mapping)
    require(isinstance(maps, dict) and set(maps) == {"A", "B"}, "mapping slots")
    for s in ("A", "B"):
        packet = parse(packets[s])
        require(packet.get("schema") == SCHEMA and packet.get("reviewer_slot") == s
                and packet.get("status") == "PENDING_INDEPENDENT_REVIEW"
                and packet.get("decisions") is None, "packet metadata")
        ids = [item["review_id"] for item in packet["items"]]
        require(0 < len(ids) <= 1280 and all(hex_id(t) for t in ids) and
                len(set(ids)) == len(ids) and set(ids) == set(maps[s]) and
                all(i["kind"] == "privacy" for i in packet["items"]),
                "packet scope")
    require(not (set(maps["A"]) & set(maps["B"])), "token isolation")
    require(token in maps[slot], "token unavailable")
    entry = maps[slot][token]
    media = entry["media_sha256"]
    require(hex_id(media) and entry["split"] in ("dev", "validation"),
            "media scope")
    require(isinstance(retained_raw, bytes) and hex_id(retained_pin) and
            digest(retained_raw) == retained_pin, "retained manifest pin")
    matches = []
    for line in retained_raw.splitlines():
        row = parse(line)
        if row.get("sha256") == media:
            matches.append(row)
    require(len(matches) == 1, "unique retained media")
    row = matches[0]
    require(row.get("proposed_split") == entry["split"] and
            row.get("admitted") is False and row.get("group") == entry["group"],
            "retained scope")
    data = read_local_media(media)
    require(isinstance(data, bytes) and 0 < len(data) <= MAX_MEDIA_BYTES and
            hashlib.sha256(data).hexdigest() == media, "media bytes mismatch")
    display_local(data)

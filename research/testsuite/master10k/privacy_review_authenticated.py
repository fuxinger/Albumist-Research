"""Local trust-boundary adapter for privacy pilot v2; never exports data.

Only a trusted local coordinator may supply the receipt pin, identity bindings,
keys, originals and database path. Reviewers supply submission bytes and proof
only. No key provisioning, IAM change, network service or scientific admission.
"""
import hashlib
import hmac
import json

from privacy_review_importer import digest, hex_id, import_review, parse, require

DOMAIN = b"albumist/privacy-pilot-v2/reviewer-proof/v1\x00"


def proof_message(receipt_sha256, principal, submission):
    """Unambiguous domain-separated binding to receipt, identity and bytes."""
    require(hex_id(receipt_sha256), "receipt pin format")
    require(isinstance(principal, str) and principal and
            principal.strip() == principal, "principal format")
    require(isinstance(submission, bytes), "submission bytes")
    return DOMAIN + json.dumps(
        [receipt_sha256, principal, digest(submission)],
        ensure_ascii=True, separators=(",", ":")
    ).encode("ascii")


def authenticated_import(db_path, packets, mapping, receipt_raw,
                         trusted_receipt_sha256, trusted_slot_principals,
                         trusted_principal_keys, submission, proof):
    """Verify local HMAC proof and exact successful worker receipt before import.

    The receipt pin must come from an independently reconciled immutable
    terminal receipt, NOT from the reviewer or an unverified status file.
    Keys must be separately provisioned to independent local reviewers by an
    authorized access layer. The coordinator must keep keys and mapping private.
    HMAC authenticates key possession, not human identity/independence by itself.
    No reviewer-controlled path or caller-asserted authenticated principal.
    """
    require(isinstance(receipt_raw, bytes) and
            hex_id(trusted_receipt_sha256) and
            digest(receipt_raw) == trusted_receipt_sha256, "terminal receipt pin")
    receipt = parse(receipt_raw)
    require(isinstance(receipt, dict) and
            receipt.get("schema") == "albumist-privacy-stratified-pilot-v2" and
            receipt.get("status") == "PRIVACY_STRATIFIED_PILOT_VERIFIED" and
            receipt.get("holdout_used") is False and
            receipt.get("scientific_release") is False and
            receipt.get("model_tests_authorized") is False and
            receipt.get("admitted_images") == 0 and
            receipt.get("independent_reviews_completed") == 0 and
            receipt.get("reviewer_packets") == 2, "terminal receipt scope")
    pins = receipt.get("local_packet_digests")
    require(isinstance(pins, dict) and set(pins) == {"A", "B", "mapping", "strata"}
            and all(hex_id(v) for v in pins.values()), "terminal packet pins")
    require(set(trusted_slot_principals) == {"A", "B"}, "slot configuration")
    principals = tuple(trusted_slot_principals.values())
    require(all(isinstance(p, str) and p and p.strip() == p for p in principals)
            and len(set(principals)) == 2, "independent principals")
    require(set(trusted_principal_keys) == set(principals), "key scope")
    keys = tuple(trusted_principal_keys[p] for p in principals)
    require(all(isinstance(k, bytes) and len(k) >= 32 for k in keys)
            and not hmac.compare_digest(keys[0], keys[1]), "independent keys")
    require(isinstance(submission, bytes) and len(submission) <= 512 * 1024
            and hex_id(proof), "submission/proof format")
    answer = parse(submission)
    require(isinstance(answer, dict) and answer.get("reviewer_slot") in ("A", "B"),
            "submission slot")
    slot = answer["reviewer_slot"]
    principal = trusted_slot_principals[slot]
    expected = hmac.new(trusted_principal_keys[principal],
                        proof_message(trusted_receipt_sha256, principal, submission),
                        hashlib.sha256).hexdigest()
    require(hmac.compare_digest(expected, proof), "reviewer authentication failed")
    count = receipt.get("review_items_per_reviewer")
    require(type(count) is int and 0 < count <= 1280, "receipt item count")
    for s in ("A", "B"):
        require(isinstance(packets.get(s), bytes) and digest(packets[s]) == pins[s],
                "original packet pin")
        packet = parse(packets[s])
        require(isinstance(packet.get("items"), list) and
                len(packet["items"]) == count, "receipt item count mismatch")
    return import_review(db_path, packets, mapping, pins, submission,
                         principal, trusted_slot_principals)

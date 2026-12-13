"""Local handoff of a reconciled private worker receipt to the privacy importer.

Trust boundary: expected anchor, readback metadata and assignment pin must be
provided by the authorized local coordinator, not the reviewer. No network,
key provisioning, receipt publication or scientific release.
"""
import hashlib
import json
import re

TERMINAL_REF = "oracle-privacy-stratified-pilot-v2-terminal"
RECEIPT_PATH = "oracle-privacy-stratified-pilot-v2.json"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def is_hex(value, length):
    return isinstance(value, str) and re.fullmatch(
        "[0-9a-f]{" + str(length) + "}", value) is not None


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()


def parse(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            need(k not in result, "duplicate JSON key")
            result[k] = v
        return result
    need(isinstance(raw, bytes) and 0 < len(raw) <= 65536, "bounded JSON bytes")
    result = json.loads(raw, object_pairs_hook=unique)
    need(isinstance(result, dict), "JSON object required")
    return result


def verify_handoff(anchor, readback, receipt_raw, assignments_raw, assignments_pin):
    """Return receipt SHA256 and local slot/principal mapping.

    anchor: trusted independently reconciled repository, terminal ref, commit,
    blob and path. readback: metadata from authorized immutable commit fetch and
    separate repository visibility check, never from reviewer submission.
    This checks consistency, not the authenticity of the caller or Git transport.
    assignments_raw: coordinator-owned JSON pinned independently, binding two
    local principals to this exact receipt. No keys belong in this document.
    """
    fields = {"repository", "ref", "commit", "blob", "path"}
    need(isinstance(anchor, dict) and set(anchor) == fields, "anchor fields")
    need(isinstance(readback, dict) and set(readback) == fields | {"visibility"},
         "readback fields")
    need(isinstance(anchor["repository"], str) and
         re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", anchor["repository"]),
         "repository scope")
    need(readback["visibility"] == "private", "private repository required")
    need(all(readback[k] == anchor[k] for k in fields), "immutable readback mismatch")
    need(anchor["ref"] == TERMINAL_REF and anchor["path"] == RECEIPT_PATH and
         is_hex(anchor["commit"], 40) and is_hex(anchor["blob"], 40),
         "terminal anchor scope")
    receipt = parse(receipt_raw)
    need(git_blob(receipt_raw) == anchor["blob"], "receipt blob mismatch")
    need(receipt.get("schema") == "albumist-privacy-stratified-pilot-v2" and
         receipt.get("status") == "PRIVACY_STRATIFIED_PILOT_VERIFIED" and
         receipt.get("holdout_used") is False and
         receipt.get("scientific_release") is False and
         receipt.get("model_tests_authorized") is False and
         type(receipt.get("admitted_images")) is int and receipt["admitted_images"] == 0 and
         type(receipt.get("independent_reviews_completed")) is int and
         receipt["independent_reviews_completed"] == 0 and
         receipt.get("reviewer_packets") == 2, "receipt scope")
    pins = receipt.get("local_packet_digests")
    need(isinstance(pins, dict) and set(pins) == {"A", "B", "mapping", "strata"} and
         all(is_hex(v, 64) for v in pins.values()), "receipt packet pins")
    count = receipt.get("review_items_per_reviewer")
    need(type(count) is int and 0 < count <= 1280, "receipt item count")
    assignments = parse(assignments_raw)
    need(is_hex(assignments_pin, 64) and sha256(assignments_raw) == assignments_pin,
         "assignment pin")
    receipt_pin = sha256(receipt_raw)
    need(set(assignments) == {"schema", "receipt_sha256", "slot_principals"} and
         assignments["schema"] == "albumist-local-privacy-review-assignments-v1" and
         assignments["receipt_sha256"] == receipt_pin, "assignment scope")
    slots = assignments["slot_principals"]
    need(isinstance(slots, dict) and set(slots) == {"A", "B"} and
         all(isinstance(p, str) and p and p.strip() == p for p in slots.values()) and
         slots["A"] != slots["B"], "independent slot principals")
    return receipt_pin, dict(slots)


def import_from_readback(db_path, packets, mapping, anchor, readback,
                         receipt_raw, assignments_raw, assignments_pin,
                         trusted_principal_keys, submission, proof):
    """Apply the verified handoff, then the existing authenticated importer."""
    from privacy_review_authenticated import authenticated_import
    pin, principals = verify_handoff(anchor, readback, receipt_raw,
                                     assignments_raw, assignments_pin)
    return authenticated_import(db_path, packets, mapping, receipt_raw, pin,
                                principals, trusted_principal_keys, submission, proof)

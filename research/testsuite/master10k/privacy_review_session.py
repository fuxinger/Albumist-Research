"""Local review session controller; trusted host only, no network or export."""
import json
from pathlib import Path
from privacy_review_draft import DraftStore

from privacy_review_importer import SCHEMA, DECISIONS, digest, hex_id, parse, require
from privacy_review_receipt_handoff import verify_handoff, import_from_readback
from privacy_review_corpus_reader import CorpusReader
from privacy_review_media_resolver import resolve_local_media


class ReviewSession:
    """One authenticated reviewer, one receipt, explicit decisions only.

    The authorized host establishes principal and all trusted inputs. It must
    isolate this Python object from reviewers, supply an in-process local
    display callback, and collect proof from the reviewer-controlled signer.
    Never expose the object or private arguments to a remote client.
    """

    def __init__(self, *, principal, anchor, readback, receipt_raw,
                 assignments_raw, assignments_pin, packets, mapping,
                 retained_raw, retained_pin, corpus_root, display_local,
                 db_path, trusted_principal_keys, draft_path=None, draft_key=None):
        self._receipt_pin, self._principals = verify_handoff(
            anchor, readback, receipt_raw, assignments_raw, assignments_pin)
        require(principal in self._principals.values(), "unauthorized principal")
        self._principal = principal
        self._slot = next(s for s, p in self._principals.items() if p == principal)
        receipt = parse(receipt_raw)
        self._pins = receipt["local_packet_digests"]
        self._packets = dict(packets)
        self._mapping = mapping
        require(set(self._packets) == {"A", "B"}, "packet slots")
        for key, raw in [*self._packets.items(), ("mapping", mapping)]:
            require(isinstance(raw, bytes) and digest(raw) == self._pins[key],
                    "packet or mapping pin")
        packet = parse(self._packets[self._slot])
        require(packet.get("schema") == SCHEMA and packet.get("reviewer_slot") == self._slot
                and packet.get("status") == "PENDING_INDEPENDENT_REVIEW"
                and packet.get("decisions") is None, "packet metadata")
        self._tokens = tuple(item["review_id"] for item in packet["items"])
        require(len(self._tokens) == receipt["review_items_per_reviewer"] and
                len(set(self._tokens)) == len(self._tokens) and
                all(hex_id(t) for t in self._tokens) and
                all(i["kind"] == "privacy" for i in packet["items"]), "packet scope")
        self._retained = retained_raw
        self._retained_pin = retained_pin
        self._reader = CorpusReader(corpus_root, retained_raw, retained_pin)
        require(callable(display_local), "local display required")
        self._display = display_local
        self._import_args = (db_path, self._packets, mapping, dict(anchor),
                             dict(readback), receipt_raw, assignments_raw,
                             assignments_pin, dict(trusted_principal_keys))
        require((draft_path is None) == (draft_key is None), "draft configuration pair")
        self._draft = None
        self._draft_rev = 0
        self._decisions = {}
        if draft_path is not None:
            require(Path(draft_path).resolve() != Path(db_path).resolve(), "separate draft database required")
            self._draft = DraftStore(draft_path, draft_key, principal=principal,
                receipt=self._receipt_pin, packet=self._pins[self._slot],
                mapping=self._pins["mapping"], retained=retained_pin, tokens=self._tokens)
            self._draft_rev, self._decisions = self._draft.load()
        self._active = None
        self._closed = False

    def _open(self):
        require(not self._closed, "session closed")

    def tokens(self):
        self._open()
        return self._tokens

    def pending_tokens(self):
        self._open()
        return tuple(t for t in self._tokens if t not in self._decisions)

    def progress(self):
        self._open()
        return len(self._decisions), len(self._tokens)

    def view(self, token):
        self._open()
        self._active = None
        require(token in self._tokens and (self._draft is None or token not in self._decisions), "token unavailable")
        resolve_local_media(
            principal=self._principal, slot_principals=self._principals,
            token=token, packets=self._packets, mapping=self._mapping,
            pins=self._pins, retained_raw=self._retained,
            retained_pin=self._retained_pin, read_local_media=self._reader,
            display_local=self._display)
        self._active = token

    def decide(self, token, decision):
        self._open()
        require(token == self._active and token in self._tokens,
                "successful local display required")
        require(isinstance(decision, str) and decision in DECISIONS,
                "explicit privacy decision required")
        self._active = None
        if self._draft is not None:
            self._draft_rev, self._decisions = self._draft.append(self._draft_rev, token, decision)
        else:
            self._decisions[token] = decision

    def submission(self):
        self._open()
        require(set(self._decisions) == set(self._tokens), "incomplete review")
        return (json.dumps(dict(schema=SCHEMA, reviewer_slot=self._slot,
            packet_sha256=self._pins[self._slot], mapping_sha256=self._pins["mapping"],
            decisions=self._decisions), sort_keys=True, separators=(",", ":")) + "\n").encode()

    def signing_context(self):
        self._open()
        return self._receipt_pin, self._principal

    def commit(self, proof):
        answer = self.submission()
        result = import_from_readback(*self._import_args, answer, proof)
        self._closed = True
        self._active = None
        self._decisions.clear()
        return result

    def cancel(self):
        # Closing preserves authenticated drafts, but never submits them.
        self._closed = True
        self._active = None
        self._decisions.clear()

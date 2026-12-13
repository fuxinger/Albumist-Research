"""Synthetic byte fixtures; no real media, identity or export."""
import json
import unittest
from privacy_review_importer import digest, SCHEMA
from privacy_review_media_resolver import resolve_local_media


def raw(obj):
    return (json.dumps(obj, sort_keys=True) + "\n").encode()


class ResolverTests(unittest.TestCase):
    def setUp(self):
        self.media = b"synthetic media"
        self.sha = digest(self.media)
        self.tokens = {s: digest(s.encode()) for s in ("A", "B")}
        self.maps = {s: {t: dict(media_sha256=self.sha, split="dev", group="g")}
                     for s, t in self.tokens.items()}
        self.packets = {s: raw(dict(schema=SCHEMA, reviewer_slot=s,
            status="PENDING_INDEPENDENT_REVIEW", decisions=None,
            items=[dict(review_id=t, kind="privacy")])) for s, t in self.tokens.items()}
        self.retained = raw(dict(sha256=self.sha, proposed_split="dev", admitted=False, group="g"))
        self.reads, self.views = [], []
        self.args = dict(principal="fixture-a", slot_principals={"A": "fixture-a", "B": "fixture-b"},
            token=self.tokens["A"], packets=self.packets, mapping=raw(self.maps),
            pins={s: digest(p) for s, p in self.packets.items()},
            retained_raw=self.retained, retained_pin=digest(self.retained),
            read_local_media=self.read, display_local=self.views.append)
        self.args["pins"]["mapping"] = digest(self.args["mapping"])

    def read(self, sha):
        self.reads.append(sha)
        return self.media

    def resolve(self):
        return resolve_local_media(**self.args)

    def reject(self):
        with self.assertRaises(ValueError):
            self.resolve()
        self.assertEqual(self.reads, [])
        self.assertEqual(self.views, [])

    def test_own_slot_no_return(self):
        self.assertIsNone(self.resolve())
        self.assertEqual(self.reads, [self.sha])
        self.assertEqual(self.views, [self.media])

    def test_other_slot(self):
        self.args["token"] = self.tokens["B"]
        self.reject()

    def test_unknown_principal(self):
        self.args["principal"] = "unknown"
        self.reject()

    def test_mapping_tamper(self):
        self.args["mapping"] += b" "
        self.reject()

    def test_packet_tamper(self):
        self.packets["B"] += b" "
        self.reject()

    def test_manifest_tamper(self):
        self.args["retained_raw"] += b" "
        self.reject()

    def test_duplicate_retained(self):
        self.args["retained_raw"] *= 2
        self.args["retained_pin"] = digest(self.args["retained_raw"])
        self.reject()

    def test_holdout_rejected_even_when_pinned(self):
        self.args["retained_raw"] = raw(dict(sha256=self.sha, proposed_split="holdout", admitted=False, group="g"))
        self.args["retained_pin"] = digest(self.args["retained_raw"])
        self.reject()

    def test_wrong_bytes_not_displayed(self):
        self.media = b"different bytes"
        with self.assertRaises(ValueError):
            self.resolve()
        self.assertEqual(self.reads, [self.sha])
        self.assertEqual(self.views, [])


if __name__ == "__main__":
    unittest.main()

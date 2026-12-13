"""Synthetic filesystem fixtures, no real photos or corpus access."""
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from privacy_review_corpus_reader import CorpusReader


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class CorpusReaderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = b"synthetic object"
        self.media = digest(self.data)
        self.objects = self.root / "archive-extract-v1" / "objects"
        self.path = self.objects / self.media[:2] / self.media
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(self.data)
        self.row = dict(sha256=self.media, proposed_split="dev", admitted=False)
        self.raw = self.manifest(self.row)

    def manifest(self, row):
        return (json.dumps(row, sort_keys=True) + "\n").encode()

    def reader(self):
        return CorpusReader(self.root, self.raw, digest(self.raw))

    def test_read_existing_object(self):
        self.assertEqual(self.reader()(self.media), self.data)

    def test_other_hash_and_traversal(self):
        reader = self.reader()
        for bad in ("../object", digest(b"other")):
            with self.assertRaises(ValueError):
                reader(bad)

    def test_wrong_manifest_pin(self):
        with self.assertRaises(ValueError):
            CorpusReader(self.root, self.raw, digest(b"other"))

    def test_holdout_and_duplicate_rejected(self):
        for bad in (self.manifest(dict(self.row, proposed_split="holdout")), self.raw * 2):
            self.raw = bad
            with self.assertRaises(ValueError):
                self.reader()

    def test_changed_object(self):
        self.path.write_bytes(b"tampered object")
        with self.assertRaises(ValueError):
            self.reader()(self.media)

    def test_file_symlink(self):
        self.path.unlink()
        target = self.root / "target"
        target.write_bytes(self.data)
        self.path.symlink_to(target)
        with self.assertRaises(ValueError):
            self.reader()(self.media)

    def test_directory_symlink(self):
        target = self.root / "target-dir"
        self.path.parent.rename(target)
        self.path.parent.symlink_to(target, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.reader()(self.media)

    def test_fifo_rejected(self):
        self.path.unlink()
        os.mkfifo(self.path)
        with self.assertRaises(ValueError):
            self.reader()(self.media)

    def test_oversize_rejected(self):
        with self.path.open("wb") as file:
            file.truncate(64 * 1024 * 1024 + 1)
        with self.assertRaises(ValueError):
            self.reader()(self.media)


if __name__ == "__main__":
    unittest.main()

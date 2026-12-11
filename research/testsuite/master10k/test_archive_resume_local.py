"""Offline regression tests; no network, credentials, or real corpus."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import acquire_crowdsource_archive as a

class ResumeTests(unittest.TestCase):
    def test_resume_and_reject_corruption(self):
        data = b"\x1f\x8b" + b"x" * 30
        def identity(name):
            return {"object": name, "size": len(data), "generation": "1", "etag": "fixture"}
        with tempfile.TemporaryDirectory() as tmp, patch.object(a, "identity", side_effect=identity), patch.object(a, "range_bytes", side_effect=lambda info, start, end: data[start:end+1]), patch.object(a, "MIN_FREE", 0):
            root = Path(tmp)
            first = a.run(root, budget=8)
            self.assertEqual(first["committed_bytes"], 8)
            second = a.run(root, budget=8)
            self.assertEqual(second["committed_bytes"], 16)
            self.assertEqual(second["admitted_images"], 0)
            part = root / "master30k_crowdsource_bulk" / (a.OBJECT + ".part")
            with part.open("r+b") as f:
                f.write(b"!")
            with self.assertRaisesRegex(ValueError, "checkpoint hash mismatch"):
                a.run(root, budget=8)

if __name__ == "__main__":
    unittest.main()

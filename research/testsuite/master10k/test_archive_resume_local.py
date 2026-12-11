"""Offline regression tests; no network, credentials, or real corpus."""
import json
import shutil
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

    def test_low_disk_blocks_before_range(self):
        data = b"\x1f\x8b" + b"x" * 30
        def identity(name):
            return {"object": name, "size": len(data), "generation": "1", "etag": "fixture"}
        with tempfile.TemporaryDirectory() as tmp, patch.object(a, "identity", side_effect=identity), patch.object(a, "range_bytes") as fetch, patch.object(a, "MIN_FREE", 100), patch.object(a.shutil, "disk_usage", return_value=shutil._ntuple_diskusage(200, 101, 99)):
            with self.assertRaisesRegex(ValueError, "free-space floor"):
                a.run(Path(tmp), budget=8)
            fetch.assert_not_called()
            state = Path(tmp) / "master30k_crowdsource_bulk" / "state.json"
            self.assertEqual(json.loads(state.read_text())["committed_bytes"], 0)

    def test_uncommitted_tail_is_recovered(self):
        data = b"\x1f\x8b" + b"x" * 30
        def identity(name):
            return {"object": name, "size": len(data), "generation": "1", "etag": "fixture"}
        real_atomic = a.atomic
        def interrupted_atomic(path, value):
            if path.name == "state.json" and value["committed_bytes"] == 16:
                raise RuntimeError("simulated interruption")
            real_atomic(path, value)
        with tempfile.TemporaryDirectory() as tmp, patch.object(a, "identity", side_effect=identity), patch.object(a, "range_bytes", side_effect=lambda info, start, end: data[start:end+1]) as fetch, patch.object(a, "MIN_FREE", 0):
            root = Path(tmp)
            a.run(root, budget=8)
            with patch.object(a, "atomic", side_effect=interrupted_atomic):
                with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
                    a.run(root, budget=8)
            out = root / "master30k_crowdsource_bulk"
            part = out / (a.OBJECT + ".part")
            self.assertEqual(part.stat().st_size, 16)
            self.assertEqual(json.loads((out / "state.json").read_text())["committed_bytes"], 8)
            fetch.reset_mock()
            result = a.run(root, budget=8)
            self.assertEqual(fetch.call_args.args[1:], (8, 15))
            self.assertEqual(result["committed_bytes"], 16)
            self.assertEqual(part.read_bytes(), data[:16])
            self.assertEqual(result["admitted_images"], 0)

    def test_explicit_reserve_and_recheck_after_fetch(self):
        data = b"\x1f\x8b" + b"x" * 30
        reserve = 8 * 1024**3
        def identity(name):
            return {"object": name, "size": len(data), "generation": "1", "etag": "fixture"}
        enough = shutil._ntuple_diskusage(20 * 1024**3, 0, reserve + a.CHECKPOINT_HEADROOM + 8)
        short = enough._replace(free=enough.free - 1)
        with tempfile.TemporaryDirectory() as tmp, patch.object(a, "identity", side_effect=identity), patch.object(a, "range_bytes", return_value=data[:8]) as fetch, patch.object(a.shutil, "disk_usage", side_effect=[enough, short]):
            with self.assertRaisesRegex(ValueError, "free-space floor after fetch"):
                a.run(Path(tmp), budget=8, min_free=reserve)
            fetch.assert_called_once()
            out = Path(tmp) / "master30k_crowdsource_bulk"
            self.assertEqual(json.loads((out / "state.json").read_text())["committed_bytes"], 0)
            self.assertEqual((out / (a.OBJECT + ".part")).stat().st_size, 0)

    def test_reserve_cannot_weaken_default(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(a, "identity") as identify:
            with self.assertRaisesRegex(ValueError, "invalid free-space reserve"):
                a.run(Path(tmp), budget=8, min_free=a.MIN_FREE - 1)
            identify.assert_not_called()

if __name__ == "__main__":
    unittest.main()

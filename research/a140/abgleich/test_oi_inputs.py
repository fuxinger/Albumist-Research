import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import oi_inputs as oi


class Inputs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.paths = {}
        pins = {}
        for i, name in enumerate(oi.PINS):
            path = self.root / str(i)
            path.write_bytes(name.encode())
            self.paths[name] = path
            pins[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        mock = patch.object(oi, 'PINS', pins)
        mock.start()
        self.addCleanup(mock.stop)

    def test_partial(self):
        for split, names in oi.SPLITS.items():
            _, result = oi.identify([self.paths[n] for n in names])
            self.assertTrue(result['inputs_complete'][split])
            self.assertEqual(sum(result['inputs_complete'].values()), 1)
            self.assertEqual(len(result['missing']), 2)

    def test_duplicate_and_unknown(self):
        copy = self.root/'copy'
        copy.write_bytes(self.paths[oi.CLASS].read_bytes())
        fake = self.root/oi.CLASS
        fake.write_bytes(b'wrong')
        files, result = oi.identify([*self.paths.values(), copy, copy, fake])
        self.assertEqual(files, self.paths)
        self.assertEqual(result["input_positions"][oi.CLASS], 1)
        self.assertEqual(result['missing'], [])
        self.assertEqual((result['unknown'], result['duplicates']), (1, 1))
        self.assertIsNone(result['qualified_groups'])

    def test_wrong_bytes(self):
        self.paths[oi.CLASS].write_bytes(b'wrong')
        _, result = oi.identify(self.paths.values())
        self.assertEqual(result['missing'], [oi.CLASS])
        self.assertFalse(any(result['inputs_complete'].values()))

    def test_link(self):
        link = self.root/'link'
        link.symlink_to(self.paths[oi.CLASS])
        with self.assertRaises(ValueError):
            oi.identify([link])

#!/usr/bin/env python3
"""Startet die G3-Tests mit ChatGPTs gepinntem Code (git archive wie test_welten.py), auch unter `python -I`.

Aufruf aus dem Research-Klon: `python3 -I kampagnen/referenz-v2-swift/g3/run_tests.py` (Python 3.9 und 3.13).
Die Pins prüft regeln.pins (dieselben wie beim Lauf gegen die App).
"""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent))
import test_welten as tw  # noqa: E402


def main() -> int:
    with tempfile.TemporaryDirectory() as ordner:
        ziel = Path(ordner)
        v2, v1 = tw.auspacken(ziel, *tw.V2), tw.auspacken(ziel, *tw.V1)
        spec = importlib.util.spec_from_file_location('regeln', HIER.parent / 'regeln.py')
        regeln = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(regeln)
        regeln.pins(v2, v1)
        sys.path[:0] = [str(HIER), str(v2), str(v1)]
        prog = unittest.main(module='test_generator_g3_spread', argv=[sys.argv[0]] + sys.argv[1:], exit=False)
        return 0 if prog.result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())

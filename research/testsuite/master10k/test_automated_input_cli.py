import json
import subprocess
import sys
import unittest
from pathlib import Path
from test_automated_input_preflight import Controls as Fixture
from automated_input_preflight import STATUS


class Cli(unittest.TestCase):
    def setUp(self):
        fixture = Fixture(); fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root=fixture.root
        m,c,self.pin=fixture.inputs()
        self.manifest=self.root/'manifest.json';self.manifest.write_bytes(m)
        self.contract=self.root/'contract.json';self.contract.write_bytes(c)
        self.out=self.root/'out.json'
        self.base=[sys.executable,str(Path(__file__).with_name('input_gate.py')),
                   '--manifest',str(self.manifest),'--root',str(self.root),'--out',str(self.out)]
        self.flags=['--automated-contract',str(self.contract),'--automated-contract-sha256',self.pin]

    def call(self, flags):
        p=subprocess.run(self.base+flags,capture_output=True,timeout=20)
        return p.returncode,json.loads(self.out.read_text())

    def test_explicit_automated_route(self):
        code,r=self.call(self.flags)
        self.assertEqual((code,r['status']),(0,STATUS))
        self.assertFalse(r['model_tests_authorized'])
        self.assertNotEqual(r['status'],'PASS_INPUT_GATE_ONLY')

    def test_no_implicit_route(self):
        code,r=self.call([])
        self.assertEqual((code,r['status']),(2,'BLOCKED'))

    def test_missing_trusted_pin(self):
        code,r=self.call(self.flags[:2])
        self.assertEqual((code,r['status']),(2,'BLOCKED'))

    def test_wrong_trusted_pin(self):
        code,r=self.call(self.flags[:-1]+['0'*64])
        self.assertEqual((code,r['status']),(2,'BLOCKED'))

    def test_existing_receipt_never_overwritten(self):
        self.out.write_text('prior')
        p=subprocess.run(self.base+self.flags,capture_output=True,timeout=20)
        self.assertNotEqual(p.returncode,0)
        self.assertEqual(self.out.read_text(),'prior')


if __name__ == '__main__': unittest.main()

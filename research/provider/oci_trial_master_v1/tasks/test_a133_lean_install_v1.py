import io
import pathlib
import resource
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import a133_lean_install_v1 as a

class LeanTests(unittest.TestCase):
    def test_gate_c1_c2_c3(self):
        good=dict.fromkeys(a.BRAKES,True)
        a.gate(65534,'aarch64',good,16*a.GIB,30*a.GIB)
        for uid,arch,tools,ram,free in [(0,'aarch64',good,16*a.GIB,30*a.GIB),(65534,'x86_64',good,16*a.GIB,30*a.GIB),(65534,'aarch64',{},16*a.GIB,30*a.GIB),(65534,'aarch64',good,7*a.GIB,30*a.GIB),(65534,'aarch64',good,16*a.GIB,22*a.GIB)]:
            with self.subTest(uid=uid,arch=arch,ram=ram,free=free),self.assertRaises(a.Blocked):a.gate(uid,arch,tools,ram,free)
    def test_nproc(self):
        self.assertEqual(a.nproc_limit(50,-1,-1),306)
        self.assertEqual(a.nproc_limit(50,600,700),306)
        with self.assertRaises(a.Blocked):a.nproc_limit(500,600,600)
    def test_sig(self):
        a.verify_signature('[GNUPG:] VALIDSIG '+a.KEY+' a b c')
        with self.assertRaises(a.Blocked):a.verify_signature('[GNUPG:] VALIDSIG bad')
        with self.assertRaises(a.Blocked):a.verify_signature('[GNUPG:] BADSIG x\n[GNUPG:] VALIDSIG '+a.KEY)
    def test_swift_version(self):
        a.swift_version('Swift version 6.4.3\nTarget: aarch64-unknown-linux-gnu')
        for x in ['Swift version 6.4.2 aarch64','Swift version 6.4.3 x86_64']:
            with self.assertRaises(a.Blocked):a.swift_version(x)
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            for path,good in [('swift/usr/bin/swift',True),('../escape',False),('/absolute',False)]:
                b=io.BytesIO()
                with tarfile.open(fileobj=b,mode='w') as t:
                    m=tarfile.TarInfo(path);m.size=1;t.addfile(m,io.BytesIO(b'x'))
                b.seek(0)
                with tarfile.open(fileobj=b) as t:
                    if good:self.assertEqual(a.archive_ok(t,pathlib.Path(d),lambda:None),'swift')
                    else:
                        with self.assertRaises(a.Blocked):a.archive_ok(t,pathlib.Path(d),lambda:None)
    def test_result_exact_seeds(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'log'; seeds=list(range(1,301))+[582,967,1667,1830]
            lines=[f'◇ Test case passing 1 argument seed → {n} to everyRuleHoldsForARandomLibrary(seed:) started.' for n in seeds]
            end=['✔ Test everyRuleHoldsForARandomLibrary(seed:) with 304 test cases passed after 81 seconds.','✔ Test run with 1 test in 1 suite passed after 81 seconds.']
            p.write_text('\n'.join(lines+end));self.assertTrue(a.result_summary(p)['seed_count_proven']);self.assertTrue(a.result_summary(p)['summary_passed'])
            p.write_text('\n'.join(lines[1:]+end));self.assertFalse(a.result_summary(p)['seed_count_proven'])
            p.write_text('\n'.join(lines+end+['✘ failure']));self.assertEqual(a.result_summary(p)['failed_markers'],1)
    def test_proc(self):
        import os
        self.assertEqual(a.process(os.getpid())['pgrp'],os.getpgrp())
        self.assertEqual(a.process(os.getpid())['session'],os.getsid(0))
    def test_atomic(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'state.json';a.atomic(p,{'x':1});a.atomic(p,{'x':2});self.assertEqual(p.read_text(),'{"x": 2}\n')

if __name__=='__main__':unittest.main()

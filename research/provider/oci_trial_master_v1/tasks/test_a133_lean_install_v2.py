import io
import json
import pathlib
import threading
import time
import resource
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import a133_lean_install_v2 as a

# Stub worker for the supervise/stop/finish paths (R1/R2): sleeps, then writes a K0_PASSED result
# with the real blob of itself, exactly like work() would.
STUB = (
    'import hashlib,json,pathlib,time\n'
    'time.sleep(SECS)\n'
    'b=pathlib.Path("worker.py").read_bytes()\n'
    'r={"status":"K0_PASSED","source_blob":hashlib.sha1(("blob %d"%len(b)).encode()+b"\\0"+b).hexdigest()}\n'
    'pathlib.Path("work-result.json").write_text(json.dumps(r))\n'
)

def stub_job(base, secs):
    job = pathlib.Path(base)/a.ID
    job.mkdir(mode=0o700)
    (job/'worker.py').write_text(STUB.replace('SECS', str(secs)))
    return job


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

    def test_supervise_runs_loop_writes_terminal_and_publishes(self):
        # R1: the loop must survive several turns (log size check on the open file).
        with tempfile.TemporaryDirectory() as d:
            job = stub_job(d, 3); calls = []
            with patch.object(a, 'publish', lambda j, r, already_locked=False: calls.append((r['status'], already_locked))):
                self.assertEqual(a.supervise(job, 300), 0)
            t = json.loads((job/'terminal.json').read_text())
            self.assertEqual((t['status'], t['group_empty'], t['stopped']), ('K0_PASSED', True, False))
            self.assertEqual(calls, [('K0_PASSED', False)])
    def test_stop_request_ends_group(self):
        with tempfile.TemporaryDirectory() as d:
            job = stub_job(d, 60); calls = []; done = threading.Event()
            def stopper():
                for _ in range(200):
                    if (job/'lease.json').exists() or done.is_set(): break
                    time.sleep(.05)
                if not done.wait(1.5): a.control('stop')  # only while root() is still patched
            with patch.object(a, 'root', lambda: pathlib.Path(d)), \
                 patch.object(a, 'publish', lambda j, r, already_locked=False: calls.append(r['status'])):
                th = threading.Thread(target=stopper); th.start(); started = time.monotonic()
                try: rc = a.supervise(job, 300)
                finally: done.set(); th.join()
            self.assertEqual(rc, 75)
            self.assertLess(time.monotonic()-started, 20)
            t = json.loads((job/'terminal.json').read_text())
            self.assertEqual((t['status'], t['group_empty'], t['stopped']), ('STOPPED', True, True))
            self.assertEqual(calls, ['STOPPED'])
    def test_leftover_group_member_is_killed(self):
        # R3: a process left behind in the job group is killed and waited for, not reported as a live group.
        with tempfile.TemporaryDirectory() as d:
            job = stub_job(d, 1)
            body = (job/'worker.py').read_text().replace('time.sleep(1)', 'import subprocess; subprocess.Popen(["sleep","30"]); time.sleep(1)')
            (job/'worker.py').write_text(body)
            with patch.object(a, 'publish', lambda j, r, already_locked=False: None):
                self.assertEqual(a.supervise(job, 300), 0)
            t = json.loads((job/'terminal.json').read_text())
            self.assertEqual((t['status'], t['group_empty']), ('K0_PASSED', True))
    def test_zombie_is_not_a_group_member(self):
        import os, subprocess
        z = subprocess.Popen(['true'], start_new_session=True)
        for _ in range(100):
            if a.zombie(z.pid): break
            time.sleep(.02)
        self.assertTrue(a.zombie(z.pid))
        self.assertEqual(a.group_members(z.pid), [])
        z.wait()
    def test_finish_publishes_existing_terminal(self):
        with tempfile.TemporaryDirectory() as d:
            job = stub_job(d, 2); calls = []
            with patch.object(a, 'root', lambda: pathlib.Path(d)), \
                 patch.object(a, 'publish', lambda j, r, already_locked=False: calls.append((r['status'], already_locked))):
                a.supervise(job, 300)
                self.assertEqual(a.control('finish'), 0)
            self.assertEqual(calls, [('K0_PASSED', False), ('K0_PASSED', True)])


class RpmTests(unittest.TestCase):
    def test_url(self):
        url='https://yum.oracle.com/repo/OracleLinux/OL9/appstream/aarch64/getPackage/sqlite-devel-1.aarch64.rpm'
        self.assertEqual(a.rpm_url(url+'\n'),url)
        for s in ['https://evil.example/x.aarch64.rpm','http://yum.oracle.com/x.aarch64.rpm',url.replace('aarch64.rpm','x86_64.rpm'),url+'\n'+url+'?x=1']:
            with self.assertRaises(a.Blocked):a.rpm_url(s)
    def test_tail(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'error.log'
            p.write_text('\n'.join(str(i) for i in range(100))+'\ntoken=secret123 /home/myuser/foo')
            s=a.error_tail(p);self.assertLessEqual(len(s.splitlines()),40)
            self.assertNotIn('secret123',s);self.assertNotIn('myuser',s);self.assertIn('99',s)
    def test_paths(self):
        a.package_paths('/usr/include/sqlite3.h\n/usr/lib64/libsqlite3.so')
        for name in ['../bad','/usr/../bad','/etc/passwd','usr/lib']:
            with self.assertRaises(a.Blocked):a.package_paths(name)
    def test_clang_cfg_reaches_manifest_link(self):
        # F2: SwiftPM links Package.swift without -X flags; the config next to clang carries lld and the GCC prefix.
        with tempfile.TemporaryDirectory() as d:
            b=pathlib.Path(d)/'bin';b.mkdir();prefix=pathlib.Path(d)/'rpm-prefix'
            cfg=a.write_clang_cfg(b,prefix)
            self.assertEqual(cfg.read_text().splitlines(),['-fuse-ld=lld','--gcc-toolchain='+str(prefix/'usr')])
            with self.assertRaises(a.Blocked):a.write_clang_cfg(b,prefix)
    def test_source_compiles(self):
        # F1: the r2 candidate @9375cc2 did not parse (line 249); guard the whole file.
        import ast;ast.parse(pathlib.Path(a.__file__).read_text())
if __name__=='__main__':unittest.main()


import base64
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
import a136_prepare_runner_v1 as a


class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name)

    def archive(self, extra=None):
        p=self.d/'fixture.tar.gz'
        with tarfile.open(p,'w:gz') as t:
            for name in ('config.sh','run.sh','bin/Runner.Listener','bin/Runner.Worker'):
                data=b'fixture'; member=tarfile.TarInfo(name); member.size=len(data); t.addfile(member,io.BytesIO(data))
            if extra:
                member=tarfile.TarInfo(extra); member.size=1; t.addfile(member,io.BytesIO(b'x'))
        return p,hashlib.sha256(p.read_bytes()).hexdigest()

    def test_extract(self):
        p,h=self.archive(); a.extract(p,self.d/'out',h)
        self.assertEqual((self.d/'out/config.sh').read_bytes(),b'fixture')

    def test_bad_hash(self):
        p,h=self.archive()
        with self.assertRaises(ValueError): a.extract(p,self.d/'out','0'*64)
        self.assertFalse((self.d/'out').exists())

    def test_escape(self):
        p,h=self.archive('../../escape')
        with self.assertRaises(tarfile.FilterError): a.extract(p,self.d/'out',h)
        self.assertFalse((self.d.parent/'escape').exists())

    def test_atomic(self):
        p=self.d/'state.json'; a.atomic(p,{'x':1}); a.atomic(p,{'x':2}); self.assertEqual(p.read_text(),'{"x": 2}\n')

    def test_key_roundtrip(self):
        old=os.umask(0o077)
        try: pub=a.make_key(self.d,{'PATH':'/usr/bin:/bin','HOME':str(self.d),'LC_ALL':'C'})
        finally: os.umask(old)
        (self.d/'pub.der').write_bytes(base64.b64decode(pub))
        args=['-pkeyopt','rsa_padding_mode:oaep','-pkeyopt','rsa_oaep_md:sha256','-pkeyopt','rsa_mgf1_md:sha256']
        c=subprocess.run(['/usr/bin/openssl','pkeyutl','-encrypt','-pubin','-keyform','DER','-inkey',str(self.d/'pub.der'),*args],input=b'SYNTHETIC-TEST-TOKEN',capture_output=True,check=True).stdout
        p=subprocess.run(['/usr/bin/openssl','pkeyutl','-decrypt','-inkey',str(self.d/'registration-key.pem'),*args],input=c,capture_output=True,check=True).stdout
        self.assertEqual(p,b'SYNTHETIC-TEST-TOKEN')
        with self.assertRaises(ValueError): a.make_key(self.d,os.environ.copy())

    def test_failure_report_has_code_and_tail(self):
        r=self.d/'r'; r.mkdir(); job=r/'job'; job.mkdir()
        old=(a.gate,a.publish,a.command); seen=[]
        def fake(args,cwd,seconds,env):
            a.LAST.clear(); a.LAST.update(args=['curl','--proto'],returncode=6,tail=['curl: (6) Could not resolve host'])
            return subprocess.CompletedProcess(args,6,b'curl: (6) Could not resolve host\n')
        a.gate=lambda r: None; a.publish=lambda r,rep: seen.append(rep); a.command=fake
        try: rc=a.work(r,job)
        finally: a.gate,a.publish,a.command=old
        self.assertEqual(rc,75); rep=seen[0]
        self.assertEqual((rep['status'],rep['reason'],rep['code']),('BLOCKED','DOWNLOAD','DOWNLOAD'))
        self.assertEqual(rep['last_command']['tail'],['curl: (6) Could not resolve host'])

    def test_icu_probe_reports_bool_or_none(self):
        v=a.icu_present({'PATH':'/usr/bin:/bin'})
        self.assertIn(v,(True,False,None))

    def test_command_keeps_tail(self):
        a.command(['/bin/sh','-c','for i in $(seq 1 30); do echo line$i; done; exit 3'],self.d,10,{'PATH':'/usr/bin:/bin'})
        self.assertEqual((a.LAST['returncode'],len(a.LAST['tail']),a.LAST['tail'][-1]),(3,20,'line30'))

if __name__=='__main__': unittest.main()

"""Focused regression for transport, not native Swift or a product gate."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import grenzfaelle as g

APP=dict(kopf='a'*40,kopf_gleich=True,sauber=True,kern_fuenf=True,export_test=True)
COMP='b'*40


class Transport(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)
        self.panel=self.root/'panel'
        self.row={'case':'four'}
        for folder,key,data in [('input','input_sha256',{'assets':[]}),('actions','actions_sha256',{'confirmed_home_locations':[]})]:
            p=self.panel/folder;p.mkdir(parents=True);raw=g.kanonisch(data);(p/'four.json').write_bytes(raw);self.row[key]=g.sha256(raw)
        self.m=dict(schema='a141-boundary-manifest/1',app_commit=APP['kopf'],cases=[self.row]);raw=g.kanonisch(self.m);(self.panel/'manifest.json').write_bytes(raw);self.pin=g.sha256(raw)
        self.out=self.root/'out'
        self.argv=['--app',str(self.root/'app'),'--panel',str(self.panel),'--out',str(self.out),'--vergleich',str(self.root),'--referenz',str(self.root),'--manifest-sha256',self.pin,'--comparison-commit',COMP]

    def report(self,status='FINDING',kind='native_reported',context='c'*64):
        return dict(summary=dict(schema='a148-boundary-summary/1',not_a_gate=True,manifest_sha256=self.pin,comparison_commit=COMP,app_commit=APP['kopf'],planned=1),records=[dict(case='four',status=status,evidence_kind=kind,context_sha256=context,observation_sha256='d'*64)])

    def run_main(self,*,export_rc=0,app_after=None,report=None,export_present=True):
        def swift(*args):
            if export_present:(self.out/'beobachtungen/four.json').write_bytes(b'{}')
            return {'bau':{'rc':0},'export':{'rc':export_rc}}
        def compare(*args,**kwargs):
            (self.out/'bericht.json').write_bytes(g.kanonisch(self.report() if report is None else report))
            return type('Result',(),dict(returncode=0,stdout='',stderr=''))()
        with patch.object(g,'app_pruefen',side_effect=[APP,APP if app_after is None else app_after]),patch.object(g,'swift',side_effect=swift),patch.object(g.subprocess,'run',side_effect=compare):
            return g.main(self.argv)

    def test_bad_app_never_starts_swift(self):
        for key in ('kopf_gleich','sauber','export_test'):
            with self.subTest(key=key),patch.object(g,'app_pruefen',return_value=dict(APP,**{key:False})),patch.object(g,'swift') as run:
                self.out=self.root/('bad-'+key);argv=self.argv.copy();argv[argv.index('--out')+1]=str(self.out)
                with self.assertRaises(g.Abbruch):g.main(argv)
                run.assert_not_called()

    def test_export_failure_with_partial_file(self):
        self.assertEqual(self.run_main(export_rc=1),1)
        c=json.loads((self.out/'kontexte/four.json').read_bytes());self.assertFalse(c['flags']['build_verified']);self.assertFalse(c['flags']['classification_complete'])

    def test_app_changed_during_run(self):
        self.assertEqual(self.run_main(app_after=dict(APP,sauber=False)),1)
        c=json.loads((self.out/'kontexte/four.json').read_bytes());self.assertFalse(c['flags']['build_verified'])

    def test_missing_export_not_completed(self):
        self.assertEqual(self.run_main(report=self.report(status='EXECUTION_FAILURE',kind=None,context=None),export_present=False),1)

    def test_findings_not_a_gate(self):
        self.assertEqual(self.run_main(),0)

    def test_report_binding(self):
        for k in ('manifest_sha256','comparison_commit','app_commit','planned'):
            r=self.report();r['summary'][k]=None;self.assertFalse(g.bericht_vollstaendig(r,self.m,self.pin,COMP))
        self.assertTrue(g.bericht_vollstaendig(self.report(status='UNMEASURED'),self.m,self.pin,COMP))
        self.assertFalse(g.bericht_vollstaendig(self.report(kind=None,context=None),self.m,self.pin,COMP))

    def test_exit_codes_require_both(self):
        self.assertFalse(g.swift_ok({'bau':{'rc':0}}));self.assertFalse(g.swift_ok({'bau':{'rc':0},'export':{'rc':1}}));self.assertFalse(g.swift_ok({'bau':{'rc':False},'export':{'rc':0}}));self.assertTrue(g.swift_ok({'bau':{'rc':0},'export':{'rc':0}}))

if __name__=='__main__':unittest.main()

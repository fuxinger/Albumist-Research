import json,tempfile, pathlib, unittest
from unittest.mock import patch
import local_master_30k as m
class Controls(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name)
  self.data=self.root/'master30k_commons';self.data.mkdir();self.a=self.root/'master30k_incremental_audit';self.a.mkdir();self.p=self.root/'master30k_pipeline';self.p.mkdir()
  self.write_data(1);self.db=m.open_db(self.root/'test.sqlite')
 def tearDown(self):self.db.close();self.tmp.cleanup()
 def write_data(self,n):
  raw=b''.join((json.dumps({'id':i})+'\n').encode() for i in range(n));(self.data/'rows.jsonl').write_bytes(raw);(self.data/'summary.json').write_text(json.dumps({'status':'CANDIDATE_ACQUISITION_ONLY','model_tests_authorized':False,'journal_sha256':m.sha(raw),'physical_unique_jpeg_candidates':n,'halt_reason':None}));return m.sha(raw)
 def write_audit(self,n):
  q=self.a/'chunk_00000000.json';q.write_text(json.dumps({'end':n}));chain=m.sha(q.read_bytes());(self.a/'summary.json').write_text(json.dumps({'screened_total':n,'checkpoint_chain_sha256':chain}));return chain
 def advance(self,prior,added=1,screened=1):
  journal=self.write_data(prior['rows']+added);chain=self.write_audit(screened);s={'status':'COMPLETE_WORKSTREAMS','prefix_intact':True,'model_tests_authorized':False,'initial_journal_sha256':prior['journal'],'initial_rows':prior['rows'],'acquisition':{'value':{'physical_unique_jpeg_candidates':prior['rows']+added,'added':added,'journal_sha256':journal,'halt_reason':None}},'audit':{'value':{'previously_screened':prior['screened'],'journal_sha256':prior['journal'],'screened_total':screened,'checkpoint_chain_sha256':chain}}};(self.p/'summary.json').write_text(json.dumps(s));return s
 def test_evidence(self):self.assertEqual(m.evidence(self.root)['rows'],1)
 def test_bad_journal(self):
  (self.data/'rows.jsonl').write_text('corrupt\n');self.assertRaises(ValueError,m.evidence,self.root)
 def test_bad_audit_tip(self):
  self.write_audit(1);(self.a/'chunk_00000000.json').write_text('changed');self.assertRaises(ValueError,m.evidence,self.root)
 def test_claim_and_finish(self):
  e=m.evidence(self.root);r=m.claim(self.db,e);m.finish(self.db,r,'success','abc');self.assertEqual(self.db.execute('select status from jobs').fetchone()[0],'success')
 def test_no_concurrent_claim(self):
  e=m.evidence(self.root);m.claim(self.db,e);self.assertRaises(ValueError,m.claim,self.db,dict(e,rows=2))
 def test_no_repeat(self):
  e=m.evidence(self.root);r=m.claim(self.db,e);m.finish(self.db,r,'success');self.assertRaises(ValueError,m.claim,self.db,e)
 def test_persistence(self):
  e=m.evidence(self.root);r=m.claim(self.db,e);m.finish(self.db,r,'blocked',error='fixture');d=m.open_db(self.root/'test.sqlite');self.assertEqual(d.execute('select status from jobs').fetchone()[0],'blocked');d.close()
 def test_valid_receipt(self):
  e=m.evidence(self.root);self.advance(e);self.assertTrue(m.validate_result(self.root,e)[1])
 def test_stale_receipt(self):
  e=m.evidence(self.root);self.advance(e);self.assertRaises(ValueError,m.validate_result,self.root,dict(e,journal='wrong'))
 def test_no_progress(self):
  self.write_audit(1);e=m.evidence(self.root);self.advance(e,0,1);self.assertEqual(m.validate_result(self.root,e)[1:],(False,'no new work'))
 def test_source_stop(self):
  e=m.evidence(self.root);s=self.advance(e);s['acquisition']['value']['halt_reason']='throttle';(self.p/'summary.json').write_text(json.dumps(s));self.assertFalse(m.validate_result(self.root,e)[1])
 def test_bounded_cycles(self):self.assertRaises(ValueError,m.run,self.root,4)
 def test_actual_queue_two_mock_cycles(self):
  def child(*a,**kw):
   e=m.evidence(self.root);self.advance(e,1,e['screened']+1);return type('Result',(),{'returncode':0})()
  with patch.object(m.subprocess,'run',side_effect=child):r=m.run(self.root,2)
  self.assertEqual(len(r['cycles']),2);self.assertEqual(m.evidence(self.root)['rows'],3);self.assertTrue(all(x['progress'] for x in r['cycles']))
 def test_interruption_failclosed(self):
  q=self.root/'master30k_local_master';q.mkdir();d=m.open_db(q/'queue.sqlite');m.claim(d,m.evidence(self.root));d.close();self.assertRaises(ValueError,m.run,self.root,1)
if __name__=='__main__':unittest.main(verbosity=2)

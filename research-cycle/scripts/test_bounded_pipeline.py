"""Finite fake-worker integration tests; no simulator or PPO."""
import json,sys,tempfile,unittest
from pathlib import Path
from bounded_pipeline import freeze,run,close
class TestPipeline(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.r=Path(self.tmp.name);self.src=self.r/'src';self.src.mkdir();self.out=self.r/'run'
 def tearDown(self):self.tmp.cleanup()
 def prepare(self,code,checks=None,timeout=2):
  (self.src/'worker.py').write_text('import json,sys,time\nfrom pathlib import Path\no=Path(sys.argv[1])\n'+code)
  p=dict(schema=1,wall_budget_s=timeout,sources=['worker.py'],stages=[dict(id='probe',kind='test',argv=[sys.executable,'{source}/worker.py','{output}'],timeout_s=timeout,max_updates=0,report='result.json',checks=checks or [dict(key='gate',op='eq',value=True)])]);path=self.r/'plan.json';path.write_text(json.dumps(p));freeze(path,self.src,self.out)
 def test_success_and_no_replay(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='completed',actual_updates=0,gate=True)))")
  self.assertEqual(run(self.out,'probe')['status'],'passed');self.assertEqual(close(self.out)['actual_updates'],0)
  with self.assertRaises(FileExistsError):run(self.out,'probe')
 def test_exit_zero_does_not_prove_completion(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='failed',actual_updates=0,gate=True)))");self.assertEqual(run(self.out,'probe')['status'],'failed')
 def test_missing_evidence(self):
  self.prepare('pass');self.assertEqual(run(self.out,'probe')['status'],'failed')
 def test_gate_is_required(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='completed',actual_updates=0,gate=False)))");self.assertEqual(run(self.out,'probe')['status'],'failed')
 def test_budget_violation(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='completed',actual_updates=1,gate=True)))");self.assertEqual(run(self.out,'probe')['status'],'failed')
 def test_timeout(self):
  self.prepare('time.sleep(30)',timeout=.1);s=run(self.out,'probe');self.assertEqual(s['status'],'failed');self.assertLess(s['elapsed_s'],4)
 def test_mutated_frozen_source(self):
  self.prepare('pass');(self.out/'source/worker.py').write_text('pass')
  with self.assertRaises(ValueError):run(self.out,'probe')
 def test_dependency_tampering_blocks_next_stage(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='completed',actual_updates=0,gate=True)))")
  # Build a new registered two-stage experiment, then alter only the completed evidence.
  p=self.r/'plan.json';d=json.loads(p.read_text());d['wall_budget_s']=4;next_stage=dict(d['stages'][0],id='next',depends_on=['probe']);d['stages'].append(next_stage);p.write_text(json.dumps(d));out=self.r/'two';freeze(p,self.src,out);run(out,'probe');(out/'stages/probe/result.json').write_text('{}')
  with self.assertRaises(ValueError):run(out,'next')
  self.assertFalse((out/'stages/next').exists())
 def test_result_tampering(self):
  self.prepare("(o/'result.json').write_text(json.dumps(dict(status='completed',actual_updates=0,gate=True)))");run(self.out,'probe');(self.out/'stages/probe/result.json').write_text('{}')
  with self.assertRaises(ValueError):close(self.out)
if __name__=='__main__':unittest.main()

"""Finite fake-worker integration tests; no simulator or PPO."""
import json,sys,tempfile,unittest
from pathlib import Path
from bounded_pipeline import freeze,run,close,validate_plan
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

class TestArtifactChecks(unittest.TestCase):
    """Only tiny local files and dummy adapter processes."""
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / 'run'
        self.stage = dict(id='first', kind='test', timeout_s=3, max_updates=0,
                          report='result.json', checks=[dict(key='ok', op='eq', value=True)],
                          argv=[sys.executable, '{source}/dummy.py', '{output}'])
        self.plan = dict(schema=1, sources=['dummy.py'], wall_budget_s=9, stages=[self.stage])

    def start(self, extra=''):
        src = self.root / 'src'
        src.mkdir()
        (src / 'dummy.py').write_text(
            "import json,sys,hashlib\nfrom pathlib import Path\nout=Path(sys.argv[1])\n"
            "r=dict(status='completed', actual_updates=0, ok=True)\n" + extra +
            "\n(out/'result.json').write_text(json.dumps(r))\n")
        plan = self.root / 'plan.json'
        plan.write_text(json.dumps(self.plan))
        freeze(plan, src, self.out)
        return run(self.out, 'first')['status']

    def test_argv_is_a_list(self):
        self.stage['argv'] = 'echo'
        with self.assertRaises(ValueError):
            validate_plan(self.plan)

    def test_reserved_report_names(self):
        for name in ('./supervisor.json', 'worker.log', 'worker.log/result.json'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.stage['report'] = name
                validate_plan(self.plan)

    def test_report_link_rejected_even_with_identical_bytes(self):
        self.plan['stages'].append(dict(self.stage, id='second', depends_on=['first']))
        self.assertEqual(self.start(), 'passed')
        report = self.out / 'stages/first/result.json'
        moved = report.rename(self.root / 'copy.json')
        report.symlink_to(moved)
        with self.assertRaises(ValueError):
            run(self.out, 'second')
        self.assertFalse((self.out / 'stages/second').exists())

    def test_close_rejects_moved_stage(self):
        self.assertEqual(self.start(), 'passed')
        stage = self.out / 'stages/first'
        stage.symlink_to(stage.rename(self.root / 'moved'), target_is_directory=True)
        with self.assertRaises(ValueError):
            close(self.out)

    def test_close_does_not_write_through_dangling_link(self):
        self.assertEqual(self.start(), 'passed')
        outside = self.root / 'absent'
        (self.out / 'closeout.json').symlink_to(outside)
        with self.assertRaises((ValueError, FileExistsError)):
            close(self.out)
        self.assertFalse(outside.exists())

    def test_dependency_closure(self):
        self.plan['stages'].extend([dict(self.stage, id='second', depends_on=['first']),
                                    dict(self.stage, id='third', depends_on=['second'])])
        self.assertEqual(self.start(), 'passed')
        self.assertEqual(run(self.out, 'second')['status'], 'passed')
        (self.out / 'stages/first/result.json').write_text('{}')
        with self.assertRaises(ValueError):
            run(self.out, 'third')
        self.assertFalse((self.out / 'stages/third').exists())

    def test_supervisor_update_mismatch(self):
        self.assertEqual(self.start(), 'passed')
        path = self.out / 'stages/first/supervisor.json'
        data = json.loads(path.read_text())
        data['actual_updates'] = 12
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            close(self.out)

    def checkpoint(self, mkdir):
        self.stage.update(kind='train', max_updates=2, argv=self.stage['argv'] + ['{max_updates}'])
        return self.start(mkdir + "\ncp=out/'models/small.pt'\ncp.write_bytes(b'fixture')\n"
                          "r.update(actual_updates=1, checkpoint='models/small.pt', "
                          "checkpoint_sha256=hashlib.sha256(cp.read_bytes()).hexdigest())")

    def test_linked_checkpoint_directory(self):
        self.assertEqual(self.checkpoint("(out/'models').symlink_to(out.parent)"), 'failed')

    def test_nested_checkpoint_within_cap(self):
        self.assertEqual(self.checkpoint("(out/'models').mkdir()"), 'passed')
        self.assertEqual(close(self.out)['actual_updates'], 1)

if __name__=='__main__':unittest.main()

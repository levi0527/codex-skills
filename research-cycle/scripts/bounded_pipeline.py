"""Bounded artifact pipeline. Freeze and each stage are explicit; never auto-retry training."""
import argparse,hashlib,json,math,os,signal,subprocess,time
from pathlib import Path

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def write(p,d,*,replace=False):
 # Only the supervisor's own running record may be updated in place.
 if replace and (p.is_symlink() or not p.is_file() or p.stat().st_nlink!=1):
  raise ValueError('Supervisor record moved or linked')
 with p.open('w' if replace else 'x',encoding='utf-8') as f:
  f.write(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def relative(name):
 if not isinstance(name,str):raise ValueError('Expected a relative path string')
 p=Path(name)
 if p.is_absolute() or '..' in p.parts or not p.parts:raise ValueError('Expected confined relative file: '+name)
 return p
def confined(root,name):
 # Validate all components on each read, including after transfer or handoff.
 path=root
 for part in relative(name).parts:
  path=path/part
  if path.is_symlink():raise ValueError('Linked artifact refused: '+str(path))
 return path

def artifact_name(name):
 p=relative(name)
 if p.parts[0] in ('supervisor.json','worker.log'):raise ValueError('Reserved supervisor path')
 return p

def validate_plan(p):
 if not isinstance(p['sources'],list) or not isinstance(p['stages'],list):raise ValueError('Expected lists of sources and stages')
 if p['schema']!=1 or not finite(p['wall_budget_s']) or p['wall_budget_s']<=0:raise ValueError('Invalid total wall budget')
 ids=[];total=0
 for s in p['stages']:
  n=s['id']
  if not isinstance(n,str) or not n or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789_-' for c in n) or n in ids:raise ValueError('Invalid stage ID')
  if s['kind'] not in ('test','evaluate','train','export'):raise ValueError('Invalid kind')
  if not finite(s['timeout_s']) or s['timeout_s']<=0 or type(s['max_updates']) is not int or s['max_updates']<0:raise ValueError('Invalid stage budget')
  if s['kind']!='train' and s['max_updates']!=0:raise ValueError('Only train may update')
  if not isinstance(s['argv'],list) or not s['argv'] or not s['argv'][0] or any(not isinstance(a,str) for a in s['argv']):raise ValueError('Use explicit argv list')
  if not isinstance(s.get('depends_on',[]),list):raise ValueError('Expected dependency list')
  if s['kind']=='train' and (s['max_updates']==0 or not any('{max_updates}' in a for a in s['argv'])):raise ValueError('Training adapter must consume update cap')
  if any(d not in ids for d in s.get('depends_on',[])):raise ValueError('Dependency must precede stage')
  for rule in s['checks']:
   if rule['op'] not in ('eq','le','ge') or not rule['key']:raise ValueError('Invalid evidence predicate')
  artifact_name(s['report']);ids.append(n);total+=s['timeout_s']
 if not ids or total>p['wall_budget_s']:raise ValueError('Stages exceed total wall budget')
 for n in p['sources']:relative(n)
 if not p['sources']:raise ValueError('Source closure required')
 return p

def freeze(plan,root,out):
 if Path(out).is_symlink():raise ValueError('Linked run directory refused')
 plan=Path(plan);root=Path(root).resolve();out=Path(out).resolve();p=validate_plan(json.loads(plan.read_text()))
 out.mkdir(parents=True,exist_ok=False);(out/'source').mkdir();m={}
 for n in p['sources']:
  src=confined(root,n)
  data=src.read_bytes();dst=out/'source'/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data);m[n]=sha(dst)
 write(out/'plan.json',p);write(out/'manifest.json',dict(plan_sha256=sha(out/'plan.json'),sources=m));return dict(status='frozen',sources=len(m))

def identity(out):
 m=json.loads(confined(out,'manifest.json').read_text())
 plan=confined(out,'plan.json')
 if sha(plan)!=m['plan_sha256']:raise ValueError('Plan changed after freeze')
 p=validate_plan(json.loads(plan.read_text()))
 if set(p['sources'])!=set(m['sources']):raise ValueError('Source manifest incomplete')
 for n,h in m['sources'].items():
  if sha(confined(out,'source/'+n))!=h:raise ValueError('Frozen source changed: '+n)
 return p

def get(d,path):
 for k in path.split('.'):d=d[k]
 return d

def evidence(report,s,stage_out):
 if report.get('status')!='completed':raise ValueError('Worker did not declare completion')
 u=report.get('actual_updates')
 if type(u) is not int or not 0<=u<=s['max_updates']:raise ValueError('Actual update budget invalid/exceeded')
 if s['kind']=='train':
  name=artifact_name(report['checkpoint'])
  if name==relative(s['report']):raise ValueError('Checkpoint aliases report')
  cp=confined(stage_out,str(name))
  if not cp.is_file() or cp.stat().st_size==0 or sha(cp)!=report['checkpoint_sha256']:raise ValueError('Checkpoint identity missing')
 for rule in s['checks']:
  v=get(report,rule['key']);op=rule['op'];want=rule['value']
  if op=='eq':ok=type(v)==type(want) and v==want
  else:ok=finite(v) and finite(want) and (v<=want if op=='le' else v>=want)
  if not ok:raise ValueError('Evidence gate failed: '+rule['key'])
 return u

def verified_stage(out,s):
 d=confined(out,'stages/'+s['id'])
 v=json.loads(confined(d,'supervisor.json').read_text())
 rp=confined(d,s['report'])
 if v['status']!='passed' or not rp.is_file() or sha(rp)!=v['report_sha256']:
  raise ValueError('Missing/failed/changed stage evidence: '+s['id'])
 updates=evidence(json.loads(rp.read_text()),s,d)
 if type(v.get('actual_updates')) is not int or v['actual_updates']!=updates:
  raise ValueError('Supervisor and worker update counts disagree: '+s['id'])
 return v

def run(out,name):
 out=Path(out).resolve();p=identity(out);s=next(s for s in p['stages'] if s['id']==name)
 # Dependencies precede consumers in a validated plan. Check shared ancestors once.
 required=set(s.get('depends_on',[]))
 for stage in reversed(p['stages']):
  if stage['id'] in required:required.update(stage.get('depends_on',[]))
 for stage in p['stages']:
  if stage['id'] in required:verified_stage(out,stage)
 dest=confined(out,'stages/'+name);dest.mkdir(parents=True,exist_ok=False) # one attempt
 vals=dict(source=str(out/'source'),output=str(dest),max_updates=s['max_updates'])
 argv=[x.format(**vals) for x in s['argv']];env=dict(os.environ,**s.get('env',{}))
 if s['kind']!='train':env['WANDB_MODE']='disabled'
 started=time.monotonic();status=dict(status='running',argv=argv,timeout_s=s['timeout_s'],max_updates=s['max_updates'],started_unix=time.time(),wandb_mode=env.get('WANDB_MODE','unspecified'))
 write(dest/'supervisor.json',status);proc=None
 try:
  with (dest/'worker.log').open('wb') as log:
   proc=subprocess.Popen(argv,cwd=out/'source',env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
   try:code=proc.wait(timeout=s['timeout_s'])
   finally:
    # Do not leave descendants alive after parent exit or deadline.
    try:os.killpg(proc.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    if proc.poll() is None:
     try:proc.wait(timeout=2)
     except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
    try:os.killpg(proc.pid,signal.SIGKILL)
    except ProcessLookupError:pass
  status['returncode']=code
  if code:raise ValueError('Worker nonzero exit')
  identity(out)
  rp=confined(out,'stages/'+name+'/'+s['report'])
  if not rp.is_file():raise ValueError('Missing report file')
  report=json.loads(rp.read_text());status['actual_updates']=evidence(report,s,dest)
  status.update(status='passed',report_sha256=sha(rp))
 except Exception as e:status.update(status='failed',error=type(e).__name__+': '+str(e))
 finally:
  status['elapsed_s']=time.monotonic()-started
  write(confined(out,'stages/'+name+'/supervisor.json'),status,replace=True)
 return status

def close(out):
 out=Path(out).resolve();p=identity(out)
 states={s['id']:verified_stage(out,s) for s in p['stages']}
 result=dict(status='closed',actual_updates=sum(s['actual_updates'] for s in states.values()),stages=states)
 target=confined(out,'closeout.json')
 if target.exists():raise ValueError('Closeout already exists')
 write(target,result);return result

def main():
 ap=argparse.ArgumentParser(description=__doc__);sub=ap.add_subparsers(dest='cmd',required=True)
 f=sub.add_parser('freeze');f.add_argument('--plan',required=True);f.add_argument('--root',required=True);f.add_argument('--output',required=True)
 r=sub.add_parser('run');r.add_argument('--output',required=True);r.add_argument('--stage',required=True)
 c=sub.add_parser('close');c.add_argument('--output',required=True)
 a=ap.parse_args()
 if a.cmd=='freeze':result=freeze(a.plan,a.root,a.output)
 elif a.cmd=='run':result=run(a.output,a.stage)
 else:result=close(a.output)
 print(json.dumps(result,indent=2));return 1 if result['status']=='failed' else 0
if __name__=='__main__':raise SystemExit(main())

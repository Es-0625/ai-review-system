"""Exclusive no-model local check records; plans and source snapshots precede execution."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
W=Path(r'<WORKSPACE>');B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
N=B/'wholeflow-meaning-boundary-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v42';P=C.parent/'m1-completion-continuation-v41'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def sources():
 rows=[]
 for folder,dirs,files in os.walk(N,followlinks=False):
  dirs[:]=[d for d in dirs if d not in ['local-checks','execution-runs','__pycache__']]
  for d in dirs:assert not (Path(folder)/d).is_symlink() and not (Path(folder)/d).is_junction()
  rows.extend(Path(folder)/name for name in files)
 return sorted(rows)
def guard_verified(suite,data,guards):
 limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
 base=dict(forbidden_attempts=[],actual_model_calls=0,probe_calls=0,automatic_retries=0)
 def counted(scope):return dict(scope=scope,attempts=[],model_calls=0,probe_calls=0,auth_reads=0,automatic_retries=0,**limits)
 shapes={'task02':dict(schema_version='TASK02-NO-MODEL-GUARD-0.1',**base),'task03':dict(**base,synthetic_semantics_are_not_natural_language_accuracy=True),'task04':dict(**base,synthetic_semantics_are_not_natural_language_accuracy=True,**limits),'task05':dict(**base,semantic_accuracy_verified=False),'task06_node':counted('Task6 Node test process only'),'task06_inventory':counted('Task6 impacted inventory/source test process only'),'task07':counted('Task7 local test process only'),'python':dict(scope='Python unit test process; subprocess.run replaced at every execute_once invocation',actual_child_invocations=0,actual_model_calls=0,actual_probe_calls=0,actual_auth_reads=0,automatic_retries=0)}
 contract=doc(N/'runtime/local-check-contract.json');required=contract['python' if suite=='python' else 'node']['guards']
 if suite=='task7':required=[r for r in required if r['kind']=='task07']
 if suite=='runtime':required=[r for r in required if r['kind'] in ['task06_node','task06_inventory','task07']]
 expected={str(data/row['path']):shapes[row['kind']] for row in required}
 return set(expected)=={r['record_ref'] for r in guards} and all(doc(Path(name))==value for name,value in expected.items())
def run(label,suite):
 assert re.fullmatch(r'(red|green|final)-\d{3}',label)
 files={'task7':['source-closure','readiness'],'runtime':['control-restoration','runtime-inventory','source-closure','readiness'],'all':['policy','f01-binding','prompt-wire','expectations','report','fullflow','control-restoration','runtime-inventory','source-closure','readiness'],'python':[]}[suite]
 out=C/f'TASK07-{label}-{suite}';out.mkdir();data=out/'data';data.mkdir();(data/'f01').mkdir();snapshot=out/'sources';snapshot.mkdir()
 refs=[]
 snapshot_files=[Path(row['record_ref']) for row in doc(C/'TASK07-FREEZE-v06.json')['owned_source_snapshot']] if label.startswith('final') else sources()
 for index,file in enumerate(snapshot_files):
  dest=snapshot/f'{index:03d}{file.suffix}';dest.write_bytes(file.read_bytes());refs.append({**pin(file),'snapshot':pin(dest)})
 kind='python_unittest' if suite=='python' else 'node_tap'
 command=[sys.executable,'-X','utf8',str(N/'tests/execute-once.test.py')] if suite=='python' else ['node','--import',(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs').as_uri(),'--test','--test-isolation=none','--test-reporter=tap',*[str(N/'tests'/f'{name}.test.mjs') for name in files]]
 names=[]
 for name in files:
  text=(N/'tests'/f'{name}.test.mjs').read_text(encoding='utf-8')
  names.extend(re.findall(r"\btest\('([^'\n]+)'\s*,",text))
 # Dynamic Task6 cases and existing full suites have prior observed names.
 if suite in ['runtime','all']:
  previous=(P/'TASK06-green-007-node/stdout.log').read_text(encoding='utf-8')
  old=re.findall(r'^ok \d+ - (.+)$',previous,re.M)
  names=[n for n in names if n not in old]+old
  names=[n.replace('Task6 inventory pins','Task7 component inventory pins').replace('Task6 phase source closure','Task7 final source closure') for n in names]
 if suite=='all':
  previous=(N/'local-checks/task05-green-007/stdout.log').read_text(encoding='utf-8')
  historical=re.findall(r'^ok \d+ - (.+)$',previous,re.M)
  replacements={'Task 5 artifacts exist without Task 6-7 runtime or entrypoint stubs':'Task 7 artifacts include protected runtime and inactive preparation entrypoints','Task 4 inventory is exact and does not claim wholeflow completion or execution':'Task 7 inventory is exact and separates source closure from execution authority','Task5 source and prepared-plan references are independently fixed without claiming final closure':'Task7 source and prepared-plan references are independently fixed without execution authority'}
  historical=[replacements.get(n,n) for n in historical]
  names=list(dict.fromkeys(names+historical))
 if suite=='python':
  # unittest dynamically adds the same fixed fault matrix as Task6; list source declarations and matrix names.
  text=(N/'tests/execute-once.test.py').read_text(encoding='utf-8')
  names=re.findall(r'^ def (test_[a-z_0-9]+)\(',text,re.M)+['test_failure_'+n for n in re.findall(r"'([a-z_]+)':\[",text.split('for name,phases in {')[1])]
 names=list(dict.fromkeys(names))
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',M1_OBSERVATION_PROOF=str(data),TASK05_PROOF_DIR=str(data),TASK04_PROOF_DIR=str(data),TASK03_PROOF_DIR=str(data),TASK02_PROOF_DIR=str(data/'f01'),TASK06_PROOF_DIR=str(data))
 if suite=='python':env['TASK06_NODE_PROOF_DIR']=str(C/'TASK07-final-003-all/data')
 frozen=refs
 if label.startswith('final'):
  frozen=doc(C/'TASK07-FREEZE-v06.json')['source_bindings']
  for ref in frozen:assert pin(Path(ref['record_ref']))==ref
  contract=doc(N/'runtime/local-check-contract.json');names=contract['python' if suite=='python' else 'node']['names']
 plan=dict(schema_version='M1-TASK07-LOCAL-PLAN-0.1',kind=kind,command=command,cwd=str(W),environment={k:v for k,v in env.items() if k.startswith(('TASK','M1_OBSERVATION')) or k=='PYTHONDONTWRITEBYTECODE'},test_files=[pin(N/'tests'/f'{name}.test.mjs') for name in files] if files else [pin(N/'tests/execute-once.test.py')],planned_scenarios=[dict(name=n) for n in names],expected_tests=len(names),repetitions=1,automatic_retry=False,source_sha256={r['record_ref']:r['sha256'] for r in frozen},source_bindings=[{k:r[k] for k in ['record_ref','sha256','bytes']} for r in frozen],source_snapshot=refs,collector=pin(Path(__file__)))
 if label.startswith('final'):plan.update(frozen_anchors=doc(C/'TASK07-FREEZE-v06.json')['anchors'],local_check_contract=pin(N/'runtime/local-check-contract.json'))
 save(out/'plan.json',plan)
 with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:result=subprocess.run(command,cwd=W,env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
 raw=(out/'stdout.log').read_bytes();counts={k:int(v) for k,v in re.findall(rb'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)\s*$',raw,re.M)} if suite!='python' else doc(data/'python-counts.json') if (data/'python-counts.json').exists() else None
 if suite!='python':counts={k.decode():v for k,v in counts.items()}
 unchanged=all(pin(Path(ref['record_ref']))=={k:ref[k] for k in ['record_ref','sha256','bytes']} for ref in frozen)
 guard_contract=doc(N/'runtime/local-check-contract.json')['python' if suite=='python' else 'node']['guards']
 if suite=='task7':guard_contract=[row for row in guard_contract if row['kind']=='task07']
 if suite=='runtime':guard_contract=[row for row in guard_contract if row['kind'] in ['task06_node','task06_inventory','task07']]
 guards=[pin(data/row['path']) for row in guard_contract if (data/row['path']).is_file()];verified=bool(counts and counts.get('tests')==len(names) and guard_verified(suite,data,guards))
 record=dict(schema_version='M1-TASK07-LOCAL-CHECK-0.1',kind=kind,exit_code=result.returncode,counts=counts,source_unchanged=unchanged,plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),guards=guards,call_counts_verified=verified,actual_model_calls=0 if verified else None,actual_probe_calls=0 if verified else None,actual_auth_reads=0 if verified else None,automatic_retries=0,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
 save(out/'result.json',record);print(json.dumps(record))
if __name__=='__main__':run(sys.argv[1],sys.argv[2])

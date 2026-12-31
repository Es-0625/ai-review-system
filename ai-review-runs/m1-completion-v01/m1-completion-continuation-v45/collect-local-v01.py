"""Full frozen Node/Python executions. Every output directory is exclusive."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
C=Path(__file__).resolve().parent;W=C.parents[2];N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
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
 assert re.fullmatch(r'r[0-9]{2}',label) and suite in ['all','python']
 freeze=doc(C/f'FREEZE-{label}.json');contract=doc(N/'runtime/local-check-contract.json');kind='python_unittest' if suite=='python' else 'node_tap'
 fixed=contract['python' if suite=='python' else 'node'];bindings=freeze['source_bindings']
 for ref in bindings+list(freeze['helpers'].values()):assert pin(Path(ref['record_ref']))==ref
 out=C/f'full-{label}-{suite}';out.mkdir();data=out/'data';data.mkdir();(data/'f01').mkdir();snapshots=out/'sources';snapshots.mkdir();refs=[]
 for index,row in enumerate(freeze['owned_source_snapshot']):
  source=Path(row['record_ref']);dest=snapshots/f'{index:03d}{source.suffix}'
  with dest.open('xb') as stream:stream.write(source.read_bytes())
  refs.append({**pin(source),'snapshot':pin(dest)})
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',M1_OBSERVATION_PROOF=str(data),TASK05_PROOF_DIR=str(data),TASK04_PROOF_DIR=str(data),TASK03_PROOF_DIR=str(data),TASK02_PROOF_DIR=str(data/'f01'),TASK06_PROOF_DIR=str(data))
 if suite=='python':env['TASK06_NODE_PROOF_DIR']=str(C/f'full-{label}-all/data')
 plan=dict(schema_version='M1-TASK07-LOCAL-PLAN-0.1',kind=kind,command=fixed['command'],cwd=fixed['cwd'],environment={k:v for k,v in env.items() if k.startswith(('TASK','M1_OBSERVATION')) or k=='PYTHONDONTWRITEBYTECODE'},test_files=fixed['files'],planned_scenarios=[dict(name=n) for n in fixed['names']],expected_tests=len(fixed['names']),repetitions=1,automatic_retry=False,source_sha256={r['record_ref']:r['sha256'] for r in bindings},source_bindings=bindings,source_snapshot=refs,collector=pin(Path(__file__)),frozen_anchors=freeze['anchors'],local_check_contract=freeze['local_check_contract'],prelaunch_freeze=pin(C/f'FREEZE-{label}.json'))
 save(out/'plan.json',plan)
 with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:
  process=subprocess.run(fixed['command'],cwd=fixed['cwd'],env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
 raw=(out/'stdout.log').read_bytes()
 counts={k.decode():int(v) for k,v in re.findall(rb'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)\s*$',raw,re.M)} if suite=='all' else doc(data/'python-counts.json') if (data/'python-counts.json').exists() else None
 unchanged=all(pin(Path(ref['record_ref']))==ref for ref in bindings)
 helpers_unchanged=all(pin(Path(ref['record_ref']))==ref for ref in freeze['helpers'].values())
 guards=[pin(data/row['path']) for row in fixed['guards'] if (data/row['path']).is_file()]
 loader=doc(data/'python-loader-guard.json') if suite=='python' and (data/'python-loader-guard.json').exists() else None
 loader_ok=suite=='all' or loader==dict(scope='Same-process Python unit-test loader audit',forbidden_attempts=[],native_child_invocations=0,network_calls=0,credential_reads=0,automatic_retries=0)
 verified=bool(counts and counts.get('tests')==len(fixed['names']) and guard_verified(suite,data,guards) and loader_ok)
 result=dict(schema_version='M1-TASK07-LOCAL-CHECK-0.1',kind=kind,exit_code=process.returncode,counts=counts,source_unchanged=unchanged,helpers_unchanged=helpers_unchanged,plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),guards=guards,python_loader_guard=pin(data/'python-loader-guard.json') if loader else None,call_counts_verified=verified,actual_model_calls=0 if verified else None,actual_probe_calls=0 if verified else None,actual_auth_reads=0 if verified else None,automatic_retries=0,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
 save(out/'result.json',result)
 print(json.dumps({key:result[key] for key in ['kind','exit_code','counts','source_unchanged','helpers_unchanged','call_counts_verified']}))
if __name__=='__main__':run(sys.argv[1],sys.argv[2])

"""Run only explicitly listed local Node tests, retaining raw failed/green proofs."""
from pathlib import Path
import hashlib,json,re,subprocess,sys,os
from dependencies import closure,test_closure
here=Path(__file__).resolve().parent;r=here.parent
name=sys.argv[1]
assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',name)
dest=here/name;dest.mkdir()
red=len(sys.argv)>2 and sys.argv[2]=='red'
files=['tests/f01.test.mjs','tests/baseline.test.mjs','tests/conversations.test.mjs','tests/controller.test.mjs','tests/integration.test.mjs','tests/inspection.test.mjs','tests/environment.test.mjs','tests/c13-d01.test.mjs','tests/dependencies.test.mjs']
expected=64
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(name,value):
 with (dest/name).open('x',encoding='utf8') as f:json.dump(value,f,ensure_ascii=False,indent=2)
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':sha(b),'bytes':len(b)}
original=json.loads((here/'preservation-before.json').read_text('utf8'))['files']
original+=json.loads((here/'c13-source-preservation.json').read_text('utf8'))['files']
prior=json.loads((here/'prior-preservation.json').read_text('utf8'))
def prior_preserved():return all(Path(x['path']).stat().st_size==x['bytes'] and sha(Path(x['path']).read_bytes())==x['sha256'] for x in prior['files'])
def preserved():return all(Path(x['path']).stat().st_size==x['bytes'] and sha(Path(x['path']).read_bytes())==x['sha256'] for x in original)
assert preserved()
assert prior_preserved()
folders=['wholeflow-n05-meaning-proposal-v01','wholeflow-baseline-meaning-proposal-v04','wholeflow-baseline-workflow-proposal-v07',
 'wholeflow-f01-meaning-proposal-v03','wholeflow-f01-session-proposal-v04','wholeflow-conversation-proposal-v04',
 'wholeflow-controller-proposal-v10','wholeflow-environment-proposal-v08','wholeflow-report-proposal-v05']
bindings=[desc(p) for folder in folders for p in (r/folder).glob('*') if p.is_file()]
bindings += [desc(p) for p in (here/'tests').glob('*.mjs')]+[desc(Path(__file__)),desc(here/'dependencies.py'),desc(here/'prior-preservation.json')]
if not red:
 dependencies=closure(r);dump('runtime-dependencies.json',dependencies);bindings+=dependencies['files']
 test_dependencies=test_closure(r,[here/name for name in files]);dump('test-dependencies.json',test_dependencies);bindings+=test_dependencies['files']
 bindings += [{'record_ref':v['path'],'sha256':v['sha256'],'bytes':v['bytes']} for v in original]
bindings=list({x['record_ref']:x for x in bindings}.values())
plan={'tests':files,'expected_tests':expected,'repetitions':1,'automatic_retry':False,'source_bindings':bindings,
 'source_sha256':{x['record_ref']:x['sha256'] for x in bindings},'original_source_files':len(original),'actual_model_calls':0,
 'covered_roles':['conversation','controller','inspection','environment','reporter'],
 'role_note':'One executed local suite covers these changed boundaries; this is not eight independent runs or a live execution certificate.'}
dump('plan.json',plan)
cmd=['node','--test','--test-reporter=tap','--test-concurrency=1',*files]
result=subprocess.run(cmd,cwd=here,capture_output=True,env={**os.environ,'M1_LOCAL_PROOF_DIRECTORY':str(dest)})
for n,b in [('stdout.tap',result.stdout),('stderr.txt',result.stderr)]:
 with (dest/n).open('xb') as f:f.write(b)
text=result.stdout.decode('utf8',errors='replace')
keys=['tests','suites','pass','fail','cancelled','skipped','todo']
matches={k:re.findall(r'^# '+k+r' (\d+)\s*$',text,re.M) for k in keys}
complete=all(len(v)==1 for v in matches.values())
counts={k:int(v[0]) if len(v)==1 else None for k,v in matches.items()}
rows=re.findall(r'^(ok|not ok) (\d+) - ',text,re.M)
plan_rows=re.findall(r'^1\.\.(\d+)\s*$',text,re.M)
tap_ok=complete and counts['tests']==expected and counts['pass']==expected and all(counts[k]==0 for k in ['fail','cancelled','skipped','todo']) and len(rows)==expected and [int(i) for _,i in rows]==list(range(1,expected+1)) and all(kind=='ok' for kind,_ in rows) and plan_rows==[str(expected)]
prior_ok=prior_preserved()
unchanged=preserved() and prior_ok and all(desc(Path(x['record_ref']))==x for x in bindings)
status='passed' if result.returncode==0 and tap_ok and unchanged else 'failed'
summary={'status':status,'exit_code':result.returncode,'counts':counts,'expected_tests':expected,'complete_fixed_suite':tap_ok,
 'source_unchanged':unchanged,'original_source_files':len(original),'actual_model_calls':0,'simulation_only':True,
 'prior_preservation_status':'passed' if prior_ok else 'failed','prior_v01_files':prior['complete_v01_files'],'prior_production_files':prior['production_files'],
 'no_eight_role_live_proof_issued':True,'M1_complete':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,
 'artifacts':{n:desc(dest/n) for n in ['plan.json','stdout.tap','stderr.txt']}}
dump('summary.json',summary)
print(json.dumps({k:summary[k] for k in ['status','exit_code','counts','expected_tests','source_unchanged','actual_model_calls']}))
sys.exit(0 if status=='passed' else 1)

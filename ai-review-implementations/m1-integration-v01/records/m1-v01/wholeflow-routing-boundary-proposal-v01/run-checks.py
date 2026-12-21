"""Run only an explicit local test allowlist. Every invocation preserves its own logs."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
H=Path(__file__).resolve().parent
assert len(sys.argv)>=2 and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',sys.argv[1]),'Require a fresh proof name'
paths=sys.argv[2:] or ['tests/routing-contract.test.mjs','tests/routing-provider.test.mjs','tests/routing-adapters.test.mjs','tests/controller.test.mjs','tests/hold-evidence.test.mjs','tests/binding.test.mjs','tests/cleanup-evidence.test.mjs','tests/report-integrity.test.mjs']
assert len(set(paths))==len(paths)
for p in paths:
 assert p.startswith('tests/') and '..' not in Path(p).parts and p.endswith('.test.mjs'),p
root=H/'proof'/sys.argv[1];root.mkdir(parents=True,exist_ok=False)
def dump(name,v):
 with (root/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
missing=[p for p in paths if not (H/p).is_file()]
if missing:
 dump('summary.json',{'status':'failed','reason':'required_test_file_missing','missing':missing,'actual_model_calls':0});print('Missing required tests: '+', '.join(missing));sys.exit(1)
source=json.loads((H/'source-manifest.json').read_text('utf-8'))['files']
tests=[]
for p in paths:
 b=(H/p).read_bytes();tests.append({'path':p,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
dump('plan.json',{'files':paths,'test_sources':tests,'runtime_sources':source,'automatic_retry':False,'actual_model_calls':0})
env=os.environ.copy();env.update({'M1_OBSERVATION_PROOF':str(root),'M1_ROUTING_PROOF':str(root),'M1_WIRING_JOURNAL':str(root/'simulated-dispatches.jsonl')})
with (root/'stdout.tap').open('wb') as out,(root/'stderr.txt').open('wb') as err:
 result=subprocess.run(['node','--test','--test-reporter=tap','--test-concurrency=1',*paths],cwd=H,env=env,stdout=out,stderr=err)
text=(root/'stdout.tap').read_text('utf-8');counts={}
for k in ['tests','pass','fail','cancelled','skipped','todo']:
 matches=re.findall(r'^# '+k+r' (\d+)\s*$',text,re.M);counts[k]=int(matches[0]) if len(matches)==1 else None
unchanged=all(Path(r['record_ref']).is_file() and hashlib.sha256(Path(r['record_ref']).read_bytes()).hexdigest()==r['sha256'] for r in source)
ok=result.returncode==0 and counts['tests'] and counts['pass']==counts['tests'] and all(counts[k]==0 for k in ['fail','cancelled','skipped','todo']) and unchanged
summary={'status':'passed' if ok else 'failed','exit_code':result.returncode,'counts':counts,'source_unchanged':unchanged,'actual_model_calls':0,'simulated_execution_only':True,'automatic_retry':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
dump('summary.json',summary);print(json.dumps(summary));sys.exit(0 if ok else 1)

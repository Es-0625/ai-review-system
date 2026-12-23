"""Preserve one local check stage. Never invoke a model or overwrite a prior check."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,subprocess,sys,time
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-intermediate-diagnostic-v01'
assert len(sys.argv)==2 and sys.argv[1] in ['green-v02']
stage=sys.argv[1]
test=I/'tests/diagnostic-v02.test.mjs'
assert test.is_file() and (I/'tests/support-v02.mjs').is_file()
if stage=='green-v02':assert (I/'index-v02.mjs').is_file()
folder=H/'local-checks'/stage;folder.mkdir(parents=True,exist_ok=False)
fixtures=folder/'fixtures';fixtures.mkdir()
env=os.environ.copy();env['M1_DIAGNOSTIC_TEST_DIR']=str(fixtures)
env['M1_DIAGNOSTIC_LEGACY']='true' if stage=='red' else 'false'
argv=['node','--test']
if stage=='red':argv+=['--test-name-pattern=recorded D13']
argv+=[str(test)]
def put(name,value):
 with (folder/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
sources=[test,I/'tests/support-v02.mjs',I/'tests/legacy-view.mjs']+([I/'index-v02.mjs'] if stage=='green-v02' else [])
put('command.json',{'argv':argv,'sources':[{'path':str(p.relative_to(W)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],'new_model_calls':0})
start=datetime.now(timezone.utc).isoformat();clock=time.monotonic()
with (folder/'stdout.txt').open('xb') as out,(folder/'stderr.txt').open('xb') as err:
 result=subprocess.run(argv,cwd=W,env=env,stdout=out,stderr=err)
receipt={'stage':stage,'exit_code':result.returncode,'expected_exit_code':1 if stage=='red' else 0,'started_at':start,'duration_seconds':round(time.monotonic()-clock,3),'new_model_calls':0,'actual_evaluation_cases_added':0}
put('exit.json',receipt);print(json.dumps(receipt));sys.exit(0 if result.returncode==receipt['expected_exit_code'] else 1)

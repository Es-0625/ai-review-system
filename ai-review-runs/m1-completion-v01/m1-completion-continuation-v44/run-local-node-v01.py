"""Preserve exact commands, source snapshots, and raw outcomes in fresh output dirs."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,datetime
C=Path(__file__).resolve().parent
W=C.parent.parent.parent
baseline=json.loads((C/'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
P,N=Path(baseline['new_source_root']),Path(baseline['source_root'])
label,mode=sys.argv[1:3]
D=C/label
D.mkdir()
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def save(name,value):(D/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
sources=[]
for ref in baseline['current_sources']:
 relative=Path(ref['record_ref']).relative_to(N);source=P/relative;target=D/'source-snapshot'/relative
 target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
 sources.append({'source':pin(source),'snapshot':pin(target)})
save('source-before.json',sources)
guard=P.parent/'wholeflow-attribution-preflight-v01/tests/no-model.mjs'
harness=[]
for source in [C/name for name in ['run-local-node-v01.py','authorization-boundary.test.mjs','authorization-fixture-preload-v01.mjs','synthetic-proof-adapter-v01.mjs','production-proof-rejection.test.mjs']]+[guard]:
 target=D/'harness-snapshot'/source.name
 target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(source.read_bytes())
 harness.append({'source':pin(source),'snapshot':pin(target)})
save('harness-before.json',harness)
command=['node','--import',guard.as_uri()]
if mode=='connected':command+=['--import',(C/'authorization-fixture-preload-v01.mjs').as_uri()]
command+=['--test','--test-isolation=none','--test-reporter=tap']
if len(sys.argv)>3:command+=['--test-name-pattern='+sys.argv[3]]
if mode=='connected':command+=[str(C/'authorization-boundary.test.mjs')]
elif mode=='production-rejection':command+=[str(C/'production-proof-rejection.test.mjs')]
elif mode=='simulation-regressions':command += [str(P/'tests'/name) for name in ['runtime-inventory.test.mjs','fullflow.test.mjs']]
else:command += [str(P/'tests'/name) for name in ['control-restoration.test.mjs','source-closure.test.mjs','readiness.test.mjs']]
environment_overrides={key:str(D) for key in ['C44_PROOF_DIR','TASK06_PROOF_DIR','TASK04_PROOF_DIR','TASK05_PROOF_DIR','TASK03_PROOF_DIR','M1_OBSERVATION_PROOF']}
env=os.environ.copy();env.update(environment_overrides)
save('command.json',{'command':command,'cwd':str(W),'environment_overrides':environment_overrides,'scope':'Guarded local test process only','automatic_retries':0})
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
with (D/'stdout.tap').open('xb') as out,(D/'stderr.txt').open('xb') as err:
 result=subprocess.run(command,cwd=W,env=env,stdout=out,stderr=err)
unchanged=all(pin(Path(row['source']['record_ref']))==row['source'] for row in sources)
harness_unchanged=all(pin(Path(row['source']['record_ref']))==row['source'] for row in harness)
save('process-result.json',{'exit_code':result.returncode,'started_at':start,'finished_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_unchanged':unchanged,'harness_unchanged':harness_unchanged,'harness_before':pin(D/'harness-before.json'),'stdout':pin(D/'stdout.tap'),'stderr':pin(D/'stderr.txt'),'automatic_retries':0})
print(json.dumps({'directory':str(D),'exit_code':result.returncode,'source_unchanged':unchanged}))
raise SystemExit(result.returncode)

from pathlib import Path
import json,hashlib,os,re,subprocess,sys,time,shutil
H=Path(__file__).resolve().parent;W=H.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01'
assert len(sys.argv)==3 and re.fullmatch('[a-zA-Z0-9-]+',sys.argv[1]);name,suite=sys.argv[1:]
assert suite in ['preparation','integration','prepared'];expected={'preparation':20,'integration':3,'prepared':3}[suite]
D=H/'checks'/name;D.mkdir(parents=True,exist_ok=False)
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,x):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,indent=2);f.write('\n')
mf=B/'source-manifest.json';sources=json.loads(mf.read_text('utf-8'))['files'] if mf.exists() else [desc(p) for p in B.rglob('*') if p.is_file()]
for d in sources:
 p=Path(d['record_ref'])
 if p.is_relative_to(B):
  q=D/'sources'/p.relative_to(B);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
put(D/'plan.json',{'expected_tests':expected,'repetitions':1,'automatic_retry':False,'source_sha256':{d['record_ref']:d['sha256'] for d in sources},'source_bindings':sources})
env=dict(os.environ)
for key in ['ATTRIBUTION_PREFLIGHT_TEST_RUN','M1_OBSERVATION_PROOF','STAGE_EVALUATION_PROOF']:env[key]=str(D/'artifacts')
(D/'artifacts').mkdir()
cmd=['node','--test-reporter=tap','--import',(B/'tests/no-model.mjs').as_uri(),str(B/'tests'/(suite+'.test.mjs'))]
put(D/'command.json',{'argv':cmd,'cwd':str(W),'actual_model_calls_permitted':False,'auth_reads_permitted':False})
start=time.monotonic()
with (D/'stdout.tap').open('xb') as out,(D/'stderr.txt').open('xb') as err:r=subprocess.run(cmd,cwd=W,env=env,stdout=out,stderr=err)
t=(D/'stdout.tap').read_text('utf-8');counts={k:int(m[1]) if (m:=re.search(r'^# '+k+r' (\d+)\s*$',t,re.M)) else None for k in ['tests','pass','fail','cancelled','skipped','todo']}
unchanged=all(desc(Path(d['record_ref']))==d for d in sources);ok=r.returncode==0 and unchanged and counts=={'tests':expected,'pass':expected,'fail':0,'cancelled':0,'skipped':0,'todo':0}
x={'status':'passed' if ok else 'failed','exit_code':r.returncode,'counts':counts,'source_unchanged':unchanged,'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'elapsed_seconds':round(time.monotonic()-start,3),'artifacts':{n:desc(D/n) for n in ['plan.json','stdout.tap','stderr.txt']}}
put(D/'summary.json',x);print(json.dumps(x))
if not ok:print(t[-6000:]);print((D/'stderr.txt').read_text('utf-8'))
sys.exit(0 if ok else 1)

from pathlib import Path
import json,hashlib,os,re,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8');sys.stderr.reconfigure(encoding='utf-8')
H=Path(__file__).resolve().parent;W=H.parents[2];P=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-preflight-v01'
assert len(sys.argv)==3 and re.fullmatch('[a-z0-9-]+',sys.argv[1]) and sys.argv[2] in ['runtime','prepared']
name,suite=sys.argv[1:];folder=P/'proof'/name;folder.mkdir(parents=True);expected={'runtime':18,'prepared':10}[suite]
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=P/'source-manifest.json'
sources=json.loads(manifest.read_text(encoding='utf-8'))['files'] if manifest.exists() else [desc(p) for p in P.rglob('*') if p.is_file() and 'proof' not in p.relative_to(P).parts]
for d in sources:
 if str(P) in d['record_ref']:
  original=Path(d['record_ref']);target=folder/'sources'/original.relative_to(P);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(original.read_bytes())
plan={'stage':suite,'expected_tests':expected,'repetitions':1,'automatic_retry':False,'source_sha256':{d['record_ref']:d['sha256'] for d in sources},'source_bindings':sources,'frozen_complete_closure':manifest.exists(),'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0}
put(folder/'plan.json',plan)
env=os.environ.copy();env['M1_STAGE_PREFLIGHT_TEST_RUN']=str(folder)
cmd=['node','--test','--test-reporter=tap','--test-concurrency=1',str(P/'tests'/(suite+'.test.mjs'))]
put(folder/'command.json',{'argv':cmd,'cwd':str(W),'mode':'offline_no_probe'})
r=subprocess.run(cmd,cwd=W,env=env,capture_output=True,encoding='utf-8')
(folder/'stdout.tap').write_text(r.stdout,encoding='utf-8');(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8')
counts={}
for k in ['tests','pass','fail','cancelled','skipped','todo']:
 matches=re.findall(r'^# '+k+r' (\d+)\s*$',r.stdout,re.M);counts[k]=int(matches[0]) if len(matches)==1 else None
unchanged=all(desc(Path(d['record_ref']))==d for d in sources)
passed=r.returncode==0 and unchanged and counts=={'tests':expected,'pass':expected,'fail':0,'cancelled':0,'skipped':0,'todo':0} and not r.stderr
summary={'status':'passed' if passed else 'failed','exit_code':r.returncode,'counts':counts,'source_unchanged':unchanged,'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'frozen_complete_closure':manifest.exists(),'artifacts':{n:desc(folder/n) for n in ['plan.json','stdout.tap','stderr.txt']}}
put(folder/'summary.json',summary)
print(json.dumps({'run':name,**summary},ensure_ascii=False));print(r.stdout[-6000:]);print(r.stderr,file=sys.stderr);sys.exit(0 if passed else 1)

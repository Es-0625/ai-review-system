from pathlib import Path
import json,subprocess,sys,time,os,re,hashlib,shutil
H=Path(__file__).resolve().parent;W=H.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-integration-v01'
assert len(sys.argv)==3 and all(re.fullmatch('[a-zA-Z0-9-]+',x) for x in sys.argv[1:])
base,name=sys.argv[1:];assert json.loads((H/'checks'/base/'summary.json').read_text('utf-8'))['exit_code']==0
P=H/'checks'/name;P.mkdir(parents=True,exist_ok=False)
env=dict(os.environ);env['M1_OBSERVATION_PROOF']=str(P/'artifacts');env['INTEGRATION_BASE_PHASE']=base
command=['node','--test-reporter=tap','--import',(B/'tests/no-model.mjs').as_uri(),str(H/'supplement-v02.test.mjs')]
refs=[]
for p in [*B.rglob('*'),H/'supplement-v02.test.mjs']:
 if p.is_file():
  b=p.read_bytes();refs.append({'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
shutil.copyfile(H/'supplement-v02.test.mjs',P/'supplement-v02.test.mjs')
(P/'command.json').write_text(json.dumps({'argv':command,'base_phase':base,'sources':refs},indent=2)+'\n',encoding='utf-8')
start=time.monotonic()
with (P/'stdout.tap').open('wb') as out,(P/'stderr.txt').open('wb') as err:r=subprocess.run(command,cwd=W,env=env,stdout=out,stderr=err)
text=(P/'stdout.tap').read_text('utf-8');counts={k:int(m[1]) for k in ['tests','pass','fail','cancelled','skipped','todo'] if (m:=re.search(r'^# '+k+r' (\d+)\s*$',text,re.M))}
for d in refs:assert hashlib.sha256(Path(d['record_ref']).read_bytes()).hexdigest()==d['sha256'],d['record_ref']
summary={'phase':name,'base_phase':base,'exit_code':r.returncode,'counts':counts,'elapsed_seconds':round(time.monotonic()-start,3),
 'actual_model_calls':0,'actual_probe_calls':0,'sources_unchanged':True,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary))
if r.returncode:print(text[-10000:]);print((P/'stderr.txt').read_text('utf-8')[:2000])

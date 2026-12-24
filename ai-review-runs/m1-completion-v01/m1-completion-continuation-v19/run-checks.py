"""Run named local checks once, preserving exact tested sources and failures."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01'
assert len(sys.argv)==3 and re.fullmatch('[a-z0-9-]+',sys.argv[1])
stage,mode=sys.argv[1:];assert mode in ['red','contract','integration','all']
files={'red':['red.test.mjs'],'contract':['contract.test.mjs'],'integration':['integration.test.mjs'],'all':['contract.test.mjs','integration.test.mjs']}[mode]
for name in files:assert (I/'tests'/name).is_file()
folder=H/'local-checks'/stage;folder.mkdir(parents=True)
manifest=[]
for source in sorted(I.rglob('*')):
 if not source.is_file():continue
 relative=source.relative_to(I)
 if any(x in ['proof','node_modules'] for x in relative.parts):continue
 raw=source.read_bytes();dest=folder/'sources'/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 manifest.append({'path':relative.as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
cmd=['node','--test',*[str(I/'tests'/name) for name in files]]
environment=os.environ.copy();environment['F01_STAGE_PROOF_DIR']=str(folder/'proof')
for name,value in [('command.json',{'argv':cmd,'cwd':str(W),'actual_model_calls':0,'execution_mode':'local_replay'}),('sources.json',manifest)]:
 (folder/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
r=subprocess.run(cmd,cwd=W,env=environment,capture_output=True,encoding='utf-8')
(folder/'stdout.txt').write_text(r.stdout,encoding='utf-8');(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8')
(folder/'exit.json').write_text(json.dumps({'exit_code':r.returncode,'actual_model_calls':0})+'\n',encoding='utf-8')
print(r.stdout)
if r.stderr:print(r.stderr,file=sys.stderr)
sys.exit(r.returncode)

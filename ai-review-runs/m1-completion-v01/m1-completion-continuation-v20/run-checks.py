from pathlib import Path
import hashlib,json,os,re,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8');sys.stderr.reconfigure(encoding='utf-8')
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-n05-stage-wiring-v01'
assert len(sys.argv)==3 and re.fullmatch('[a-z0-9-]+',sys.argv[1])
stage,mode=sys.argv[1:];assert mode in ['red','all']
files=['red.test.mjs'] if mode=='red' else ['red.test.mjs','integration.test.mjs']
for n in files:assert (I/'tests'/n).is_file()
folder=H/'local-checks'/stage;folder.mkdir(parents=True)
manifest=[]
for p in sorted(I.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(I);b=p.read_bytes();dest=folder/'sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
 manifest.append({'path':rel.as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
cmd=['node','--test',*[str(I/'tests'/n) for n in files]]
env=os.environ.copy();env['F01_WIRING_PROOF_DIR']=str(folder/'proof')
for name,v in [('command.json',{'argv':cmd,'cwd':str(W),'actual_model_calls':0,'execution_mode':'simulation'}),('sources.json',manifest)]:
 (folder/name).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
r=subprocess.run(cmd,cwd=W,env=env,capture_output=True,encoding='utf-8')
for name,t in [('stdout.txt',r.stdout),('stderr.txt',r.stderr)]: (folder/name).write_text(t,encoding='utf-8')
(folder/'exit.json').write_text(json.dumps({'exit_code':r.returncode,'actual_model_calls':0})+'\n',encoding='utf-8')
print(r.stdout);print(r.stderr,file=sys.stderr);sys.exit(r.returncode)

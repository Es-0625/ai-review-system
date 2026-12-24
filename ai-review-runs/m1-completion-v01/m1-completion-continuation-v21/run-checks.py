from pathlib import Path
import hashlib,json,os,re,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8');sys.stderr.reconfigure(encoding='utf-8')
H=Path(__file__).resolve().parent;W=H.parents[2];E=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-evaluation-v01'
assert len(sys.argv)>=3 and re.fullmatch('[a-z0-9-]+',sys.argv[1])
stage=sys.argv[1];files=sys.argv[2:]
for n in files:assert re.fullmatch(r'[a-z0-9-]+\.test\.mjs',n) and (E/'tests'/n).is_file()
folder=H/'local-checks'/stage;folder.mkdir(parents=True)
inventory=[]
for p in sorted(E.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(E);raw=p.read_bytes();dest=folder/'sources'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 inventory.append({'path':rel.as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
env=os.environ.copy();env['M1_OBSERVATION_PROOF']=str(folder/'proof');env['M1_WIRING_JOURNAL']=str(folder/'calls.jsonl');env['STAGE_EVALUATION_PROOF']=str(folder/'proof')
cmd=['node','--test','--test-concurrency=1',*[str(E/'tests'/n) for n in files]]
for n,v in [('command.json',{'argv':cmd,'cwd':str(W),'execution_mode':'simulation','actual_model_calls':0}),('sources.json',inventory)]:
 (folder/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
r=subprocess.run(cmd,cwd=W,env=env,capture_output=True,encoding='utf-8')
for n,t in [('stdout.txt',r.stdout),('stderr.txt',r.stderr)]: (folder/n).write_text(t,encoding='utf-8')
(folder/'exit.json').write_text(json.dumps({'exit_code':r.returncode,'actual_model_calls':0})+'\n',encoding='utf-8')
print(r.stdout);print(r.stderr,file=sys.stderr);sys.exit(r.returncode)

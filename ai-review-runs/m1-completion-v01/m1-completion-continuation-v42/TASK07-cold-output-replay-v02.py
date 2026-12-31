"""Preserve one read-only adapter check over six prior raw output pairs."""
from pathlib import Path
import hashlib,json,subprocess,sys,os
C=Path(__file__).resolve().parent;W=C.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';N=B/'wholeflow-meaning-boundary-v01'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
out=C/'TASK07-saved-cold-output-v02';out.mkdir();snapshot=out/'sources';snapshot.mkdir()
source=[N/'runtime/final-proof.mjs',C/'TASK07-cold-output-replay-v02.mjs'];refs=[]
for i,p in enumerate(source):
 copy=snapshot/f'{i:03d}.mjs';copy.write_bytes(p.read_bytes());refs.append(dict(**pin(p),snapshot=pin(copy)))
command=['node','--import',(B/'wholeflow-attribution-preflight-v01/tests/no-model.mjs').as_uri(),str(C/'TASK07-cold-output-replay-v02.mjs')]
save(out/'command.json',dict(command=command,cwd=str(C),source_snapshot=refs,collector=pin(Path(__file__)),prior_raw_result=pin(C/'TASK07-cold-cli-final-002/result.json'),planned_rows=6,scope='One read-only typed adapter check, zero repeated cold processes'))
with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:result=subprocess.run(command,cwd=C,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
body=json.loads((out/'stdout.log').read_text(encoding='utf-8')) if result.returncode==0 else None
verified=bool(body and body['call_counts_verified'] and body['forbidden_attempts']==[] and len(body['checked'])==6)
save(out/'result.json',dict(exit_code=result.returncode,command=pin(out/'command.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),checked_rows=len(body['checked']) if body else None,prior_cold_processes_reexecuted=0,call_counts_verified=verified,actual_model_calls=0 if verified else None,actual_probe_calls=0 if verified else None,actual_auth_reads=0 if verified else None,source_unchanged=all(pin(Path(ref['record_ref']))=={k:ref[k] for k in ['record_ref','sha256','bytes']} for ref in refs),automatic_retries=0));print(json.dumps(dict(result=pin(out/'result.json'),exit_code=result.returncode,checked_rows=len(body['checked']) if body else None)))

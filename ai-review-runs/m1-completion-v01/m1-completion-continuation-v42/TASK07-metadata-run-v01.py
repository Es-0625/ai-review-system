"""Save an explicit development metadata refresh without executing product code."""
from pathlib import Path
import hashlib,json,subprocess,sys,os
C=Path(__file__).resolve().parent
N=C.parents[2]/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
label=sys.argv[1];assert label.replace('-','').isalnum();out=C/f'TASK07-metadata-{label}';out.mkdir()
script=C/'TASK07-metadata-v04.py';command=[sys.executable,'-X','utf8',str(script)]
save(out/'command.json',dict(command=command,cwd=str(C),script=pin(script),collector=pin(Path(__file__)),purpose='Refresh static metadata after an authorized local source correction'))
with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:result=subprocess.run(command,cwd=C,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
save(out/'result.json',dict(exit_code=result.returncode,command=pin(out/'command.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),automatic_retries=0));print(json.dumps(dict(result=pin(out/'result.json'),exit_code=result.returncode)))

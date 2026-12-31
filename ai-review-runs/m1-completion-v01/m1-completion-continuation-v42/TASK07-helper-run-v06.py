"""Exclusive saved command wrapper for local evidence assembly and inactive inspection."""
from pathlib import Path
import hashlib,json,subprocess,os,sys
C=Path(__file__).resolve().parent
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
label=sys.argv[1];assert label.replace('-','').isalnum();command=sys.argv[2:];assert command
out=C/f'TASK07-{label}';out.mkdir();freeze=doc(C/'TASK07-FREEZE-v06.json')
for ref in freeze['source_bindings']:assert pin(Path(ref['record_ref']))==ref
save(out/'command.json',dict(command=command,cwd=str(C),freeze=pin(C/'TASK07-FREEZE-v06.json'),collector=pin(Path(__file__))))
with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:result=subprocess.run(command,cwd=C,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
unchanged=all(pin(Path(ref['record_ref']))==ref for ref in freeze['source_bindings'])
save(out/'result.json',dict(exit_code=result.returncode,command=pin(out/'command.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),source_unchanged=unchanged,automatic_retries=0));print(json.dumps(dict(result=pin(out/'result.json'),exit_code=result.returncode,source_unchanged=unchanged)))

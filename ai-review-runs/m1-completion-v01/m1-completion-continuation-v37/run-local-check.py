"""Retain local command, complete stdout/stderr and return code; never retries."""
from pathlib import Path
import json,subprocess,sys
H=Path(__file__).resolve().parent;W=H.parents[2]
assert len(sys.argv)>3
tag=sys.argv[1];args=sys.argv[2:]
assert tag.replace('-','').isalnum()
logs=H/'checks';logs.mkdir(exist_ok=True)
record={'command':args,'working_directory':str(W),'automatic_retries':0}
with (logs/(tag+'-command.json')).open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
with (logs/(tag+'.stdout')).open('xb') as out,(logs/(tag+'.stderr')).open('xb') as err:
 p=subprocess.run(args,cwd=W,stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
record['exit_code']=p.returncode
with (logs/(tag+'-result.json')).open('x',encoding='utf-8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(json.dumps({'tag':tag,'exit_code':p.returncode,'logs_preserved':True}))
sys.exit(p.returncode)

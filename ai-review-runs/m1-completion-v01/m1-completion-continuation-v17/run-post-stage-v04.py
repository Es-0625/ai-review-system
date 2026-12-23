"""Run one closed-trial analysis step once and preserve its exit/stdout/stderr."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys,time
H=Path(__file__).resolve().parent;W=H.parents[2]
STEPS={
 'collect':['node',str(H/'collect-terminal-v02.mjs')],
 'meaning_index':[sys.executable,'-X','utf8',str(H/'collect-meaning-review-candidates-v01.py')],
 'compare':[sys.executable,'-X','utf8',str(H/'compare-coverage-v01.py')],
 'verify':[sys.executable,'-X','utf8',str(H/'verify-closed-analysis-v02.py')],
 'documents':[sys.executable,'-X','utf8',str(H/'write-terminal-documents-v04.py')],
}
assert len(sys.argv)==2 and sys.argv[1] in STEPS
stage=sys.argv[1];terminal=H/'routing-fixed156-v01/execute/exit.json'
assert terminal.is_file(),'The live evaluation must terminate before post-run analysis'
names=list(STEPS);i=names.index(stage)
if i:
 prior=json.loads((H/'post-run-v04'/names[i-1]/'exit.json').read_text(encoding='utf-8'))
 assert prior['exit_code']==0,'Prior analysis failed; preserve it and investigate without automatic retry'
folder=H/'post-run-v04'/stage;folder.mkdir(parents=True,exist_ok=False)
argv=STEPS[stage];source=Path(argv[-1]);raw=source.read_bytes()
def put(name,v):
 with (folder/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
put('command.json',{'argv':argv,'cwd':str(W),'source':{'path':str(source),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)},'automatic_retries':0,'new_model_calls_by_analysis':0})
start=datetime.now(timezone.utc).isoformat();clock=time.monotonic();error=None
with (folder/'stdout.txt').open('xb') as out,(folder/'stderr.txt').open('xb') as err:
 try:
  process=subprocess.Popen(argv,cwd=W,stdout=out,stderr=err)
  put('owned-process.json',{'pid':process.pid,'argv':argv,'started_at':start})
  code=process.wait()
 except Exception as exc:
  code=-1;error={'type':type(exc).__name__,'message':str(exc)}
record={'stage':stage,'exit_code':code,'started_at':start,'finished_at':datetime.now(timezone.utc).isoformat(),'duration_seconds':round(time.monotonic()-clock,3),'exception':error,'automatic_retries':0,'new_model_calls_by_analysis':0}
put('exit.json',record);print(json.dumps(record,ensure_ascii=False));sys.exit(0 if code==0 else 1)

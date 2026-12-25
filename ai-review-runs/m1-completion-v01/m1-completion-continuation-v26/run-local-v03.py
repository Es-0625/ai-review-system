from pathlib import Path
import json,subprocess,sys,time
H=Path(__file__).resolve().parent;W=H.parents[2]
B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-attribution-diagnostics-v01'
assert len(sys.argv)==2 and sys.argv[1].replace('-','').isalnum()
name=sys.argv[1];P=H/'checks'/name;P.mkdir(parents=True,exist_ok=False)
import os
env=dict(os.environ);env['M1_LOCAL_ARTIFACTS']=str(P/'artifacts')
command=['node','--test-reporter=tap','--import',(B/'tests/no-model.mjs').as_uri(),str(B/'tests/local.test.mjs')]
(P/'command.json').write_text(json.dumps({'argv':command,'cwd':str(W),'models':'forbidden','network':'forbidden'},indent=2)+'\n',encoding='utf-8')
import shutil
for file in B.rglob('*'):
 if file.is_file():
  target=P/'source-attempt'/file.relative_to(B);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,target)
started=time.monotonic()
with (P/'stdout.tap').open('wb') as out,(P/'stderr.txt').open('wb') as err:
 result=subprocess.run(command,cwd=W,env=env,stdout=out,stderr=err)
import re
text=(P/'stdout.tap').read_text(encoding='utf-8')
counts={k:int(re.search(r'^# '+k+r' (\d+)\s*$',text,re.M)[1]) for k in ['tests','pass','fail','cancelled','skipped'] if re.search(r'^# '+k+r' (\d+)\s*$',text,re.M)}
summary={'phase':name,'exit_code':result.returncode,'counts':counts,'elapsed_seconds':round(time.monotonic()-started,3),'actual_model_calls':0,'new_model_evaluation':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary))
if result.returncode:
 print(text[-7000:]);print((P/'stderr.txt').read_text(encoding='utf-8')[:2000])

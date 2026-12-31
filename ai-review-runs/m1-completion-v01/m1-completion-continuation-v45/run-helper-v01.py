"""Exclusive command receipts for documented collectors and strict local acceptance."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
C=Path(__file__).resolve().parent;W=C.parents[2]
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
label,stage=sys.argv[1:];assert len(label)==3 and label[0]=='r' and label[1:].isdigit()
freeze_file=C/f'FREEZE-{label}.json';freeze=json.loads(freeze_file.read_text(encoding='utf-8'))
for row in freeze['helpers'].values():assert pin(Path(row['record_ref']))==row
commands={'node':[sys.executable,'-X','utf8',str(C/'collect-local-v01.py'),label,'all'],'python':[sys.executable,'-X','utf8',str(C/'collect-local-v01.py'),label,'python'],'cold':[sys.executable,'-X','utf8',str(C/'collect-cold-v01.py'),label],'assemble':[sys.executable,'-X','utf8',str(C/'assemble-full-proof-v01.py'),label],'acceptance':freeze['commands']['acceptance']}
assert stage in commands
out=C/f'command-{label}-{stage}';out.mkdir();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
if stage=='acceptance':env['C45_GUARD_OUTPUT']=str(out/'no-model-guard.json')
plan=dict(command=commands[stage],cwd=str(W),environment={key:env[key] for key in ['PYTHONDONTWRITEBYTECODE','C45_GUARD_OUTPUT'] if key in env},prelaunch_freeze=pin(freeze_file),repetitions=1,automatic_retries=0)
save(out/'plan.json',plan)
with (out/'stdout.log').open('xb') as stdout,(out/'stderr.log').open('xb') as stderr:
 process=subprocess.run(commands[stage],cwd=W,env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
result=dict(exit_code=process.returncode,command_plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),helpers_unchanged=all(pin(Path(row['record_ref']))==row for row in freeze['helpers'].values()),automatic_retries=0)
save(out/'result.json',result);print(json.dumps(result))

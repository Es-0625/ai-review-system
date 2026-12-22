"""Run a fixed local allowlist once and preserve exact TAP, source freeze, and failures."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
H=Path(__file__).resolve().parent
assert len(sys.argv) in (3,4), 'run-checks.py <fresh-name> runtime|preparation [proof-summary]'
name,stage=sys.argv[1:3]
assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*',name)
assert stage in ('runtime','preparation')
target=H/'proof'/name;target.mkdir(parents=True,exist_ok=False)
def ref(path):
 b=Path(path).read_bytes();return {'record_ref':str(Path(path).resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def save(name,value):
 with (target/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write('\n')
test=H/'tests'/f'{stage}.test.mjs'
names=re.findall(r"^test\('([^']+)'",test.read_text('utf-8'),re.M)
assert len(names)==(37 if stage=='runtime' else 18)
frozen=(H/'source-manifest.json').exists()
sources=json.loads((H/'source-manifest.json').read_text('utf-8'))['files'] if frozen else [ref(test),ref(H/'tests/support.mjs'),ref(__file__)]
command=['node','--test','--test-reporter=tap','--test-concurrency=1',str(test)]
save('plan.json',{'schema_version':'M1-PREPARATION-LOCAL-CHECK-0.1','stage':stage,'command':command,'expected_tests':len(names),'fixed_test_names':names,'repetitions':1,'automatic_retry':False,'source_sha256':{f['record_ref']:f['sha256'] for f in sources},'source_bindings':sources,'frozen_complete_closure':frozen,'actual_model_calls':0})
env=os.environ.copy();env['M1_PREPARATION_TEST_RUN']=str(target)
if len(sys.argv)==4:env['M1_PREPARATION_PROOF_SUMMARY']=str(Path(sys.argv[3]).resolve())
with (target/'stdout.tap').open('xb') as out,(target/'stderr.txt').open('xb') as err:
 result=subprocess.run(command,cwd=H,env=env,stdout=out,stderr=err)
raw=(target/'stdout.tap').read_text('utf-8').replace('\r\n','\n');counts={}
for key in ['tests','pass','fail','cancelled','skipped','todo']:
 found=re.findall(r'^# '+key+r' (\d+)\s*$',raw,re.M);counts[key]=int(found[0]) if len(found)==1 else None
rows=re.findall(r'^(ok|not ok) (\d+) - (.+)$',raw,re.M)
expected=[('ok',str(i+1),n) for i,n in enumerate(names)]
unchanged=all(Path(f['record_ref']).is_file() and ref(f['record_ref'])==f for f in sources)
passed=result.returncode==0 and unchanged and rows==expected and counts=={'tests':len(names),'pass':len(names),'fail':0,'cancelled':0,'skipped':0,'todo':0} and re.findall(r'^1\.\.(\d+)\s*$',raw,re.M)==[str(len(names))]
summary={'status':'passed' if passed else 'failed','exit_code':result.returncode,'counts':counts,'source_unchanged':unchanged,'fixed_names_verified':rows==expected,'frozen_complete_closure':frozen,'artifacts':{n:ref(target/n) for n in ['plan.json','stdout.tap','stderr.txt']},'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'local_only':True,'automatic_retry':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False}
save('summary.json',summary)
print(json.dumps({k:summary[k] for k in ['status','exit_code','counts','source_unchanged','frozen_complete_closure','actual_model_calls']}))
sys.exit(0 if passed else 1)

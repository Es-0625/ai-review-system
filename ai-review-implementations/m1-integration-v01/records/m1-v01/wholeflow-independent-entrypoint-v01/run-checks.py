"""Capture a fixed local-only entrypoint suite. Never overwrite a proof directory."""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys
E=Path(__file__).resolve().parent;R=E.parent;W=E.parents[4]
tag=sys.argv[1];assert re.fullmatch(r'[a-z0-9-]+',tag)
d=E/'proof'/tag;d.mkdir(parents=True,exist_ok=False)
def ref(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(name,v):
 with (d/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
tests=['authorization.test.mjs','connection.test.mjs','execute.test.mjs','prepare.test.mjs','report.test.mjs','runtime-binding.test.mjs','scheduling.test.mjs']
files=[p for p in E.iterdir() if p.is_file() and p.suffix in ['.mjs','.py']]+[R/'prepare-independent-wholeflow-v01.mjs',R/'execute-independent-wholeflow-v01.mjs']
manifest=R/'wholeflow-independent-source-v01/manifest.json'
if manifest.exists():files += [Path(v['record_ref']) for v in json.loads(manifest.read_text(encoding='utf-8'))['files']]
files=list(dict.fromkeys(files));before=[ref(p) for p in files]
snapshots=d/'sources';snapshots.mkdir();snapshot_refs=[]
for i,p in enumerate(files):
 target=snapshots/(str(i).zfill(4)+'-'+p.name)
 with target.open('xb') as f:f.write(p.read_bytes())
 snapshot_refs.append({'original':before[i],'snapshot':ref(target)})
put('snapshots.json',snapshot_refs)
names=[]
for name in tests:
 s=(E/name).read_text(encoding='utf-8')
 names+=re.findall(r"^test\('([^']+)'",s,re.M)
# Dynamic three authorization cases are listed explicitly; no variable test discovery.
names+=['authorization rejects false '+k for k in ['actual_execution_authority','live_evaluation','environment_probe']]
cmd=['node','--experimental-vm-modules','--no-warnings','--test','--test-reporter=tap','--test-concurrency=1',*[str(E/t) for t in tests]]
put('plan.json',{'scope':'sealed_local_only','command':cmd,'fixed_test_files':tests,'expected_tests':len(names),'repetitions':1,'automatic_retry':False,'planned_scenarios':[{'name':n} for n in names],'source_sha256':{v['record_ref']:v['sha256'] for v in before},'source_bindings':before,'actual_model_calls':0})
env=os.environ.copy();env.pop('M1_DIAGNOSTIC_HELPER_VERSION',None);env['M1_ENTRYPOINT_SEALED_OUTPUT']=str(d)
with (d/'stdout.tap').open('xb') as out,(d/'stderr.txt').open('xb') as err:r=subprocess.run(cmd,cwd=W,env=env,stdout=out,stderr=err)
s=(d/'stdout.tap').read_text(encoding='utf-8');counts={}
for key in ['tests','suites','pass','fail','cancelled','skipped','todo']:
 matches=re.findall(r'^# '+key+r' (\d+)\s*$',s,re.M);counts[key]=int(matches[0]) if len(matches)==1 else None
unchanged=all(ref(Path(v['record_ref']))==v for v in before)
actual_names=re.findall(r'^(?:ok|not ok) \d+ - (.+)$',s,re.M)
names_match=sorted(actual_names)==sorted(names)
passed=r.returncode==0 and counts['tests']==len(names) and counts['pass']==len(names) and all(counts[k]==0 for k in ['fail','cancelled','skipped','todo']) and unchanged and names_match and (d/'stderr.txt').stat().st_size==0
v={'status':'passed' if passed else 'failed','exit_code':r.returncode,'counts':counts,'source_unchanged':unchanged,'scenario_names_match':names_match,'actual_model_calls':0,'actual_auth_reads':0,'actual_probe_calls':0,'actual_evaluation':'not_run','source_binding_is_not_statement_coverage':True,'artifacts':{n:ref(d/n) for n in ['plan.json','stdout.tap','stderr.txt']},'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
put('result.json',v);print(json.dumps(v));sys.exit(0 if passed else 1)

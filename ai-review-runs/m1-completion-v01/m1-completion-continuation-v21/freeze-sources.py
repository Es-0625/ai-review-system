from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';E=R/'wholeflow-stage-evaluation-v01'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def desc(p):
 p=p.resolve();b=p.read_bytes();return {'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
refs={}
def add(d):
 assert desc(Path(d['record_ref']))==d,d['record_ref'];refs[d['record_ref']]=d
for d in read(R/'wholeflow-routing-boundary-proposal-v01/source-manifest.json')['files']:add(d)
for name in ['wholeflow-f01-stage-contract-v01','wholeflow-f01-n05-stage-wiring-v01']:
 for p in (R/name).rglob('*'):
  if p.is_file() and 'tests' not in p.relative_to(R/name).parts and p.suffix in ['.mjs','.json','.txt']:add(desc(p))
for p in E.rglob('*'):
 if not p.is_file() or 'tests' in p.relative_to(E).parts:continue
 if p.name in ['source-manifest.json','runtime-dependencies.json','prepared-plan.json','preparation-record.json']:continue
 if p.suffix in ['.mjs','.json','.txt']:add(desc(p))
runtime=E/'wiring/runtime-dependencies.json';put(runtime,{'schema_version':'M1-WIRING-RUNTIME-DEPENDENCIES-0.1','files':list(refs.values())});add(desc(runtime))
manifest=E/'source-manifest.json';put(manifest,{'schema_version':'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1','files':list(refs.values())})
coordinates=read(R/'wholeflow-routing-boundary-preparation-v03/prepared-v01/coordinates.json');old=read(Path(coordinates['plan']['record_ref']));plan=dict(old)
plan.update(source_manifest=desc(manifest),preparation_only=True,execution_authority=False,f01_profile=read(R/'wholeflow-f01-n05-stage-wiring-v01/profile.json'),f01_output_schema=read(R/'wholeflow-f01-stage-contract-v01/schema/output.json'),n05_plan_directory=str(E/'n05/plan'),wiring=desc(E/'wiring/contract.json'),independent_failure_policy=desc(E/'controller/policy.json'),routing_hold_policy=desc(E/'controller/routing-hold-policy.json'))
assert plan['cases']==old['cases'] and plan['schedule']==old['schedule'] and len(plan['cases'])==26 and len(plan['schedule'])==156
put(E/'prepared-plan.json',plan)
put(E/'preparation-record.json',{'schema_version':'M1-STAGE-EVALUATION-PREPARATION-0.1','preparation_source':coordinates['plan'],'plan':desc(E/'prepared-plan.json'),'source_manifest':desc(manifest),'executable':False,'execution_authority':False,'environment_probe':False,'planned_cases':26,'planned_conversations':156,'baseline_preserved':True,'old_expectations_modified':False,'closed_trial_resume':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False})
print(json.dumps({'frozen_sources':len(refs),'cases':26,'schedule':156,'executable':False}))

from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;WORKSPACE=ROOT.parents[1]
SOURCE=WORKSPACE/'ai-review-implementations/2026-12-12-n05-track-v01';PHASE=SOURCE.parent/'2026-12-12-n05-phase-v01';IDENTITY=SOURCE.parent/'2026-12-12-n05-id-v01';SCOPE=SOURCE.parent/'2026-12-12-n05-scope-v01'
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
protected={}
def protect(p):
 b=ext(p).read_bytes();rel=p.relative_to(WORKSPACE).as_posix();protected[rel]={'path':rel,'sha256':sha(b),'bytes':len(b)};return b
lock=load(SOURCE/'records/track-v01/candidate-code-lock.json');assert lock['sha256']=='ce23e632c66923e96b932f7dcb30530d85ee3c640ab4e6a65ba8b5ec25b7508c'
for r in lock['files']:
 b=protect(SOURCE/'candidate'/r['path']);assert sha(b)==r['sha256'] and len(b)==r['bytes']
required=load(SOURCE/'records/track-v01/required-test-files.json')['paths'];found=sorted(p.relative_to(SOURCE).as_posix() for p in (SOURCE/'candidate/test').rglob('*.test.mjs'));assert sorted(required)==found and len(found)==123
old119=load(IDENTITY/'records/identity-v01/required-test-files.json')['paths'];old122=load(SCOPE/'records/scope-v01/required-test-files.json')['paths'];assert set(old119)<=set(old122)<=set(found)
rows=[{'path':p,'sha256':sha(protect(SOURCE/p)),'bytes':(SOURCE/p).stat().st_size} for p in found]
put(ROOT/'required-test-files-v01.json',{'status':'baseline_inventory_not_execution','baseline_candidate_sha256':lock['sha256'],'original_required_count':119,'previous_required_count':122,'current_required_count':123,'files':rows,'expected_future_test_case_count':None,'case_count_note':'Do not confuse file count with runtime case count. Future added cases/files must be declared and frozen before execution.'})
selection=load(PHASE/'records/phase-v01/fixed-selection.json');cases=[]
for c in selection['cases']:
 b=protect(SOURCE/c['file']);cases.append({'case_id':c['case_id'],'name':c['name'],'file':c['file'],'historical_timeout_ms':c['timeout_ms'],'historical_original_source_sha256':c['original_source_sha256'],'baseline_file_sha256':sha(b),'planned_native_timeout_ms':60000 if c['case_id']=='T01' else c['timeout_ms'],'planned_stage_limits_ms':{'preparation':30000,'verification':20000,'cleanup':5000} if c['case_id']=='T01' else None,'historical_outcomes':{'full':c['prior_full_status'],'serial':c['prior_serial_status']}})
put(ROOT/'fixed-ten-selection-v01.json',{'schema_version':'N05-T01-ACCEPTANCE-SELECTION-0.1','status':'planned_not_executed','baseline_candidate_sha256':lock['sha256'],'future_candidate_sha256':None,'cases':cases,'files':selection['files'],'file_concurrency':1,'expected_case_count':10,'automatic_retry':False,'full_suite':False,'actual_model_calls':0})
seedRel='records/scope-v01/copied-before.json';seedBytes=protect(SOURCE/seedRel);seeds=[r for r in json.loads(seedBytes)['files'] if r['path'].startswith('records/')];assert len(seeds)==4723
mutable={'records/copy-completion.json','records/preparation-dependencies.json'};seedRows=[];mismatch=[]
for r in seeds:
 b=protect(SOURCE/r['path']);current=sha(b)
 if current!=r['sha256']:mismatch.append(r['path'])
 seedRows.append({'path':r['path'],'sha256':current,'bytes':len(b),'historical_seed_sha256':r['sha256'],'target_rebinding_allowed':r['path'] in mutable})
assert set(mismatch)==mutable
put(HERE/'seed-inventory-private.json',{'manifest':seedRel,'manifest_sha256':sha(seedBytes),'seed_count':4723,'files':seedRows,'only_rebinding_exceptions':sorted(mutable)})
for p in (SOURCE/'plan-v08').rglob('*'):
 if p.is_file():protect(p)
for p in (IDENTITY/'records/identity-v01/full-01-d29f1277').iterdir():
 if p.is_file():protect(p)
for p in (PHASE/'records/phase-v01/fixed-run-v01').rglob('*'):
 if p.is_file():protect(p)
for row in load(SOURCE/'records/track-v01/new-run-preservation-manifest.json')['files']:protect(SOURCE/row['path'])
for folder in [SOURCE/'records/track-v01/before-tests',SCOPE/'records/scope-v01/cancel-run-01',SCOPE/'records/scope-v01/t02-run-01']:
 for p in folder.rglob('*'):
  if p.is_file():protect(p)
for p in [SOURCE/'next-scope-track-v01.md',SOURCE/'results-and-remaining-track-v01.md',SOURCE/'track-evidence-summary-v01.json',SOURCE/'records/track-v01/required-test-files.json',SOURCE/'records/track-v01/candidate-code-lock.json',SOURCE/'records/track-v01/fixture-input-repair.json',SOURCE/'records/track-v01/preservation-check.json',PHASE/'records/phase-v01/fixed-selection.json',PHASE/'records/phase-v01/phase-comparison.md',PHASE/'records/phase-v01/measurement-analysis.json',IDENTITY/'records/identity-v01/required-test-files.json',SCOPE/'records/scope-v01/required-test-files.json']:
 protect(p)
put(HERE/'protected-inputs-before.json',{'scope':'selected_source_candidate_seed_dependencies_and_historical_failure_records_not_whole_workspace','files':list(protected.values())})
summary={'status':'read_only_inputs_frozen','baseline_candidate_sha256':lock['sha256'],'candidate_files_checked':len(lock['files']),'required_files':123,'fixed_cases':10,'seed_manifest_sha256':sha(seedBytes),'seed_files':4723,'seed_target_rebinding_exceptions':sorted(mutable),'protected_files':len(protected),'protected_bytes':sum(r['bytes'] for r in protected.values()),'runtime_observed':'v24.18.0','tests_executed':0,'actual_model_calls':0,'actual_environment_or_transport_probes':0,'product_or_test_source_modified':False};put(ROOT/'input-evidence-v01.json',summary);print(json.dumps(summary))

from pathlib import Path
import json,hashlib,sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WS=ROOT.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def lines(p):return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x]
run=HERE/'local-run-01';collected=load(run/'collected.json');summary=load(run/'summary.json');audit=load(HERE/'application-audit.json');preservation=load(HERE/'original-preservation-after.json')
assert summary['status']=='passed' and summary['functional']['status']=='passed' and summary['safety']['status']=='settled'
assert summary['performance']['status']=='not_assessed' and summary['counts']['test_count']==summary['counts']['passed']==71
assert preservation['status']=='passed' and not preservation['changes']
groups={Path(r['file']).name:r['counts'] for r in collected['files']}
assert {k:v['passed'] for k,v in groups.items()}=={'test-selection.test.mjs':16,'collector-boundaries-v01.test.mjs':29,'nested-observer.test.mjs':26}
selections=[]
for row in collected['nested_observations']:
 intent=load(run/(row['id']+'-intent.json'));copy=Path(intent['execution_root'])
 matches=[load(p) for p in (copy/'records/test-runs').glob('*.json') if load(p).get('nested_observation',{}).get('id')==row['id']]
 assert len(matches)==1
 record=matches[0];selection=load(Path(record['selection_check']));requested=selection['requested']
 kind='automatic_discovery' if not requested else 'two_unicode_space_files' if len(requested)==2 else 'absolute_file' if Path(requested[0]).is_absolute() else 'relative_file'
 assert row['status']=='passed' and row['job_checked'] and record['nested_observation']['status']=='passed'
 assert selection['paths']==row['files'] and record['passed']==record['test_count']==row['counts']['passed']
 ctx=lines(run/('context-'+str(row['pid'])+'-0.jsonl'))
 assert ctx[0]['event']=='context_start' and ctx[-1]['event']=='context_exit'
 assert '--test-reporter=spec' in record['command'] and any(x.startswith('--test-reporter=file:') for x in record['command'])
 selections.append({'kind':kind,'target_pid':row['pid'],'owner_pid':row['owner_pid'],'child_pids':[h['pid'] for h in row['child_hosts']],'test_count':record['test_count'],'passed':record['passed'],'selection_preserved':True,'parent_context_start_and_exit':True,'collector_status':row['status'],'job_checked':row['job_checked'],'full_fixture':record['full_suite'],'product_full_suite_proof':False})
assert len(selections)==4 and len({r['kind'] for r in selections})==4
batch_dirs=list((ROOT/'records/nested-observer-cases').iterdir());assert len(batch_dirs)==1;batch=batch_dirs[0]
positive=load(batch/'normal/collected.json');assert positive['status']=='passed' and len(positive['nested_observations'])==2
body_order=[]
for row in positive['nested_observations']:
 order=load(batch/'normal'/(row['id']+'-body-order.json'));result=load(batch/'normal'/(row['id']+'-result.json'));intent=load(batch/'normal'/(row['id']+'-intent.json'))
 assert order['parent_pid']==row['pid'] and order['ready_before_body'] and order['observer_start_before_body']
 body_order.append({'pid':row['pid'],'file_concurrency':4 if '--test-concurrency=4' in result['command'] else 'node_default','observer_and_ready_before_actual_body':True,'nested_status':row['status'],'job_checked':row['job_checked']})
negative=[]
for name,code,status in [('actual-load-failure','NESTED_PROCESS_FAILURE','failed'),('actual-unobserved','NODE_DESCENDANT_CONTEXT_MISSING','unavailable')]:
 r=load(batch/name/'collected.json');assert r['status']==status and r['accepted'] is False and any(e['code']==code for e in r['errors']) and r['job']['quiescent']
 negative.append({'case':name,'collector_status':r['status'],'accepted':r['accepted'],'required_error_present':code,'quiescent':r['job']['quiescent'],'native_outer_passed':r['counts']['passed'],'interpretation':'authored failing operation preserved; enclosing rejection assertion passed'})
assert not (batch/'inputs/must-not-start.marker').exists()
mutations=[]
for p in sorted(batch.glob('*/boundary-result.json')):
 r=load(p);assert r['accepted'] is False;mutations.append({'case':p.parent.name,'status':r['status'],'errors':sorted({e['code'] for e in r['errors']})})
assert len(mutations)==16
raw_checked=0
for directory in [run,batch/'normal',batch/'actual-load-failure',batch/'actual-unobserved']:
 r=load(directory/'collected.json')
 for row in r['raw']:
  b=(directory/row['path']).read_bytes();assert sha(b)==row['sha256'] and len(b)==row['bytes'];raw_checked+=1
for row in load(HERE/'entry-lock.json')['files']:
 b=(ROOT/row['path']).read_bytes();assert sha(b)==row['sha256'] and len(b)==row['bytes']
previous=load(ROOT.parent/'n05-observer-repro-v02/observer-evidence-summary-v02.json')
assert previous['corrected_diagnostic']['collector_passed']==2 and previous['corrected_diagnostic']['collector_unavailable']==7 and previous['R3_B']=='undetermined'
result={'schema_version':'N05-OBSERVER-CONNECTION-EVIDENCE-0.1','status':'passed','scope':'single scoped local run; not full product or model acceptance','counts':summary['counts'],'groups':groups,'execution_status':summary['status'],'functional':summary['functional'],'performance':summary['performance'],'safety':summary['safety'],'process_observations':summary['job_process_observations'],'delegated_owned_jobs':len(collected['delegations']),'selection_paths':sorted(selections,key=lambda r:r['kind']),'early_observation':body_order,'real_negative_controls':negative,'mutated_evidence_cases':mutations,'raw_descriptors_rechecked':raw_checked,'application_audit':audit,'candidate_sha256':summary['candidate_sha256'],'candidate_sha256_after':summary['candidate_sha256_after'],'historical_bundle_sha256':summary['historical_bundle_sha256'],'original_preservation':preservation,'per_plan_repetitions':1,'automatic_retries':0,'full_suite_starts':0,'full_proof_issued':False,'actual_model_calls':0,'actual_model_environment_or_transport_probes':0,'original_failures_reclassified':False,'R3_B':'undetermined','approval_scope':'DEC01-DEC03 only; unchanged','approval_expanded':False,'user_final':'not_run','M1_complete':False}
with (ROOT/'observer-connection-evidence-v01.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
check={'status':'passed','counts':summary['counts'],'original_four_paths_observed':len(selections),'actual_early_observation_checks':len(body_order),'actual_rejected_control_operations':len(negative),'mutated_evidence_rejected':len(mutations),'raw_descriptors_rechecked':raw_checked,'original_files_unchanged':preservation['files'],'original_bytes_unchanged':preservation['bytes'],'actual_model_calls':0,'R3_B':'undetermined','approval_expanded':False,'M1_complete':False}
with (HERE/'postcheck.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(check,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(check))

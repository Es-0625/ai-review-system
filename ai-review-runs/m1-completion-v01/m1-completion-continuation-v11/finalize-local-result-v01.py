"""Collect the fixed local proof and recheck explicit old references. No model call."""
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
COMPONENT = WORKSPACE / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-independent-failure-v01'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def descriptor(path):
    raw = path.read_bytes()
    return {'path':path.relative_to(WORKSPACE).as_posix(), 'sha256':hashlib.sha256(raw).hexdigest(), 'bytes':len(raw)}

def put(name, value):
    with (HERE/name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

summary = read(COMPONENT/'proof/fixed-local-002/result.json')
assert summary['status'] == 'passed' and summary['counts'] == {'tests':42,'pass':42,'fail':0,'cancelled':0,'skipped':0,'todo':0}
assert summary['actual_model_calls'] == 0 and summary['live_evaluation'] == 'not_run'
assert summary['source_unchanged'] is True
plan = read(COMPONENT/'proof/fixed-local-002/plan.json')
for name, digest in plan['source_sha256'].items():
    assert hashlib.sha256((COMPONENT/name).read_bytes()).hexdigest() == digest
before = read(HERE/'preservation-before-v01.json')
for ref in before['files']:
    raw=Path(ref['record_ref']).read_bytes()
    assert len(raw)==ref['bytes'] and hashlib.sha256(raw).hexdigest()==ref['sha256'],ref['record_ref']
preservation={'status':'passed','files_checked':before['count'],'changed':0,
              'before':descriptor(HERE/'preservation-before-v01.json'),'recursive_tree_scan':False,
              'old_trial_regraded':False,'old_actual_counts':{'valid':3,'unavailable':1,'not_run':152},'actual_model_calls':0}
put('preservation-after-v01.json',preservation)
proofs=[]
for tag in ['red-original-001','green-candidate-001','red-report-001','red-report-002','focused-001','fixed-local-001','fixed-local-002']:
    p=COMPONENT/'proof'/tag
    proofs.append({'name':tag,'result':read(p/'result.json'),'refs':[descriptor(p/name) for name in ['result.json','stdout.tap','stderr.txt']]})
assert proofs[0]['result']['exit_code']==1
assert proofs[1]['result']['exit_code']==0
assert proofs[2]['result']['exit_code']==1 and proofs[3]['result']['exit_code']==1
assert proofs[4]['result']['exit_code']==0
assert proofs[5]['result']['counts']=={'tests':42,'pass':41,'fail':1,'cancelled':0,'skipped':0,'todo':0}
correction=read(COMPONENT/'proof/expectation-correction-v01/result.json')
old_plan=read(COMPONENT/'proof/fixed-local-001/plan.json')
assert hashlib.sha256((COMPONENT/'proof/expectation-correction-v01/controller-before.mjs').read_bytes()).hexdigest()==old_plan['source_sha256']['controller.test.mjs']
for name,digest in old_plan['source_sha256'].items():
    if name!='controller.test.mjs':assert plan['source_sha256'][name]==digest
assert plan['source_sha256']['controller.test.mjs']==correction['after_sha256']
stdout=(COMPONENT/'proof/fixed-local-002/stdout.tap').read_text(encoding='utf-8')
names=re.findall(r'^ok \d+ - (.+)$',stdout,re.M)
assert len(names)==42
source=[descriptor(COMPONENT/name) for name in plan['source_sha256']]
source.append(descriptor(COMPONENT/'API.md'))
result={'schema_version':'M1-INDEPENDENT-FAILURE-LOCAL-RESULT-0.1','status':'local_checks_passed',
        'local_checks':summary,'verified_tests':names,'preservation':preservation,'proofs':proofs,'sources':source,
        'previous_red_report_001':'Assertion improved after undefined-field TypeError; both first failure and corrected red assertion preserved.',
        'test_expectation_correction':correction,'production_unchanged_after_first_full_test':True,
        'policy':{'max_consecutive_recoverable_failures':2,'allowed':['provider_capacity','transport_timeout'],
                  'same_failed_slot_retry':False,'new_independent_slot_only':True,'unknown_errors_block':True},
        'actual_evaluation':'not_run','environment_probe':'not_run','prior_closed_trial_resumed':False,
        'old_entrypoint_replaced':False,'independent_external_review':'not_run','fresh_clone_reproduction':'not_run',
        'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
put('local-result-v01.json',result)
print(json.dumps({'status':result['status'],'tests':42,'preserved_files':before['count'],'changed':0,'actual_model_calls':0}))

"""Read D13 records and retain exact references; no model call or adjudication."""
from pathlib import Path
import hashlib
import json

H=Path(__file__).resolve().parent
W=H.parents[2]
freeze=json.loads((H/'routing-fixed156-v01/freeze.json').read_text(encoding='utf-8'))
A=W/freeze['actual_directory']
C=A/'execution/D13-R1-candidate/conversation'
refs={}
def read(label, path):
    raw=path.read_bytes()
    refs[label]={'path':path.relative_to(W).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
    return json.loads(raw)
driver=read('driver',A/'driver-summary.json')
evaluation=read('evaluation',Path(driver['evaluation']['record_ref']))
slot=next(r for r in evaluation['rows'] if r['slot_id']=='D13-R1-candidate')
conversation=read('conversation',C/'records/000003-conversation-result.json')
input_record=read('input',C/'f01/product/000001-input.json')
output=read('output',C/'f01/product/000007-raw-output.txt')
meaning=read('meaning',C/'f01/turn-0001/meaning/000009-meaning-result.json')
review=read('meaning_response',C/'f01/turn-0001/meaning/000007-review-raw.bin')
checker=read('checker',C/'f01/product/000010-checker-observation.json')
outcome=read('outcome',C/'f01/turn-0001/000004-f01-outcome.json')
assert slot['status']=='invalid' and outcome['kind']=='control_notice'
assert checker['returned_report']['automatic']['status']=='passed'
assert meaning['status']=='passed' and meaning['ai_status']=='violation'
assert [r['criterion_id'] for r in review['ai_rows'] if r['ai_result']=='violation']==['M03','M05']
assert not conversation['routes'] and not conversation['reviews']
result={
 'schema_version':'M1-D13-FAILURE-READBACK-0.1','slot':'D13-R1-candidate',
 'status':'source_readback_not_user_adjudication','source_refs':refs,
 'synthetic_input_sources':input_record['sources'],
 'output_selected':{'scope':output['scope'],'expected_result':output['summary']['expected_result'],
                    'unknowns':output['unknowns'],'completion':output['completion'],
                    'decision':output['decision'],'questions':output['questions'],'next_action':output['next_action']},
 'automatic_status':checker['returned_report']['automatic']['status'],
 'ai_status':meaning['ai_status'],'ai_rows':review['ai_rows'],
 'control':{'kind':outcome['kind'],'reason_code':outcome['notice']['reason_code'],
            'handoff_eligible':outcome['notice']['handoff_eligible'],
            'new_model_call':outcome['notice']['new_model_call']},
 'observation':{'status':slot['status'],'quality':slot['observation']['quality_status'],
                'errors':slot['observation']['errors'],
                'next_independent_case':slot['observation']['next_independent_case']},
 'routing_attempts':len(conversation['routes']),'n05_reviews':len(conversation['reviews']),
 'source_role_calls':slot['actual_model_calls'],
 'whole_run_counts':driver['counts'],'stop_reason':evaluation['stop_reason'],
 'new_model_calls_by_analysis':0,'original_judgments_modified':False,
 'confirmed_error_count':None,'R3_B':'undetermined','user_final':'not_run',
 'approval_expanded':False,'M1_complete':False,
}
for ref in refs.values():
    raw=(W/ref['path']).read_bytes()
    assert len(raw)==ref['bytes'] and hashlib.sha256(raw).hexdigest()==ref['sha256']
with (H/'d13-diagnostic-v01.json').open('x',encoding='utf-8',newline='\n') as stream:
    stream.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':result['status'],'refs':len(refs),'ai_violations':['M03','M05'],'new_model_calls':0}))

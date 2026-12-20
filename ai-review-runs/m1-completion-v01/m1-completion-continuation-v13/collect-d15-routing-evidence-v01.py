"""Read original D15 routing and stopping evidence once; never regrade or rerun."""
from pathlib import Path
import hashlib
import json

H=Path(__file__).resolve().parent
W=H.parents[2]
sources={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ref(p):
    p=p.resolve();raw=p.read_bytes()
    d={'path':p.relative_to(W).as_posix(),'sha256':sha(raw),'bytes':len(raw)}
    sources[p]=d
    return d
def read(p):ref(p);return json.loads(p.read_bytes())
def bound(d):
    p=Path(d['record_ref']);v=ref(p)
    assert v['sha256']==d['sha256'] and v['bytes']==d['bytes']
    return json.loads(p.read_bytes())
r=read(H/'terminal-result-v01.json')
assert r['status']=='closed_incomplete' and r['recorded_counts']=={'valid':29,'invalid':1,'unavailable':0,'not_run':126}
f=read(H/'independent-fixed156-v01/freeze.json')
A=W/f['actual_directory']
driver=read(A/'driver-summary.json')
evaluation=bound(driver['evaluation'])
cases={}
for arm in ['candidate','baseline']:
    slot='D15-R1-'+arm
    row=next(x for x in evaluation['rows'] if x['slot_id']==slot)
    conversation=bound(row['conversation'])
    assert len(conversation['routes'])==1
    routing=bound(conversation['routes'][0])
    request=bound(routing['request_ref'])
    response=bound(routing['raw_ref'])
    validation=bound(routing['validation_ref'])
    assert response['request_sha256']==request['request_sha256']
    for key in ['status','semantic_status','can_connect','delivery','routing_response']:assert routing[key]==validation[key]
    turns=[]
    for turn in conversation['turns']:
        out=bound(turn['outcome_ref'])
        output_ref=out['raw_output_ref'] if arm=='baseline' else out['artifacts']['output']
        output=bound(output_ref)
        turns.append({'checkpoints':turn.get('checkpoint_ids'),
            'model_status':output.get('status'),'model_decision':output.get('decision'),
            'ai_meaning_status':out.get('semantic_review',{}).get('ai_status') if arm=='baseline' else out.get('report',{}).get('review_status',{}).get('ai',{}).get('status'),
            'raw_output':ref(Path(output_ref['record_ref']))})
    assert all(q['text']==a['question_quote'] for q,a in zip(request['request']['turn']['questions'],response['assignments']))
    cases[arm]={'slot':slot,'original_evaluation_status':row['status'],'original_observation_status':row['observation']['observation_status'],
        'original_observation_errors':row['observation']['errors'],'original_next_independent_case':row['observation']['next_independent_case'],
        'conversation_status':conversation['status'],'conversation_terminal_reason':conversation['terminal_reason'],
        'supplied_answer_ids':conversation['supplied_answer_ids'],'final_review':conversation['final_review'],
        'review_checkpoints':[x['checkpoint_ids'] for x in conversation['reviews']],
        'routing_status':routing['status'],'routing_semantic_status':routing['semantic_status'],'can_connect':routing['can_connect'],
        'routing_delivery':routing['delivery'],'questions':request['request']['turn']['questions'],
        'already_available_sources':request['request']['already_available_sources'],'eligible_answers':request['request']['eligible_answers'],
        'original_assignments':response['assignments'],'turns':turns,
        'conversation_ref':ref(Path(row['conversation']['record_ref'])),
        'routing_ref':ref(Path(conversation['routes'][0]['record_ref'])),
        'routing_request_ref':ref(Path(routing['request_ref']['record_ref'])),
        'routing_response_ref':ref(Path(routing['raw_ref']['record_ref'])),
        'routing_validation_ref':ref(Path(routing['validation_ref']['record_ref']))}
assert cases['candidate']['eligible_answers']==cases['baseline']['eligible_answers']
assert cases['candidate']['supplied_answer_ids']==['A01'] and cases['baseline']['supplied_answer_ids']==[]
assert cases['candidate']['can_connect'] is True and cases['baseline']['can_connect'] is False
code=[]
for name,needles in [
    ('wholeflow-observation-quality-v04/conversation-integrity.mjs',["['completed','on_hold','out_of_scope'].includes(state)"]),
    ('wholeflow-independent-failure-v01/runner.mjs',['invalid_routing','prior_slot_']),
]:
    p=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'/name
    d=ref(p);lines=p.read_text(encoding='utf-8').splitlines()
    for n,line in enumerate(lines,1):
        if any(x in line for x in needles):code.append({'source':d,'line':n,'text':line})
assert code
next_slot=evaluation['rows'][30]
assert next_slot['slot_id']=='D16-R1-baseline' and next_slot['status']=='not_run'
assert not (A/'execution'/next_slot['slot_id']/'transports').exists()
result={'schema_version':'M1-D15-ROUTING-EVIDENCE-0.1','status':'original_evidence_indexed',
    'synthetic_case':True,'same_fixed_answer':True,'cases':cases,'code_locations':code,
    'schedule_stop_reason':evaluation['stop_reason'],'next_slot':next_slot['slot_id'],'next_slot_status':next_slot['status'],
    'next_slot_transport_directory_exists':False,'report_validation_status':driver['report_validation']['status'],
    'actual_model_calls':r['actual_model_calls'],'failed_transport_attempts':r['failed_transport_attempts'],
    'new_model_calls':0,'new_meaning_adjudication':False,'routing_difference_is_not_automatically_a_model_error':True,
    'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'source_refs':list(sources.values())}
for p,d in sources.items():
    raw=p.read_bytes();assert sha(raw)==d['sha256'] and len(raw)==d['bytes']
with (H/'d15-routing-evidence-v01.json').open('x',encoding='utf-8',newline='\n') as s:json.dump(result,s,ensure_ascii=False,indent=2);s.write('\n')
print(json.dumps({'candidate':{k:cases['candidate'][k] for k in ['original_evaluation_status','conversation_status','routing_status','routing_semantic_status','can_connect']},'baseline':{k:cases['baseline'][k] for k in ['original_evaluation_status','conversation_status','routing_status','routing_semantic_status','can_connect']},'source_files':len(sources),'next_slot':next_slot['slot_id'],'next_slot_status':next_slot['status'],'new_model_calls':0}))

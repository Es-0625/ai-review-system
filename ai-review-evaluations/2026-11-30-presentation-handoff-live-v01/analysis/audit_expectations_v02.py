from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
summary=read(ROOT/'execution/batch-summary.json')
cases={c['case_id']:c for c in read(ROOT/'data/multiturn-plan.json')['cases']}
checks=[];points=[];semantic_only=[]
for slot in summary['results']:
    prior_state=None
    for e in slot['events']:
        planned=next(p for p in cases[slot['case_id']]['events'] if p['event_number']==e['event_number'])
        if not e.get('observed'):
            points.append({'slot_id':slot['slot_id'],'event':e['event_number'],'status':'not_run'});continue
        d=read(e['result_ref']);state=d['state'];report=d.get('modelReport') or d.get('report') or {}
        if e['kind']=='model_checkpoint':
            o=read(e['output_ref']);cs={c['id']:c['result'] for c in o['completion']}
            actual={'scope':o['scope']['status'],'C03':cs['F01-C03'],'C04':cs['F01-C04'],
                'decision':o['decision']['status'],'reason_code':o['decision']['reason_code'],
                'effective_status':state['effective_status'],'handoff_eligible':report['handoff']['eligible'],
                'actual_downstream_execution':summary['actual_downstream_executions']>0,
                'questions_present':bool(o['questions']),'all_completion_met':len(cs)==6 and all(v=='met' for v in cs.values()),
                'next_action':o['next_action']['type']}
        else:
            n=d['notice'];transport_dir=ROOT/'execution/slots'/slot['slot_id']/f"transport-T{e['event_number']:03}"
            actual={'reason_code':n['reason_code'],'workflow_state':n['workflow_state'],
                'new_model_calls':int(transport_dir.exists()),
                'new_deliveries':len(state['delivery_records'])-len(prior_state['delivery_records']),
                'revision_delta':state['revision']-prior_state['revision'],'handoff_eligible':n['handoff_eligible']}
            checks.append({'slot_id':slot['slot_id'],'event':e['event_number'],'key':'notice_new_model_call','expected':False,'actual':n['new_model_call'],'passed':n['new_model_call'] is False})
        for key,value in planned['expected'].items():
            if key=='question_topic':
                review=read(e['review_response_ref'])
                rows=[r for r in review['ai_rows'] if 'QUESTION-TOPIC' in r['expected_item_ids']]
                semantic_only.append({'slot_id':slot['slot_id'],'event':e['event_number'],'key':key,'expected':value,
                    'automatic_status':'not_applicable','review_response_ref':e['review_response_ref'],
                    'recorded_ai_rows':rows,'user_final_status':'not_run','meaning_rejudged':False})
                continue
            checks.append({'slot_id':slot['slot_id'],'event':e['event_number'],'key':key,'expected':value,'actual':actual.get(key),'passed':key in actual and actual[key]==value})
        points.append({'slot_id':slot['slot_id'],'event':e['event_number'],'status':'checked','actual':actual,
            'recorded_mismatches':e.get('expectation_mismatches')})
        prior_state=state
result={'date':'2026-11-30','points':len(points),'checks':len(checks),'mismatches':[c for c in checks if not c['passed']],
    'semantic_only_count':len(semantic_only),'semantic_only':semantic_only,'semantic_review_records_present':all(p['recorded_ai_rows'] for p in semantic_only),
    'recorded_mismatch_points':[p for p in points if p.get('recorded_mismatches')],
    'passed':all(c['passed'] for c in checks) and all(p['status']=='checked' for p in points),'details':points,
    'meaning_rejudged':False,'actual_downstream_execution_source':'batch-summary fixed execution policy; downstream execution is not part of this evaluation'}
with (ROOT/'records/final-expectation-audit-v02.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['details','semantic_only']},ensure_ascii=False))

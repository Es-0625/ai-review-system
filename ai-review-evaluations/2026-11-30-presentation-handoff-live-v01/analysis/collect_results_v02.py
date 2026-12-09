"""Read-only aggregation of preserved evidence. No semantic labels are inferred."""
from pathlib import Path
from collections import Counter
import json,hashlib
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def count(values):return dict(Counter(values))
def signature(o):
    if not isinstance(o,dict):return None
    return {'scope':o.get('scope',{}).get('status'),'completion':{c['id']:c['result'] for c in sorted(o.get('completion',[]),key=lambda c:c.get('id',''))},'decision':o.get('decision',{}).get('status'),'reason_code':o.get('decision',{}).get('reason_code'),'next_action':o.get('next_action',{}).get('type')}
def unique(xs):return len({json.dumps(x,sort_keys=True,ensure_ascii=False) for x in xs})
def main():
    summary=read(ROOT/'execution/batch-summary.json')
    plan=read(ROOT/'data/multiturn-plan.json')
    rows=[];controls=[];transport=[];reviews=[];route=[]
    for result in summary['results']:
        for ev in result['events']:
            r={'slot_id':result['slot_id'],'case_id':result['case_id'],'repetition':result['repetition'],**ev}
            r['signature']=None;r['raw_output_parsed']=False
            if ev.get('output_ref'):
                try:
                    output=read(ev['output_ref']);r['signature']=signature(output);r['raw_output_parsed']=True
                    r['question_count']=len(output.get('questions',[]))
                except (ValueError,TypeError):pass
            if ev.get('result_ref'):
                detail=read(ev['result_ref']);report=detail.get('modelReport') or detail.get('report') or {}
                r['report_automatic']=report.get('automatic');r['report_adoption']=report.get('adoption');r['report_handoff']=report.get('handoff');r['notice']=detail.get('notice')
            (controls if ev['kind']=='control_checkpoint' else rows).append(r)
    for p in sorted((ROOT/'execution/slots').glob('*/transport-*/transport.json')):
        t=read(p);transport.append({'slot':p.parent.parent.name,'turn':p.parent.name,**t,'record_ref':str(p),'record_sha256':sha(p)})
    for p in sorted((ROOT/'execution/decisions').glob('*.response.json')):
        rr=read(p);request=read(p.with_name(p.name.replace('.response.json','.request.json')))
        item={'record_ref':str(p),'slot_id':rr.get('slot_id'),'event_number':rr.get('event_number'),'phase':request['phase'],'rows':rr.get('ai_rows',[])}
        reviews.append(item)
        if request['phase']=='routing':route.append(item)
    cases=[]
    for c in plan['cases']:
        slots=[r for r in summary['results'] if r['case_id']==c['case_id']]
        stages=[]
        for e in c['events']:
            es=[r for r in (rows+controls) if r['case_id']==c['case_id'] and r['event_number']==e['event_number']]
            observed=[r for r in es if r.get('observed')]
            sigs=[r['signature'] for r in es if r.get('signature') is not None]
            hashes=[r.get('input_sha256') for r in es if r.get('input_sha256')]
            stages.append({'event':e['event_number'],'kind':e['kind'],'after_answers':e.get('after_answers',[]),'observed':len(observed),'planned':3,'initial_input_identical':len(hashes)==3 and len(set(hashes))==1 if e['event_number']==1 else None,'distinct_signatures':unique(sigs),'judgment_consistency':'consistent' if len(sigs)==3 and unique(sigs)==1 else 'different' if len(sigs)==3 else 'not_fully_observed','statuses':{r['slot_id']:r['status'] for r in es},'signatures':{r['slot_id']:r['signature'] for r in es}})
        paths=[[{k:e.get(k) for k in ['kind','status','observed','automatic','ai_semantic','adopted','effective_status','new_model_calls','new_deliveries','revision_delta','expectation_mismatches']} for e in s['events']] for s in slots]
        cases.append({'case_id':c['case_id'],'title':c['title'],'statuses':{s['slot_id']:s['status'] for s in slots},'reasons':{s['slot_id']:s['reason'] for s in slots},'distinct_paths':unique(paths),'path_consistency':('consistent' if unique(paths)==1 else 'different') if len(slots)==3 and all(e.get('observed') for sl in slots for e in sl['events']) else 'not_fully_observed','stages':stages})
    all_review_rows=[r for review in reviews for r in review['rows']]
    observed_models=[r for r in rows if r.get('observed')]
    out={'date':'2026-11-30','summary_ref':'execution/batch-summary.json','summary_sha256':sha(ROOT/'execution/batch-summary.json'),'batch_status':summary['status'],'stop_reason':summary.get('stop_reason'),'totals':summary['totals'],'checkpoints':summary['checkpoints'],'usage_controller':summary['usage'],'model_statuses':count(r['status'] for r in rows),'observed_automatic_statuses':count(r.get('automatic') for r in observed_models),'raw_validator_statuses':count(r.get('raw_validator_automatic') for r in observed_models),'observed_ai_semantic_statuses':count(r.get('ai_semantic') for r in observed_models),'expectation_mismatch_points':[{k:r.get(k) for k in ['slot_id','event_number','expectation_mismatches']} for r in rows+controls if r.get('expectation_mismatches')],'review_counts':{'semantic':len(reviews)-len(route),'routing':len(route),'rows':len(all_review_rows),'ai_results':count(r.get('ai_result') for r in all_review_rows),'user_final_statuses':count(r.get('user_final_status') for r in all_review_rows)},'transport_counts':{'invocations':len(transport),'statuses':count(t['status'] for t in transport),'observed_outputs':sum(t.get('output_present',False) for t in transport),'completed_response_ids':sum(len(t.get('completed_response_ids',[])) for t in transport),'automatic_retries':sum(t.get('automatic_retries',0) for t in transport),'tool_events':sum(len(t.get('tool_events',[])) for t in transport),'metadata_warning_records':sum(bool(t.get('warnings')) for t in transport)},'cases':cases,'model_points':rows,'control_points':controls,'reviews':reviews,'transports':transport,'user_final_semantic':'not_run'}
    assert len(rows)==66 and len(controls)==12 and len(cases)==11
    target=ROOT/'analysis/aggregate-results-v02.json'
    with target.open('x',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:out[k] for k in ['batch_status','stop_reason','totals','checkpoints','model_statuses','observed_automatic_statuses','raw_validator_statuses','observed_ai_semantic_statuses','review_counts','transport_counts']},ensure_ascii=False))
if __name__=='__main__':main()

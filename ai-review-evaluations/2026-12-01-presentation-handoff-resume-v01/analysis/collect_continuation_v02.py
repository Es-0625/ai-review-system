"""Read-only combined observations; preserve inherited, new and failed attempts separately."""
from pathlib import Path
from collections import Counter
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def counts(xs):return dict(Counter(xs))
def distinct(xs):return len({json.dumps(x,sort_keys=True,ensure_ascii=False) for x in xs})
def model_signature(o):
    return {'scope':o['scope']['status'],'completion':{c['id']:c['result'] for c in sorted(o['completion'],key=lambda c:c['id'])},'decision':o['decision']['status'],'reason_code':o['decision']['reason_code'],'next_action':o['next_action']['type']}
def main():
    summary=read(ROOT/'execution/batch-summary.json');plan=read(ROOT/'data/multiturn-plan.json')
    resume=read(ROOT/'records/resume-record.json');origin=Path(resume['source_root'])
    original=read(origin/resume['source_batch_ref'])
    points=[];comparisons=[];reviews={};routes={}
    for slot in summary['results']:
        for event in slot['events']:
            row={'slot_id':slot['slot_id'],'case_id':slot['case_id'],'repetition':slot['repetition'],**event,'signature':None}
            detail=read(event['result_ref']) if event.get('result_ref') else None
            output=None
            if event.get('output_ref'):
                try:output=read(event['output_ref'])
                except (ValueError,UnicodeDecodeError) as error:row['raw_output_parse_error']=str(error)
            inherited=event.get('provenance')=='inherited'
            row['observation_origin']='inherited' if inherited else 'current'
            if output is not None:
                try:
                    row['signature']=model_signature(output)
                    completion={x['id']:x['result'] for x in output['completion']}
                    report=detail.get('modelReport') or detail.get('report') or {}
                    actual={'scope':output['scope']['status'],'C03':completion.get('F01-C03'),'C04':completion.get('F01-C04'),'decision':output['decision']['status'],'reason_code':output['decision']['reason_code'],'next_action':output['next_action']['type'],'questions_present':bool(output.get('questions')),'all_completion_met':len(completion)==6 and all(v=='met' for v in completion.values()),'effective_status':detail['state']['effective_status'],'handoff_eligible':report.get('handoff',{}).get('eligible')}
                except (KeyError,TypeError,AttributeError) as error:
                    row['output_shape_error']=str(error);row['signature']=None;actual={}
            elif event['kind']=='control_checkpoint' and event.get('observed') and detail:
                notice=detail.get('notice') or {}
                actual={k:notice.get(k) for k in ['reason_code','workflow_state','handoff_eligible']}
                actual.update({k:event.get(k) for k in ['new_model_calls','new_deliveries','revision_delta']})
                row['signature']=actual
            else:actual={}
            for key,value in event.get('expected',{}).items():
                if key in actual:
                    comparisons.append({'slot_id':slot['slot_id'],'event':event['event_number'],'key':key,'expected':value,'actual':actual[key],'status':'passed' if value==actual[key] else 'failed','origin':row['observation_origin']})
            if event['kind']=='model_checkpoint' and event.get('review_request_ref') and event.get('review_response_ref'):
                request=read(event['review_request_ref']);response=read(event['review_response_ref'])
                reviews[event['review_response_ref']]={'slot_id':slot['slot_id'],'event':event['event_number'],'phase':request['phase'],'origin':row['observation_origin'],'request_ref':event['review_request_ref'],'response_ref':event['review_response_ref'],'input_sha256':request['input_sha256'],'output_sha256':request['output_sha256'],'rows':response['ai_rows']}
            points.append(row)
        for routing in slot.get('routing',[]):
            mapping=read(routing['record_ref']);ref=mapping['review_response_ref']
            response=read(ref);request=read(ref.replace('.response.json','.request.json'))
            routes[ref]={'slot_id':slot['slot_id'],'event':routing['event_number'],'phase':'routing','origin':'inherited' if routing.get('provenance')=='inherited' else 'current','request_ref':ref.replace('.response.json','.request.json'),'response_ref':ref,'input_sha256':request['input_sha256'],'output_sha256':request['output_sha256'],'rows':response['ai_rows']}
    model=[p for p in points if p['kind']=='model_checkpoint'];controls=[p for p in points if p['kind']=='control_checkpoint']
    assert len(summary['results'])==33 and len(model)==66 and len(controls)==12
    assert sum(p['observation_origin']=='inherited' and bool(p.get('observed')) for p in model)==11
    cases=[]
    for c in plan['cases']:
        stages=[]
        for event in c['events']:
            ps=[p for p in points if p['case_id']==c['case_id'] and p['event_number']==event['event_number']]
            sigs=[p['signature'] for p in ps if p['signature'] is not None]
            stages.append({'event':event['event_number'],'kind':event['kind'],'observed':sum(bool(p.get('observed')) for p in ps),'planned':3,'distinct_judgments':distinct(sigs),'judgment_consistency':('consistent' if distinct(sigs)==1 else 'different') if len(sigs)==3 else 'not_fully_observed','signatures':{p['slot_id']:p['signature'] for p in ps}})
        initial=[p.get('input_sha256') for p in points if p['case_id']==c['case_id'] and p['event_number']==1 and p.get('observed')]
        slots=[s for s in summary['results'] if s['case_id']==c['case_id']]
        paths=[[{k:e.get(k) for k in ['kind','status','observed','automatic','ai_semantic','adopted','effective_status','revision_delta']} for e in s['events']] for s in slots]
        full_paths=len(slots)==3 and all(e.get('observed') for s in slots for e in s['events'])
        actual_path_consistency=('consistent' if distinct(paths)==1 else 'different') if full_paths else 'not_fully_observed'
        prior_failures=sum(len(e.get('prior_attempts',[])) for s in slots for e in s['events'])
        cases.append({'case_id':c['case_id'],'title':c['title'],'initial_inputs_identical':len(initial)==3 and len(set(initial))==1,'stages':stages,'validated_path_consistency':actual_path_consistency,'prior_failed_attempts':prior_failures,'combined_judgment_consistency':'consistent' if all(s['judgment_consistency']=='consistent' for s in stages) else 'different' if any(s['judgment_consistency']=='different' for s in stages) else 'not_fully_observed'})
    transports=[]
    for p in sorted((ROOT/'execution/slots').glob('*/transport-*/transport.json')):
        t=read(p);transports.append({'slot_id':p.parent.parent.name,'turn_directory':p.parent.name,'record_ref':str(p),'sha256':sha(p),**t})
    rs=list(reviews.values())+list(routes.values());all_rows=[r for x in rs for r in x['rows']]
    observed=[p for p in model if p.get('observed')];new=[p for p in observed if p['observation_origin']=='current']
    failure_attempts=[{'source':'original','slot_id':s['slot_id'],'event':e['event_number'],'result_ref':e['result_ref']} for s in original['results'] for e in s['events'] if e.get('result_ref') and read(e['result_ref']).get('kind')=='execution_failure']
    failure_attempts += [{'source':'current','slot_id':p['slot_id'],'event':p['event_number'],'result_ref':p['result_ref']} for p in points if p['observation_origin']=='current' and p.get('result_ref') and read(p['result_ref']).get('kind')=='execution_failure']
    assert len(transports)==summary['continuation']['this_run_adapter_invocations']
    assert len(failure_attempts)>=1
    result={'analysis_version':'continuation-derived-0.2','date':'2026-12-01','timezone':'Asia/Seoul','summary_sha256':sha(ROOT/'execution/batch-summary.json'),'batch_status':summary['status'],'stop_reason':summary.get('stop_reason'),'original_denominators':{'conversations':33,'model':66,'control':12},'combined':summary['checkpoints'],'conversations':summary['totals'],'continuation':summary['continuation'],'current_run':{'transport_invocations':len(transports),'outputs':len(new),'control_observations':sum(bool(p.get('observed')) for p in controls),'transport_statuses':counts(t['status'] for t in transports)},'observed_model_automatic':counts(p.get('automatic') for p in observed),'observed_model_ai':counts(p.get('ai_semantic') for p in observed),'new_model_automatic':counts(p.get('automatic') for p in new),'new_model_ai':counts(p.get('ai_semantic') for p in new),'fixed_fields':{'compared':len(comparisons),'passed':sum(r['status']=='passed' for r in comparisons),'mismatches':[r for r in comparisons if r['status']!='passed']},'reviews':{'semantic':len(reviews),'routing':len(routes),'pairs_by_origin':counts(x['origin'] for x in rs),'rows':len(all_rows),'ai_rows':counts(r['ai_result'] for r in all_rows),'user_final_rows':counts(r['user_final_status'] for r in all_rows)},'failed_attempts':failure_attempts,'first_attempt_all_passed':False,'user_final_semantic':'not_run','cases':cases,'points':points,'transports':transports,'review_records':rs,'fixed_field_comparisons':comparisons}
    with (ROOT/'analysis/combined-results-v02.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ['batch_status','stop_reason','combined','conversations','current_run','fixed_fields','reviews','failed_attempts']},ensure_ascii=False))
if __name__=='__main__':main()


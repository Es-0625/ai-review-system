from pathlib import Path
import json,hashlib,collections
root=Path.cwd(); old=root.parent/'2026-11-29-c03-multiturn-live-v01'
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=read(root/'analysis/aggregate-results-v02.json')
cur=read(root/'data/multiturn-plan.json'); prior=read(old/'data/multiturn-plan.json')
pairs=[]
for c in cur['cases']:
    cs=next(s for s in cur['schedule'] if s['case_id']==c['case_id'])
    ps=next(s for s in prior['schedule'] if s['case_id']==c['case_id'])
    pcase=next(x for x in prior['cases'] if x['case_id']==c['case_id'])
    ci=root/cs['initial_input_ref'];pi=old/ps['initial_input_ref']
    pairs.append({'case_id':c['case_id'],'initial_input_same_bytes':ci.read_bytes()==pi.read_bytes(),'current_sha256':sha(ci),'prior_sha256':sha(pi),'answer_ledger_equal':c['answer_ledger']==pcase['answer_ledger'],'events_equal':c['events']==pcase['events']})
failure=read(root/'execution/slots/MT02-R2/E003.result.json')
previous=read(root/'execution/slots/MT02-R2/E002.result.json')
packet=failure['handoff_packet']
fchecks={'output_missing':failure.get('output') is None,'report_absent':failure['report'] is None,
'validation_not_run':failure['executionFailure']['validation']=='not_run',
'revision_unchanged':failure['state']['revision']==previous['state']['revision'],
'accepted_output_preserved':failure['state']['accepted_output']==previous['state']['accepted_output'],
'no_new_deliveries':failure['state']['delivery_records']==previous['state']['delivery_records'],
'pending_block_present':bool(failure['state']['pending_block']),
'current_ai_not_run': '현재 입력에 대한 검토 상태:\nAI 잠정 대조: 미실시' in failure['display'],
'user_not_run':'사용자 최종 확인: 미실시' in failure['display'],
'old_summary_labelled':'이전 유효 요약:' in failure['display'],
'empty_blocked_packet':packet['eligible'] is False and packet['source'] is None and packet['summary'] is None and packet['review_status'] is None and packet['verification_tasks']==[],
'downstream_false':packet['actual_downstream_execution'] is False}
known=[t['usage'] for t in a['transports'] if t.get('usage') is not None]
usage={k:sum(u[k] for u in known) for k in ['inputTokens','outputTokens','cachedInputTokens','totalTokens']}
model_stages=[s for c in a['cases'] for s in c['stages'] if s['kind']=='model_checkpoint']
out={'date':'2026-11-30','source_aggregate_sha256':sha(root/'analysis/aggregate-results-v02.json'),
'coverage':{'complete_conversations':4,'partial_conversations':1,'unstarted_conversations':28,'model_outputs':11,'attempted_transport_failures':1,'unattempted_model_points':54,'unattempted_control_points':12},
'judgment_consistency':dict(collections.Counter(s['judgment_consistency'] for s in model_stages)),
'path_consistency':dict(collections.Counter(c['path_consistency'] for c in a['cases'])),
'failure_boundary_checks':fchecks,'failure_boundary_passed':all(fchecks.values()),
'cross_version_input_comparison':pairs,'same_initial_inputs':sum(p['initial_input_same_bytes'] for p in pairs),'same_ledgers':sum(p['answer_ledger_equal'] for p in pairs),'same_event_expectations':sum(p['events_equal'] for p in pairs),
'observed_usage_partial':{'reported_turns':len(known),'unreported_turns':len(a['transports'])-len(known),'sum':usage,'full_batch_total':None,'cost_usd':None,'includes_current_session_AI_review':False},
'review_layers':{'raw_outputs':11,'semantic_reviews':11,'routing_reviews':7,'review_rows':144,'user_final_status':'not_run'}}
with (root/'records/coverage-and-failure-audit.json').open('x',encoding='utf-8') as f:json.dump(out,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in out.items() if k!='cross_version_input_comparison'},ensure_ascii=False))


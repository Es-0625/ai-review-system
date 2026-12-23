"""Check closed-run aggregates and render a compact public summary; no model calls."""
from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent
p=H/'terminal-result-v01.json';raw=p.read_bytes();r=json.loads(raw)
assert r['status'].startswith('closed_')
assert r['planned_conversations']==156
assert r['M1_complete'] is False and r['approval_expanded'] is False
assert r['R3_B']=='undetermined' and r['user_final']=='not_run'
assert r['automatic_retries']==0 and r['whole_execution_deadline_ms'] is None
c=r['recorded_counts'];assert sum(c.values())==156
assert len(r['actual_slots'])==156-c['not_run']
assert len({s['slot'] for s in r['actual_slots']})==len(r['actual_slots'])
for k in ['valid','invalid','unavailable']:assert sum(s['status']==k for s in r['actual_slots'])==c[k]
assert r['preservation']['status']=='passed' and r['preservation']['changed']==0
assert r['preservation']['old_trial_regraded'] is False and r['preservation']['prior_trials_stitched'] is False
if r['report_validation'] and r['report_validation']['status']=='passed':
 assert r['current_report_revalidation']==r['report_validation']
 assert r['report_counts']=={**c,'missing_record':0}
 assert r['repeat_groups']['planned']==52 and r['review_pairs']['planned']==78
 assert all(v['planned']==24 for v in r['variants'].values())
 assert sum(r['quality_counts'].values())==156
for h in r['routing_holds']:
 assert h['decision']['current_execution_authority'] is False
 if h['outcome']=='verified_routing_hold':
  assert len(h['checks'])==12 and all(x['status']=='passed' for x in h['checks'])
  assert h['observation_status']=='unavailable'
 elif h['outcome']=='rejected':
  assert h['decision']['action']=='stop'
 else:raise AssertionError(h['outcome'])
keys=['schema_version','status','planned_conversations','environment_status','environment_model_calls','recorded_counts','report_counts','quality_counts','driver_status','driver_failure','stop_reason','report_validation','current_report_revalidation','actual_model_call_metric','actual_model_calls','verified_transport_dispatches','completed_transport_responses','failed_transport_attempts','quality_failure_continuations','scheduling','routing_holds','errors','role_accounting_issues','actual_slots','expectation_coverage','repeat_groups','variants','review_pairs','N05_rows','baseline_understanding_rows','families_are_not_combined_scores','overall_accuracy','overall_nonworsening','critical_error_count','unique_important_error_causes','preservation','cleanup','token_summary','cached_and_reasoning_are_subsets_not_additions','measured_charge','usage_unknown_is_not_zero','automatic_retries','whole_execution_deadline_ms','budget_mode','R3_B','user_final','approval_expanded','M1_complete']
v={k:r[k] for k in keys}
v['local_terminal_source']={'path':p.name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
v['publication_omissions']=['Per-role transport metadata and repeated full source-reference list. Raw model/transport/authority/authentication records remain local.']
v['public_copy_is_not_execution_authority']=True
v['raw_logs_published']=False
supplement=json.loads((H/'comparison-supplement-v01.json').read_text(encoding='utf-8'))
assert supplement['terminal_source']['sha256']==hashlib.sha256(raw).hexdigest()
assert supplement['original_trial_regraded'] is False and supplement['new_model_calls']==0
v['comparison_coverage_supplement']=supplement['summary']
v['comparison_coverage_limits']=supplement['limits']
check={'status':'passed','scope':'closed-run counters, current report replay, hold certificates, preserved-original count and approval bounds','source':v['local_terminal_source'],'attempted':len(r['actual_slots']),'recorded_counts':c,'report_validation':r['report_validation']['status'] if r['report_validation'] else 'not_run','new_model_calls':0,'new_meaning_adjudication':False,'M1_complete':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False}
for name,data in [('public-summary-v01.json',v),('analysis-check-v01.json',check)]:
 with (H/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(check,ensure_ascii=False))

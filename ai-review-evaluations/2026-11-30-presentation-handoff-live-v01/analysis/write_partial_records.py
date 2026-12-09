from pathlib import Path
import json,hashlib
root=Path.cwd()
read=lambda p:json.loads(Path(p).read_bytes())
a=read(root/'analysis/aggregate-results-v02.json'); audit=read(root/'records/final-expectation-audit-v02.json'); summary=read(root/'execution/batch-summary.json')
partial={'date':'2026-11-30','source':'records/final-expectation-audit-v02.json','source_sha256':hashlib.sha256((root/'records/final-expectation-audit-v02.json').read_bytes()).hexdigest(),
'planned_points':audit['points'],'observed_points':sum(p['status']=='checked' for p in audit['details']),'unobserved_points':sum(p['status']=='not_run' for p in audit['details']),
'observed_field_checks':audit['checks'],'observed_field_mismatches':audit['mismatches'],'observed_fields_status':'passed' if not audit['mismatches'] else 'failed',
'coverage_status':'complete' if all(p['status']=='checked' for p in audit['details']) else 'incomplete',
'full_evaluation_status':'incomplete','semantic_question_topics_reviewed':audit['semantic_only_count'],'user_final_status':'not_run','meaning_rejudged_by_script':False}
with (root/'records/observed-expectation-summary.json').open('x',encoding='utf-8') as f:json.dump(partial,f,ensure_ascii=False,indent=2);f.write('\n')
pending=[];completed=[]
for s in summary['results']:
    if s['status']=='provisionally_aligned':completed.append(s['slot_id'])
    for e in s['events']:
        if e.get('observed'):continue
        pending.append({'slot_id':s['slot_id'],'case_id':s['case_id'],'event_number':e['event_number'],'kind':e['kind'],
        'attempted':bool(e.get('input_ref')),'state':'transport_failed_no_output' if e.get('input_ref') else 'not_attempted',
        'input_ref':e.get('input_ref'),'input_sha256':e.get('input_sha256'),'original_result_ref':e.get('result_ref'),
        'expected':e['expected'],'after_answers':e.get('after_answers',[])})
ledger={'date':'2026-11-30','execution_status':'stopped_transport_429','automatic_resume':False,'original_plan':'data/multiturn-plan.json',
'completed_slots_preserve':completed,'partially_completed_slot':'MT02-R2','prior_accepted_result':'execution/slots/MT02-R2/E002.result.json',
'failed_event_result':'execution/slots/MT02-R2/E003.result.json','frozen_versions':{'candidate':'N02-F01-0.6','rules':'F01-RULES-0.7','prompt':'F01-PROMPT-0.7','contract':'F01-CONTRACT-0.3'},
'remaining_model_points':sum(e['kind']=='model_checkpoint' for e in pending),'remaining_control_points':sum(e['kind']=='control_checkpoint' for e in pending),
'failed_attempts_to_keep':1,'unattempted_slots':summary['totals']['not_run'],'pending':pending,
'recovery_constraints':['Do not overwrite or relabel any original failure or success.','Current CLI has no resume switch; define and locally verify a new execution ledger before continuation.','A future repeat of the failed event is a new attempt, never the original first attempt.','Preserve actual previous accepted output, delivered question, routed A2, input hash, and source history.','Use no automatic success-seeking retries or invented answers.','Provider 429 cause and reset time are unconfirmed.']}
with (root/'records/continuation-ledger.json').open('x',encoding='utf-8') as f:json.dump(ledger,f,ensure_ascii=False,indent=2);f.write('\n')
assert len(pending)==67 and ledger['remaining_model_points']==55 and ledger['remaining_control_points']==12
print(json.dumps({'partial':partial,'pending_events':len(pending),'ledger_created':True},ensure_ascii=False))


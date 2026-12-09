"""Prepare one authorized continuation; read prior artifacts without changing them."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
WS=ROOT.parents[1]
IMPL=WS/'ai-review-implementations/2026-12-01-f01-resume-v02'
PRIOR=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v03'
V02=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v02'
V01=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01'
ORIGIN=WS/'ai-review-evaluations/2026-11-30-presentation-handoff-live-v01'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def put(rel,value):
 file=ROOT/rel;file.parent.mkdir(parents=True,exist_ok=True)
 with file.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def text(rel,value):
 file=ROOT/rel;file.parent.mkdir(parents=True,exist_ok=True)
 with file.open('x',encoding='utf-8',newline='\n') as f:f.write(value)
def copy(root,rel,destination=None):
 raw=verified(root,rel);target=ROOT/(destination or rel);target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as f:f.write(raw)
 return raw
pins=[(IMPL,'43ad5be0fee5542f263b0854d6e8b5af257d8f399e93c63da9a697707f4b265a'),(PRIOR,'7aa368c80a642eaccefd41aca7d7970cc10dd807159c1b8be55260c12b85c485'),(V02,'06f6aee8eda217cee2cefcd0a91b6ea9ebf01ac402560b9f4ea06f34774aad52'),(V01,'2aaa2b048e42ab251d21474fff94603e8968d87a9448810bfbbfd9ab73b9dd2d'),(ORIGIN,'134d7e1fac1836e3ecfd7303104f845cda1664d84391b90401d005c4e57b5e42')]
catalog={}
for folder,pin in pins:
 raw=(folder/'records/final-artifact-manifest.json').read_bytes();assert sha(raw)==pin
 catalog[folder]={x['path']:x for x in json.loads(raw)['files']}
def verified(folder,rel):
 raw=(folder/rel).read_bytes();entry=catalog[folder][rel]
 assert len(raw)==entry['bytes'] and sha(raw)==entry['sha256'],rel
 return raw
gate=json.loads(verified(IMPL,'records/implementation-acceptance.json'))
assert gate['status']=='passed' and gate['local_tests']['counts']['pass']==361
assert gate['reviews']['spec']['status']==gate['reviews']['quality']['status']=='passed'
for item in gate['files']:assert sha((IMPL/item['path']).read_bytes())==item['sha256']
assert not (ROOT/'records').exists(),'Do not overwrite a prepared run'
for folder in ['records','reviews','analysis','docs']:(ROOT/folder).mkdir()
copies=[]
for item in gate['files']:
 rel=item['path']
 if Path(rel).parts[0] not in ['candidate','controller','data','basis']:continue
 raw=copy(IMPL,rel);copies.append({'source':str(IMPL/rel),'copy':rel,'bytes':len(raw),'sha256':sha(raw)})
put('records/copy-manifest.json',{'date':'2026-12-01','source':str(IMPL),'files':copies})
put('records/implementation-acceptance-reference.json',{'record_ref':str(IMPL/'records/implementation-acceptance.json'),'sha256':sha(verified(IMPL,'records/implementation-acceptance.json')),'local_tests':361})
put('records/preservation-baseline-reference.json',{'date':'2026-12-01','sources':[{'source_root':str(r),'manifest_ref':str(r/'records/final-artifact-manifest.json'),'sha256':pin,'files':len(catalog[r])} for r,pin in pins]})
resume=json.loads(verified(PRIOR,'records/resume-record.json'))
current_source={'source_root':str(PRIOR),'source_manifest_ref':'records/final-artifact-manifest.json','source_manifest_sha256':pins[1][1],'source_batch_ref':'execution/batch-summary.json'}
resume.update(current_source);resume['source_bundle'].append(current_source)
resume.update({'slot_id':'MT09-R1','event_number':1,'attempt_id':'f01-resume-v04-mt09-r1-e001','new_turn_id':'T001-A02','usage_scope':'execution','purpose':'One user-authorized continuation from an already-arrived answer after current preflight. No new semantic approval.'})
put('records/resume-record.json',resume)
user_text='진행하자'
text('records/user-message.txt',user_text+'\n')
put('records/execution-authorization.json',{'date':'2026-12-01','timezone':'Asia/Seoul','verbatim_user_request':user_text,'recommendation_source':{'record_ref':str(PRIOR/'resume-and-remaining.md'),'sha256':sha(verified(PRIOR,'resume-and-remaining.md'))},'scope':'Current environment/protocol and exact four-source restoration checks, then one continuation of remaining fixed checkpoints. Preserve all originals and failures.','planned_conversations':33,'planned_normal_model_checkpoints':66,'planned_control_checkpoints':12,'inherited_model_outputs':51,'historical_adapter_invocations':55,'historical_transport_failures':4,'new_model_checkpoints_if_reached':15,'new_control_checkpoints_if_reached':12,'automatic_retries':0,'technical_retries':0,'new_attempt_for_MT09_R1_E001':1,'prior_confirmation_record':'records/user-semantic-confirmation-v01.json','new_semantic_approval':False,'new_output_user_confirmation':'not_run','independent_evaluation':'deferred'})
approval=copy(PRIOR,'records/user-semantic-confirmation-v01.json')
put('records/approval-inheritance.json',{'date':'2026-12-01','source_record':str(PRIOR/'records/user-semantic-confirmation-v01.json'),'sha256':sha(approval),'copied_exactly':True,'new_user_approval':False,'previous_approved_recommendations':6,'new_candidates_N01_N02':'not_run'})
for name in ['preflight-local.mjs','publish-review.mjs','record-environment.mjs','accept-preflight.mjs','freeze-execution.mjs','run-live-recorded.py']:copy(PRIOR,'scripts/'+name)
for name in ['compact_review.py','wait_pending.py','audit_reviews.mjs','audit_presentation.mjs','audit_protocol.mjs','audit_final_integrity.py','audit-preservation-current.py','finalize_manifest.py']:copy(PRIOR,'analysis/'+name)
collector=verified(PRIOR,'analysis/collect_continuation_v03.py').decode('utf-8')
collector=collector.replace('for p in model)==48','for p in model)==51').replace('analysis/combined-results-v03.json','analysis/combined-results-v04.json')
text('analysis/collect_continuation_v04.py',collector)
print(json.dumps({'prepared':str(ROOT),'product_files':len(copies),'source_runs':len(resume['source_bundle']),'inherited_outputs':51,'remaining_model':15,'remaining_control':12,'new_semantic_approval':False,'actual_model_calls':0},ensure_ascii=False))


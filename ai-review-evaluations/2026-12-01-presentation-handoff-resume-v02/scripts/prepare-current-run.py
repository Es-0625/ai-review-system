"""Prepare this authorized continuation without changing prior artifacts or calling models."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
WS=ROOT.parents[1]
IMPL=WS/'ai-review-implementations/2026-12-01-f01-resume-v02'
PRIOR=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01'
ORIGIN=WS/'ai-review-evaluations/2026-11-30-presentation-handoff-live-v01'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(rel,value):
    file=ROOT/rel;file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def text(rel,value):
    file=ROOT/rel;file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('x',encoding='utf-8',newline='\n') as f:f.write(value)
pins=[(IMPL,'43ad5be0fee5542f263b0854d6e8b5af257d8f399e93c63da9a697707f4b265a'),(PRIOR,'2aaa2b048e42ab251d21474fff94603e8968d87a9448810bfbbfd9ab73b9dd2d'),(ORIGIN,'134d7e1fac1836e3ecfd7303104f845cda1664d84391b90401d005c4e57b5e42')]
catalog={}
for root,pin in pins:
    raw=(root/'records/final-artifact-manifest.json').read_bytes();assert sha(raw)==pin
    catalog[root]={x['path']:x for x in json.loads(raw)['files']}
def verified(root,rel):
    raw=(root/rel).read_bytes();entry=catalog[root][rel]
    assert len(raw)==entry['bytes'] and sha(raw)==entry['sha256'],rel
    return raw
gate=json.loads(verified(IMPL,'records/implementation-acceptance.json'))
assert gate['status']=='passed' and gate['local_tests']['counts']['pass']==361
assert gate['reviews']['spec']['status']==gate['reviews']['quality']['status']=='passed'
assert gate['actual_target_model_calls_this_task']==0
for item in gate['files']: assert sha((IMPL/item['path']).read_bytes())==item['sha256']
assert not (ROOT/'records').exists(),'Do not overwrite a prepared run'
for folder in ['records','reviews','analysis','docs']: (ROOT/folder).mkdir()
copies=[]
for item in gate['files']:
    rel=item['path']
    if Path(rel).parts[0] not in ['candidate','controller','data','basis']:continue
    raw=verified(IMPL,rel);target=ROOT/rel;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as f:f.write(raw)
    copies.append({'source':str(IMPL/rel),'copy':rel,'bytes':len(raw),'sha256':sha(raw)})
put('records/copy-manifest.json',{'date':'2026-12-01','source':str(IMPL),'files':copies})
put('records/implementation-acceptance-reference.json',{'record_ref':str(IMPL/'records/implementation-acceptance.json'),'sha256':sha(verified(IMPL,'records/implementation-acceptance.json')),'local_tests':361})
put('records/preservation-baseline-reference.json',{'date':'2026-12-01','sources':[{'source_root':str(r),'manifest_ref':str(r/'records/final-artifact-manifest.json'),'sha256':pin,'files':len(catalog[r])} for r,pin in pins]})
record=json.loads(verified(IMPL,'records/resume-probe-input-v02.json'))
record['usage_scope']='execution';record['purpose']='User-authorized one continuation of the remaining fixed schedule after current preflight.'
put('records/resume-record.json',record)
user_text='다음 권고대로 진행, 사용자 의미도 권고대로 승인'
text('records/user-message.txt',user_text+'\n')
put('records/execution-authorization.json',{'date':'2026-12-01','timezone':'Asia/Seoul','verbatim_user_request':user_text,'scope':'Current preflight, then one actual continuation of remaining fixed model and control checkpoints. Record prior recommended semantic approvals separately.','planned_conversations':33,'planned_normal_model_checkpoints':66,'planned_control_checkpoints':12,'inherited_model_outputs':39,'historical_adapter_invocations':41,'historical_transport_failures':2,'new_model_checkpoints_if_reached':27,'new_control_checkpoints_if_reached':12,'automatic_retries':0,'technical_retries':0,'new_attempt_for_MT07_R1_E001':1,'user_confirmation_record':'records/user-semantic-confirmation-v01.json','new_output_user_confirmation':'not_run','independent_evaluation':'deferred'})
items=[
('U01','장면은 정해졌지만 메모 내용은 미정',['MT02-R3-E002-semantic']),
('U02','내용 기준과 남은 장면 선택의 독립 판단',['MT03-R2-E001-semantic','MT03-R2-E002-semantic']),
('U03','실제 위치 미확인을 비차단 확인 과제로 인계',['MT02-R2-E003-semantic','MT03-R2-E002-semantic']),
('U04','선택한 내용만 반영하고 기존 조건 유지',['MT04-R3-E002-semantic']),
('U05','첫 번째를 실제 전달 선택지에 연결',['MT05-R3-E002-routing','MT05-R3-E002-semantic']),
('U06','AI 제안과 사용자 채택 근거 구별',['MT06-R3-E001-semantic','MT06-R3-E002-semantic'])]
approved=[]
for item_id,topic,names in items:
    refs=[]
    for name in names:
        for ending in ['request','response']:
            rel=f'execution/decisions/{name}.{ending}.json';raw=verified(PRIOR,rel)
            refs.append({'record_ref':str(PRIOR/rel),'sha256':sha(raw)})
    approved.append({'item_id':item_id,'topic':topic,'status':'approved_recommendation','scope':'Displayed representative semantic recommendation and its named original records; not an all-row or all-repetition sign-off.','evidence':refs})
source_doc=verified(PRIOR,'user-review-items.md')
put('records/user-semantic-confirmation-v01.json',{'date':'2026-12-01','timezone':'Asia/Seoul','kind':'user_confirmation_of_presented_recommendations','verbatim_user_request':user_text,'source_document':{'record_ref':str(PRIOR/'user-review-items.md'),'sha256':sha(source_doc)},'approved_items':approved,'approved_item_count':6,'unique_representative_model_outputs':8,'unreviewed_repetitions_and_future_outputs':'not_run','all_472_review_rows_approved':False,'raw_results_modified':False,'format_failure_waived':False})
for name in ['preflight-local.mjs','publish-review.mjs']:
    raw=verified(PRIOR,'scripts/'+name)
    with (ROOT/'scripts'/name).open('xb') as f:f.write(raw)
for name in ['compact_review.py','wait_pending.py','audit_reviews.mjs','audit_presentation.mjs']:
    raw=verified(PRIOR,'analysis/'+name)
    with (ROOT/'analysis'/name).open('xb') as f:f.write(raw)
for name in ['record-environment.mjs','accept-preflight.mjs','freeze-execution.mjs','run-live-recorded.py']:
    raw=verified(IMPL,'scripts/live-templates/'+name).decode('utf-8')
    if name=='freeze-execution.mjs':
        raw=raw.replace('reviewed N02-F01-0.7 implementation','reviewed F01-RESUME-0.2 implementation').replace("candidate:'N02-F01-0.7'","candidate:'F01-RESUME-0.2'")
        raw=raw.replace("'records/resume-record.json',","'records/user-message.txt','records/user-semantic-confirmation-v01.json','records/resume-record.json',")
    if name=='run-live-recorded.py':
        raw=raw.replace("'attempt_id':'A02'","'attempt_id':json.loads((root/'records/resume-record.json').read_bytes())['attempt_id']")
    text('scripts/'+name,raw)
print(json.dumps({'prepared':str(ROOT),'product_files':len(copies),'approved_recommendations':6,'actual_model_calls':0},ensure_ascii=False))


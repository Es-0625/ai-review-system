"""Prepare a new evaluation folder from the reviewed implementation; never executes models."""
from pathlib import Path
import hashlib, json, shutil, sys
ROOT=Path(__file__).resolve().parents[1]
WS=ROOT.parents[1]
ORIGIN=WS/'ai-review-evaluations/2026-11-30-presentation-handoff-live-v01'
TARGET=WS/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v01'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(rel,obj):
    p=TARGET/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def text(rel,value):
    p=TARGET/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(value)
if sys.argv[1:]!=['--prepare']:raise SystemExit('Use --prepare only after local verification and both reviews.')
gate=read(ROOT/'records/implementation-acceptance.json')
assert gate['status']=='passed' and gate['spec_review']=='passed' and gate['code_quality_review']=='passed'
assert gate['actual_model_calls']==0
for row in gate['files']:
    assert sha((ROOT/row['path']).read_bytes())==row['sha256'],row['path']
TARGET.mkdir(exist_ok=False)
for d in ['records','scripts','reviews','analysis']: (TARGET/d).mkdir()
copies=[]
for area in ['candidate','controller','data','basis','docs']:
    for p in sorted((ROOT/area).rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts:continue
        rel=p.relative_to(ROOT);raw=p.read_bytes();q=TARGET/rel;q.parent.mkdir(parents=True,exist_ok=True)
        with q.open('xb') as f:f.write(raw)
        copies.append({'source':str(p),'copy':rel.as_posix(),'bytes':len(raw),'sha256':sha(raw)})
put('records/copy-manifest.json',{'date':'2026-12-01','source':str(ROOT),'files':copies})
baseline=ROOT/'records/originals-before.json'
baseline_data=read(baseline)
put('records/preservation-baseline-reference.json',{'manifest_ref':str(baseline),'sha256':sha(baseline.read_bytes()),'files':len(baseline_data['files'])})
put('records/implementation-acceptance-reference.json',{'record_ref':str(ROOT/'records/implementation-acceptance.json'),'sha256':sha((ROOT/'records/implementation-acceptance.json').read_bytes())})
manifest=ORIGIN/'records/final-artifact-manifest.json'
manifest_rel=manifest.relative_to(WS).as_posix()
manifest_entries=[row for row in baseline_data['files'] if Path(row['path']).as_posix()==manifest_rel]
assert len(manifest_entries)==1,'Original manifest missing or duplicated in protected baseline'
manifest_pin=manifest_entries[0]['sha256']
assert sha(manifest.read_bytes())==manifest_pin,'Original manifest changed since protected baseline'
put('records/resume-record.json',{'schema_version':'F01-RESUME-0.1','kind':'f01_transport_resume_authorization','source_root':str(ORIGIN),'source_manifest_ref':'records/final-artifact-manifest.json','source_manifest_sha256':manifest_pin,'source_batch_ref':'execution/batch-summary.json','slot_id':'MT02-R2','event_number':3,'attempt_id':'A02','new_turn_id':'T003-A02'})
put('records/execution-authorization.json',{'date':'2026-12-01','timezone':'Asia/Seoul','verbatim_user_request':'권고대로 진행해','scope':'Implement and locally verify safe continuation, then current preflight and remaining actual evaluation; inherited completed checkpoints are not called again.','prior_request':'그럼 보완한 적용본으로 환경·전송 경로를 사전검사하고, 통과하면 11종 자료를 각각 3회 실제 연속 대화 평가해줘. 진행 상태를 맨 위에 표시하고, 검토 상태 표시와 비차단 과제 인계가 지켜지는지 확인해줘. 기존 원본과 실패 기록을 보존하고 일관성·정확성 결과와 남은 보완점을 새 MD에 남겨줘.','planned_conversations':33,'planned_normal_model_checkpoints':66,'planned_control_checkpoints':12,'inherited_model_outputs':11,'new_model_checkpoints_if_reached':55,'new_control_checkpoints_if_reached':12,'historical_output_absent_transport_failures':1,'authorized_new_attempt_for_failed_point':1,'automatic_retries':0,'user_final_semantic':'not_run','independent_evaluation':'deferred'})
for name in ['preflight-local.mjs','publish-review.mjs']:
    raw=(ORIGIN/'scripts'/name).read_bytes()
    (TARGET/'scripts'/name).write_bytes(raw)
for name in ['compact_review.py','wait_pending.py','audit_reviews.mjs','audit_presentation.mjs']:
    source=(ORIGIN/'analysis'/name).read_text(encoding='utf-8').replace("date:'2026-11-30'","date:'2026-12-01'")
    text('analysis/'+name,source)
for p in sorted((ROOT/'scripts/live-templates').glob('*')):
    if p.is_file():text('scripts/'+p.name,p.read_text(encoding='utf-8'))
text('README.md','# F01 표시·인계 보완본 — 중단 지점 이어가기\n\n2026-12-01 · Asia/Seoul. 원실행은 보존하고 새 시도만 이 폴더에서 기록한다.\n\n준비 직후 상태: 로컬 구현 검토 통과, 현재 환경·전송 사전검사와 실제 남은 평가는 아직 미실행. 원래 분모는 33개 대화·모델 66개·제어 12개다. 이전 정상 출력 11개를 상속하고 남은 모델 55개·제어 12개를 예정한다. 최초 전송 실패 1개는 별도로 보존한다.\n\n구체적인 범위와 완료 조건: [실행·집계 규칙](docs/continuation-evaluation-protocol.md), [복원 설계](docs/resume-design.md). 복사된 과거 결과 문서는 해당 당시 결과이며 이번 결과를 뜻하지 않는다.\n')
print(json.dumps({'prepared':str(TARGET),'copied_product_files':len(copies),'target_model_calls':0},ensure_ascii=False))


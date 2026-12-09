"""Prepare a fresh MT03-only evaluation after local acceptance. No model calls."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parents[1]
IMPL=MAIN/'ai-review-implementations/2026-12-01-f01-basis-v01'
OLD=MAIN/'ai-review-evaluations/2026-12-01-presentation-handoff-resume-v04'
def sha(b):return hashlib.sha256(b).hexdigest()
def put(rel,b):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b if isinstance(b,bytes) else b.encode('utf8'))
def jput(rel,obj):put(rel,json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
accraw=(IMPL/'records/basis-implementation-acceptance.json').read_bytes()
acc=json.loads(accraw);assert acc['status']=='passed' and acc['local_tests']['counts']['pass']==454
oldraw=(OLD/'records/final-artifact-manifest.json').read_bytes()
assert sha(oldraw)=='ef2d4a568783122f86b193401165dd9ced1bc60a153c4aa27e55ac71c389cbb6'
oldfiles={x['path']:x for x in json.loads(oldraw)['files']}
copies=[]
def copy(src,rel,want,origin):
 b=src.read_bytes();assert sha(b)==want,src
 put(rel,b);copies.append({'path':rel,'copy':str(ROOT/rel),'source':str(src),'sha256':sha(b),'bytes':len(b),'origin':origin})
for x in acc['files']:
 if x['path']=='data/multiturn-plan.json':continue
 copy(IMPL/x['path'],x['path'],x['sha256'],'accepted_new_implementation')
for rel in ['scripts/preflight-local.mjs','scripts/record-environment.mjs','scripts/publish-review.mjs','analysis/compact_review.py','analysis/wait_pending.py','analysis/audit_reviews.mjs','analysis/audit_presentation.mjs','analysis/audit_protocol.mjs','analysis/finalize_manifest.py']:
 copy(OLD/rel,rel,oldfiles[rel]['sha256'],'preserved_v04_utilities')
oldplan=(IMPL/'data/multiturn-plan.json').read_bytes()
assert sha(oldplan)==next(x['sha256'] for x in acc['files'] if x['path']=='data/multiturn-plan.json')
put('basis/original-multiturn-plan.json',oldplan)
plan=json.loads(oldplan);plan['cases']=[x for x in plan['cases'] if x['case_id']=='MT03'];plan['schedule']=[x for x in plan['schedule'] if x['case_id']=='MT03']
plan.update(date='2026-12-01',candidate='F01-RESUME-0.2 + F01-BASIS-0.1',current_scope='fresh_MT03_basis_regression_3_repetitions',live_execution='planned_not_started')
plan['counts']={'case_types':1,'repetitions':3,'planned_live_conversations':3,'planned_normal_model_checkpoints':6,'planned_control_checkpoints':0,'planned_total_events':6}
jput('data/multiturn-plan.json',plan)
jput('records/plan-derivation.json',{'source_ref':str(IMPL/'data/multiturn-plan.json'),'source_sha256':sha(oldplan),'preserved_copy':'basis/original-multiturn-plan.json','derived_sha256':sha((ROOT/'data/multiturn-plan.json').read_bytes()),'filter':'case_id == MT03; all 3 repetitions; answers, events, expected values and initial input bytes unchanged','excluded_cases':10,'original_66_results':'preserved separately; never merged or replaced'})
jput('records/copy-manifest.json',{'files':copies})
put('records/implementation-acceptance.json',accraw)
jput('records/evaluation-source.json',{'source_root':str(OLD),'manifest_sha256':sha(oldraw),'implementation_root':str(IMPL),'implementation_acceptance_sha256':sha(accraw),'fresh_run':True,'prior_outputs_used_as_fresh_model_input':False})
jput('records/execution-authorization.json',{'user_message':'권고 진행','scope':'Authorized MT03 basis improvement; after local pass, fixed fresh 3 conversations / 6 outputs','model':'gpt-6.2-astra','effort':'xhigh','service_tier':'default','automatic_retries':0,'raw_repairs':0,'stop_on_new_transport_failure':True,'new_user_owned_chats':0,'new_user_semantic_confirmation':'not_run','independent_H':'deferred_by_user','M1_whole_report':'not_in_scope'})
accept=(OLD/'scripts/accept-preflight.mjs').read_bytes()
assert sha(accept)==oldfiles['scripts/accept-preflight.mjs']['sha256']
accept=accept.decode('utf8')
find="const resume=JSON.parse(await readFile('records/resume-record.json'));"
assert find in accept
accept=accept.replace(find,"const resume=JSON.parse(await readFile('records/evaluation-source.json'));")
put('scripts/accept-preflight.mjs',accept)
put('docs/evaluation-plan.md',"""# MT03 basis 보완 실제 평가 계획
기준일: 2026-12-01 Asia/Seoul. 기존 66개 원출력과 자동 검사 65/66 기록은 보존한다.

- 로컬 전체 454개 통과와 구현 해시 확인 후 실행한다.
- MT03 원문·후속 답 A1·예상 판단은 그대로 유지하고 3회 새 대화를 실행한다. 각 대화는 초기 요청과 실제 전달 질문에 연결한 후속 답으로 2개 출력을 관찰한다.
- 고정 분모 3대화 / 6모델 출력 / 0제어 이벤트. 도달한 지점당 1회, 결과 수정·성공 재시도 없음. 전송 실패 시 중단하고 미도달 지점은 not_run으로 남긴다.
- E001: C03 met, C04 not_met, clarifying. E002: C03/C04 met, ready_for_review 및 인계 적격. 준비는 후속 검토용이며 구현 실행 완료가 아니다.
- 근거 유형은 네 가지 정확한 값만 허용한다. 기존 완료 내용과 근거·필드·critical은 새 근거 없이 바뀌면 안 된다.
- 자동 검사 / 현재 세션 AI 의미 대조 / 사용자 최종 확인을 분리한다. 새 사용자 최종 확인은 not_run이며 과거 승인을 자동 적용하지 않는다.
- 초기 입력 바이트는 3회 동일하다. 원장·정답·과거 모델 출력·AI 평가를 모델의 새 초기 요청에 넣지 않는다.
- 독립 새 자료 H, 전체 11종 재평가, 비용 최적화, M1 전체 보고서 구현은 이번 범위 밖이다.
- 성공하더라도 같은 개발 사례의 제한된 회귀 결과다. 전체 일반화나 미래 재발 방지를 입증하지 않는다.
""")
(ROOT/'reviews').mkdir()
print(json.dumps({'prepared':str(ROOT),'exact_copies':len(copies),'planned':plan['counts'],'actual_model_calls':0}))


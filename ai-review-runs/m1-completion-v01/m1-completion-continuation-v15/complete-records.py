"""Write the new reviewable MD records only after the selected frozen local suite passes."""
from pathlib import Path
import hashlib,json,re,sys
H=Path(__file__).resolve().parent;W=H.parents[2]
D=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01'
assert len(sys.argv) in [2,3] and all(re.fullmatch(r'final-local-\d+',name) for name in sys.argv[1:])
assert sys.argv[1:]==['final-local-02','final-local-03'],'This report version is bound to the preserved full run and its single-file correction'
proofs=[D/'proof'/name for name in sys.argv[1:]]
loaded=[(p,json.loads((p/'summary.json').read_text('utf-8')),json.loads((p/'plan.json').read_text('utf-8')),(p/'stdout.tap').read_text('utf-8')) for p in proofs]
proof,base_summary,plan,base_tap=loaded[0];assert len(plan['files'])==8
def blocks(text):
 starts=list(re.finditer(r'^# Subtest: (.+)$',text,re.M));out={}
 for i,m in enumerate(starts):
  name=m.group(1);assert name not in out
  out[name]=text[m.start():starts[i+1].start() if i+1<len(starts) else len(text)]
 return out
def counts_of(items):
 statuses=re.findall(r'^\s*(ok|not ok) \d+ - ',''.join(items),re.M)
 return {'tests':len(statuses),'pass':statuses.count('ok'),'fail':statuses.count('not ok'),'cancelled':0,'skipped':0,'todo':0}
selected=blocks(base_tap);assert counts_of(selected.values())==base_summary['counts']
latest_sources={r['path']:r for r in plan['test_sources']};replaced=[];replaced_old_count=0
for current,observed,current_plan,current_tap in loaded:
 assert observed['actual_model_calls']==0 and observed['source_unchanged']
 assert all(observed['counts'][k]==0 for k in ['cancelled','skipped','todo'])
 assert current_plan['runtime_sources']==plan['runtime_sources']
 if current==proof:continue
 assert observed['status']=='passed' and observed['counts']['fail']==0
 assert current_plan['files']==['tests/hold-evidence.test.mjs'],'This documented correction only replaces the named completed test file'
 replacement=blocks(current_tap);assert counts_of(replacement.values())==observed['counts']
 assert set(replacement)<=set(selected)
 for name,value in replacement.items():
  replaced_old_count+=counts_of([selected[name]])['tests'];selected[name]=value;replaced.append(name)
 for r in current_plan['test_sources']:latest_sources[r['path']]=r
summary={'status':'passed','counts':counts_of(selected.values()),'actual_model_calls':0,'source_unchanged':True}
assert summary['counts']['fail']==0 and summary['counts']['tests']==summary['counts']['pass']
assert summary['counts']['tests']==142 and base_summary['counts']=={'tests':142,'pass':105,'fail':37,'cancelled':0,'skipped':0,'todo':0}
assert replaced_old_count==61 and loaded[-1][1]['counts']['pass']==61
plan={**plan,'test_sources':list(latest_sources.values())}
for r in plan['runtime_sources']:
 b=Path(r['record_ref']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes']
for r in plan['test_sources']:
 b=(D/r['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes']
tap=''.join(selected.values());ids=sorted(set(re.findall(r'\bT\d{2}\b',tap)));assert ids==['T'+str(i).zfill(2) for i in range(1,31)],ids
pres=json.loads((H/'preservation-after.json').read_text('utf-8'));assert pres['status']=='passed' and pres['changed']==0
total=summary['counts']['tests'];originals=pres['unique_files_checked'];runtime_count=len(plan['runtime_sources'])
def put(path,text):
 with path.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
def ref(p):
 b=p.read_bytes();return {'path':p.relative_to(W).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
data={'status':'passed','scope':'local_authored_simulation_only','verification_method':'latest_result_per_test_file_after_preserved_test_fixture_correction','test_files':8,'node_test_counts':summary['counts'],'specification_ids':ids,
      'runtime_files_checked':runtime_count,'latest_test_sources_match_executed_versions':True,'production_source_changed_between_runs':False,
      'test_fixture_changed_between_runs':['tests/hold-evidence.test.mjs'],'original_files_checked':originals,'original_files_changed':0,
      'execution_summaries':[ref(p/'summary.json') for p in proofs],'plans':[ref(p/'plan.json') for p in proofs],'raw_taps':[ref(p/'stdout.tap') for p in proofs],
      'preserved_full_run_counts':base_summary['counts'],'replaced_test_roots':replaced,'unaffected_full_run_tests':base_summary['counts']['tests']-replaced_old_count,
      'repeated_test_file_counts':loaded[-1][1]['counts'] if len(loaded)>1 else None,
      'actual_model_calls':0,'live_environment_probe_calls':0,'actual_evaluation_cases':0,'historical_trial_regraded':False,'closed_trial_restarted':False,
      'original_trial':{'attempted':30,'scheduled':156,'valid':29,'invalid':1,'unavailable':0,'not_run':126},
      'automatic_semantic_truth_proved':False,'user_meaning_approval_added':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
put(H/'local-verification-v01.json',json.dumps(data,ensure_ascii=False,indent=2)+'\n')
rows=[
 ('T01–T03','routing-contract / routing-adapters','단일 값·결정 불가·복합 부분 응답. 후보·기준선에서 원문 1회 전달, 미응답·미결정 유지.'),
 ('T04','routing-contract','D15 후보와 기준선의 실제 질문·같은 A01을 별도 모의 판정으로 검사. 과거 결과를 재평가하지 않음.'),
 ('T05–T08','routing-contract','예시/필수 항목의 의미 미확정, 선행 조건, 명시적 비적용, 중복 전달 방지. 항목 응답과 분해 불확실성 분리.'),
 ('T09–T12','routing-contract / routing-provider / routing-adapters','이미 도착한 자료 인용, 미래 답변·순환·허위 인용·집계 모순 거부, 배치 미확정 때 전체 전달 차단.'),
 ('T13–T14','controller','후보 보류 후 새 독립 항목만 진행, 마지막 기준선 보류는 end. unavailable/not_run 유지.'),
 ('T15','hold-evidence','H01–H12 각각 누락·failed·unknown의 36개 변형을 거부. 거절 증거와 stop 결정을 검사.'),
 ('T16–T17','controller / binding','충돌·순번 모호·위반·실제 중지/취소·승인 철회·소스 변경 차단. 저장한 보류 근거가 Worker 대기 중 바뀌어도 다음 역할 호출 차단.'),
 ('T18–T19','hold-evidence / cleanup-evidence','늦은 답변·고아 참조·일정 누락·역할 순서·Worker 결합·전송 종료/정리 원본 불일치 거부. live 모양 정리 자료도 작성된 가상 자료이며 실제 환경 검증 아님.'),
 ('T20–T21','controller','제품 waiting_user/원출력 clarifying와 wrapper on_hold 구분. 다음 대화의 과거 상태 전파 차단.'),
 ('T22–T23','controller / report-integrity','실패→보류→실패 1→1→2, 실패→정상→실패 1→0→1. 정상 초기화 근거가 변하면 이후 일정 인증도 해제.'),
 ('T24–T25','binding / hold-evidence / report-integrity','구 정책·잘못된 다음 항목·닫힌 시험 재개 차단. unavailable 승격, 보고서 의존 파일 누락·사후 변조 거부.'),
 ('T26','routing-contract','인용이 맞아도 의미의 진실까지 자동 확인하지 않음을 검사. 사용자 최종 의미 확인 유지.'),
 ('T27','controller','정상 제품 보류, 최종 품질 위반/미확정 뒤 독립 관측 계속, 일시 전송 실패 계속 유지.'),
 ('T28–T29','binding / hold-evidence','승인 범위·R3-B·구/신 규약 혼합을 차단. 실제 provider/adapter/Worker/실행 entrypoint 연결 검사.'),
 ('T30','binding','지정 검사 파일 누락·빈 검사·중간 종료를 실행기가 실패 처리. 음성 검사의 예상 차단을 검증.'),
]
coverage='# 로컬 검사 대응표 0.1\n\n'
coverage+=f'**8개 파일의 최종 로컬 검사 결과 {total}/{total} 통과. 종합 검사와 수정한 파일의 재검사를 파일별로 취합했다. T01–T30은 30개 명세 ID이며, 반복 변형과 하위 검사를 포함한 최종 검사 개수는 {total}개다. 모델 실제 평가 0건.**\n\n'
coverage+='| 명세 | 실행 파일(모두 tests/*.test.mjs) | 확인한 경계 |\n|---|---|---|\n'
coverage+='\n'.join('| '+' | '.join(r)+' |' for r in rows)+'\n\n'
coverage+='정상·오류 응답을 사람이 작성한 가상 검사다. 전체 흐름은 실제 로컬 제어기·provider·adapter·검증기·검사 Worker·보고서를 거치지만, 모델 응답은 모의 자료다. 자연어 판단 일관성·정확성과 실제 전송 정리는 별도 검증 대상이다.\n\n'
coverage+='실행 요약: '+', '.join('`'+(p/'summary.json').relative_to(W).as_posix()+'`' for p in proofs)+'. 각 원기록의 plan.json·stdout.tap·stderr.txt는 변경하지 않았다. 취합 방법과 이전 실패 수는 local-verification-v01.json에 구분했다.\n'
put(H/'CHECK-COVERAGE-v01.md',coverage)
result=f'''# 복합 답변 연결·독립 평가 계속 조건 적용 결과 0.1

**M1 미완료 · 기존 실제 평가 30/156건 시도(유효29·무효1·관측 불가0·미실행126) · 파일별 최종 로컬 결과 취합 {total}/{total} 통과 · 추가 모델 평가 0건.**

[적용 내용](APPLIED-v01.md), [독립 코드 검토](REVIEW-v01.md), [검사 대응표](CHECK-COVERAGE-v01.md), [검사 집계](local-verification-v01.json), [원본 보존 확인](preservation-after.json).

## 완료한 범위

별도 `wholeflow-routing-boundary-proposal-v01` 폴더에 프롬프트·검증기·후보/기준선 답변 연결·평가 제어기·검사 Worker·보고서·향후 실행 entrypoint를 적용했다. 응답 범위와 결정 완료를 구분하고, H01–H12로 인증된 semantic_scope 연결 보류만 다음 고정 독립 항목으로 넘긴다. 실제 실행 권한은 만들지 않았다.

8개 검사 파일에서 마지막으로 확인한 결과를 취합하면 성공 {total}, 실패0, 취소0, 건너뜀0, todo0이다. 전체 실행과 수정한 파일의 재실행을 구분해 보존했다. 런타임 의존 파일 {runtime_count}개는 두 실행 사이 변경이 없고, 나머지 7개 검사 파일과 수정한 파일 각각의 최종 지문도 확인했다. 기존 원본 {originals:,}개는 변경0이다. 이 통과는 모의 자료를 사용한 로컬 코드 검증이며 실제 에이전트 의미 정확성의 통과가 아니다.

## 검토 중 발견해 고친 문제

- 이미 도착한 자료를 연결할 때도 선택 자료의 인용을 유지하도록 맞췄다.
- 질문 분해의 불확실성이 확정된 선행 응답을 지우지 않도록 항목 상태와 배치 연결 여부를 분리했다.
- 고정 원장·일정, 실제 역할 순서, 소유 Worker와 전송 종료·정리 원본, 앞선 실패 횟수 근거를 결합했다.
- 보류 인증 실패에도 rejected/stop 기록을 보존하고, 무효 원본과 확보 불가를 구분했다.
- 저장한 보류 증거·일정 결정을 Worker 대기 후와 다음 역할 호출 직전에 재확인한다.
- 보고서의 현재 품질과 과거 기록 품질을 분리했다. 정상 초기화 근거가 훼손되면 그 초기화에 의존한 일정 인증도 유지하지 않는다.
- 최종 보고서 검사에서 원래 관측·전송 실패·보류의 필수 의존 파일을 빠뜨릴 수 없게 했다. 저장 뒤 바뀐 파일도 최종 동기 검사에서 차단한다.
- 향후 실행 사본의 보고서 참조 경로와 닫힌 시험 재개 금지 필드를 바로잡았다.

## 실패·중단 기록 보존

초기 controller-first-01은 동작 검사 13개가 통과했지만 출력 형식을 TAP로 고정하지 않아 실행기가 완료 집계를 읽지 못했다. 해당 묶음 결과는 failed로 보존하고 실행기에 `--test-reporter=tap`를 명시했다.

첫 종합 검사 final-local-01은 정상 보류→다음 독립 평가 흐름을 확인한 뒤, 독립 검토에서 추가 결함이 발견되어 끝나기 전에 중단했다. review-stop.json, 미완료 failed 집계, 실행 출력은 그대로 남겼다. 확인된 코드 결함과 누락 검사를 보완한 뒤 새 폴더에서 다시 검사했다. 초기 routing RED/수정 검증 기록과 기존 실패 결과도 보존했다.

종합 검사 final-local-02는 142개 중 105개 통과·37개 실패로 보존했다. H01–H12의 36개 변형 검사에서 저장 이름에 대문자를 넣어 허용 규칙에 걸렸고, 그 상위 묶음 1개도 실패로 집계됐다. 의도한 H 조건 검사 전에 생긴 검사 자료 오류다. 실패 당시 검사 파일도 별도 보존한 뒤 이름만 소문자로 고쳤다. 실행 코드는 변경하지 않았다.

수정한 파일은 final-local-03에서 61/61개가 통과했다. 나머지 7개 파일의 81개 통과와 합쳐 최종 142/142개를 확인했으며, 전체142개를 다시 실행했다고 표시하지 않는다. 두 실행의 원출력과 실패 집계는 그대로 유지했다. 기존 D15 재판정이나 닫힌156건 시험에 결과를 추가하지 않았다.

## 남은 작업과 재개 조건

1. 실제 평가를 시작하려면 새 정책·소스 지문을 사용하는 별도 계획/권한과 기존 8역할 로컬 증명 규약을 연결해야 한다. 이번 로컬 요약을 기존 실제 실행 권한 대신 사용하지 않는다.
2. 그 준비가 끝난 후 현재 환경·전송 경로를 별도로 사전검사해야 한다. 이번에는 실제 환경 probe와 모델 평가를 하지 않았다.
3. 실제 재평가에서는 부분 답변 연결, 제품의 미결정 유지, 인증된 보류 뒤 독립 진행을 함께 관측한다. 새 실험을 고정하고 기존 닫힌 시험의 미실행126건에 덧붙이지 않는다.
4. 자연어 항목 분해·인용의 의미 적절성·반복 일관성, 새 독립 자료 일반화와 필요한 사용자 의미 확인은 미완료다. 이번 로컬 통과만으로 AC01–AC08 또는 M1 전체 완료를 선언하지 않는다.

비용·사용량 최적화는 완료 기준을 대신하지 않는다. 일관성 → 정확성 → 비용관리 순서를 유지한다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
'''
put(H/'RESULT.md',result)
put(H.parent/'START-HERE-v113.md',f'''# M1 재개 안내 11.3 — 복합 답변 연결·계속 조건 로컬 적용

**M1 미완료 · 기존 실제 평가 30/156건 시도: 유효29·무효1·관측 불가0·미실행126 · 파일별 최종 로컬 결과 취합 {total}/{total} 통과 · 추가 모델 평가0건.**

[이번 결과](m1-completion-continuation-v15/RESULT.md) → [적용 규칙](m1-completion-continuation-v15/APPLIED-v01.md) → [검사 대응표](m1-completion-continuation-v15/CHECK-COVERAGE-v01.md).

새 구현은 `ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-routing-boundary-proposal-v01`이다. 부분 응답과 결정 완료를 분리하고, 증거가 모두 확인된 의미 범위 연결 보류만 다음 고정 독립 평가로 넘긴다. 보류를 제품 정상 완료나 품질 성공으로 세지 않는다. 거절·중단 기록, 원본 {originals:,}개, R3-B와 기존 한정 승인 범위를 보존했다.

다음 권고는 이 적용본의 새 실제 평가 준비 자료와 8역할 로컬 증명을 연결하는 것이다. 그 다음 현재 환경·전송 사전검사를 거쳐 별도 고정 평가를 시작해야 한다. 이번에는 실제 평가 계획/권한을 만들지 않았으며, live probe와 모델 재평가도 하지 않았다. 기존 닫힌 시험은 재개하거나 재판정하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 자동 검사 통과·AI 잠정 의미 판단·사용자 최종 확인을 구분한다.
''')
print(json.dumps({'status':'written','local_tests_passed':total,'originals_preserved':originals,'actual_model_calls':0}))

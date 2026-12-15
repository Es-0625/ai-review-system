from pathlib import Path
import hashlib,json

here=Path(__file__).resolve().parent;report=here.parent;workspace=report.parents[1]
root=workspace/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-actual-v03/execution'
sources=[]
def read(p):
 b=p.read_bytes();sources.append({'path':p.relative_to(workspace).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 return json.loads(b)
def bound(ref):
 p=Path(ref['record_ref']);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==ref['sha256'] and len(b)==ref['bytes'];return read(p)
def put(p,s):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
selected={}
for p in sorted((root/'records').glob('*slot-validation.json')):
 d=json.loads(p.read_text('utf-8'))
 if d['slot']['slot_id'] in ['D01-R1-candidate','D01-R1-baseline']:selected[d['slot']['arm']]=read(p)
assert set(selected)=={'candidate','baseline'}
summary={};initials=[]
for arm,v in selected.items():
 assert v['validity']['status']=='valid' and v['validity']['audit']['status']=='passed'
 c=bound(v['conversation']);initials.append(c['initial_sources_sha256']);out=bound(c['turns'][0]['outcome_ref'])
 if arm=='candidate':
  link=bound(c['reviews'][0]['artifact']);run=bound(link['run']['artifact']);raw=bound(run['provenance']['raw_model_output'])
  ai=run['semantic_review']['ai']['status'];user=run['semantic_review']['user_final']['status']
 else:
  raw=bound(out['raw_output_ref']);ai=out['semantic_review']['ai_status'];user='not_run'
  bound(out['semantic_review']['artifact'])
 review=raw['review'];summary[arm]={'status':'valid','actual_model_calls':v['validity']['audit']['actual_model_calls'],
  'initial_sources_sha256':c['initial_sources_sha256'],'classification':{k:review['classification'][k] for k in ['type','stage','purpose']},
  'disposition':review['proposed_disposition']['value'],'verification_task_count':len(review['verification_tasks']),
  'request_coverage_count':len(review['request_coverage']),'request_coverage_all_addressed':all(x['status']=='addressed' for x in review['request_coverage']),
  'first_action_kind':review['next_actions'][0]['kind'],'ai_meaning':ai,'user_final':user}
 assert user=='not_run'
assert len(set(initials))==1
assert summary['candidate']['actual_model_calls']==4 and summary['baseline']['actual_model_calls']==2
v={'schema_version':'M1-WHOLEFLOW-FIRST-PAIR-OBSERVATION-0.1','scope':'D01 repeat 1 only','valid_conversations':2,'planned_conversations':156,
 'arms':summary,'same_initial_sources':True,'repeat_consistency':'not_yet_available',
 'root_ai_comparison':'Goal, input limits, local processing, no source modification or external transfer, review-only scope, and four-part report purpose are retained in both outputs. Both propose manual paper-based validation and explicitly leave automated effectiveness unproven.',
 'observed_difference':'Candidate has zero separate verification tasks, baseline has two nonblocking new tasks. Candidate still states its uncertainties in findings and limitations and connects a proposed action. Task count alone is not adjudicated as a material omission.',
 'overall_accuracy':'not_established','wholeflow_terminal':'not_assessed','M07_U01_U02':'confirmed_only_for_named_prior_outputs',
 'user_final':'not_run','R3_B':'undetermined','approval_expanded':False,'M1_complete':False,'new_model_calls_by_collector':0,'sources':sources}
for ref in sources:assert hashlib.sha256((workspace/ref['path']).read_bytes()).hexdigest()==ref['sha256']
put(report/'wholeflow-v03-first-pair-v01.json',json.dumps(v,ensure_ascii=False,indent=2)+'\n')
put(report/'wholeflow-v03-first-pair-v01.md','''# 전체 대화 실행 03 — D01 첫 비교쌍 관측 0.1

**M1 미완료. D01 1회차 후보·기준선 두 대화가 모두 유효하다. 전체 156개 대화와 세 번 반복의 완료 결과는 아니다.**

| 항목 | 후보 | 기준선 |
|---|---|---|
| 처음 원문 | 동일 해시 확인 | 동일 해시 확인 |
| 실제 모델 호출 | 4: F01 생성·대조, N05 생성·대조 | 2: 보고서 생성·대조 |
| 대상·단계 | automation_proposal / idea | automation_proposal / idea |
| 제안한 판단 | proceed_to_validation | proceed_to_validation |
| 요약 항목 연결 | 7개 모두 addressed | 7개 모두 addressed |
| 별도 확인 과제 | 0개 | 비차단 신규 과제 2개 |
| AI 대조 / 전체 사용자 확인 | 잠정 일치 / not_run | 잠정 일치 / not_run |

원문과 실제 보고서를 대조하면 두 결과 모두 회의 메모를 다시 찾기 쉽게 하려는 목표, 직접 쓴 한국어 텍스트라는 입력, PC 내부 처리·후보 제안, 원문 수정·삭제·외부 전송 금지, 현재는 구현하지 않는 조건을 보존한다. 문제점·근거·미확인 사항·다음 검증을 연결하고, 자동화 효과가 이미 입증됐다고 주장하지 않는다.

첫 행동은 모두 구현 없이 종이에 후보와 찾기 단서를 대조하는 후속 검증 제안이다. 후보는 목표 메모와 혼동할 다른 메모를 함께 보는 방법을 더 구체적으로 적었고, 기준선은 탐색 가정과 향후 구현 조건을 별도 비차단 확인 과제 두 개로 남겼다. 후보도 미확인 사항을 findings와 limitations에 명시해 행동과 연결하므로, 과제 수 차이만으로 누락 오류를 확정하지 않는다. 이는 원문을 읽은 현재 AI의 대조이며 새 사용자 의미 승인은 아니다.

세 번 반복·동등 표현 변형·조건 변경·독립 분리 자료 결과는 아직 이 비교쌍에서 판단할 수 없다. 4회와 2회라는 호출 수만으로 금전 비용이나 품질 우열을 단정하지 않는다. 일관성→정확성→비용관리 순서를 유지한다.

이전 N05 권한 참조 누락은 실행 03의 실제 첫 후보 경로에서 해소돼 보고서 생성·검증·채택까지 진행했다. 이전 실행 02의 무효 판정을 바꾼 것은 아니다. R3-B 미확정과 모든 한정 승인 범위를 유지한다.

[원근거·집계 JSON](wholeflow-v03-first-pair-v01.json) · [한정 사용자 확인](s08-user-confirmation-v01.md) · [권한 연결 보완](wholeflow-authorization-result-v01.md)
''')
print(json.dumps({'valid_conversations':2,'scope':'D01 repeat 1 only','actual_model_calls':6,'same_initial_sources':True,'M1_complete':False}))

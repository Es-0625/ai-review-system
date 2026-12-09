from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
d=read('comparison-validation.json');q=read('display-diagnosis.json');dev=read('development-validation.json');sem=read('semantic-review.json');m=read('agent-execution-manifest.json')
assert m['status']=='completed' and m['completed_calls']==16
yn=lambda x:'통과' if x else '실패'
rows=[]
for r in d['results']:
 a=r['c4_summary_assessment'] or {}
 rows.append(f"| {r['case'].upper()} | {r['criterion_statuses']['C4']} | {' / '.join(x['status'] for x in a.get('direct_checks',[]))} | {' / '.join(x['status'] for x in a.get('dependencies',[]))} | {a.get('application_status','미출력')} | {r['decision']} | {str(r['readiness']['validation_plan']['ready']).lower()} / {str(r['readiness']['implementation_prompt']['ready']).lower()} | {yn(r['validation_pass'])} |")
table='| 사례 | C4 직접 상태 | 월 원가·초기 비용·지원·예약 수 | 품질 의존성 | 적용 상태 | 최종 판단 | 검증 계획 / 구현 준비 | 전체 자동 검사 |\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
stats=f'''- 실제 출력 {d['output_count']}개: 조정 계획 2, 독립 검토 12, 취합 2. 각 사례 한 번이며 보완 재호출·사후 원본 보정은 하지 않았다.
- C4 검토·취합의 추가 검사 {d['c4_checks_pass_count']}/4, 실제 보고서 전달 {d['validation_handoff_pass_count']}/2, 확인 필드 {d['validation_receipt_pass_count']}/2 통과.
- 검색 수치 {q['numeric_fields_pass_count']}/{q['entry_count']}, 근거·단위·방법 {q['identity_units_methods_pass_count']}/{q['entry_count']}, 정확한 표시 {q['display_pass_count']}/{q['entry_count']} 일치. 수치 묶음 {d['quality_groups_pass']}/{d['quality_group_count']} 통과, 끝 마침표만 다른 항목 {q['trailing_period_only_mismatches']}개.
- 필수 시간 계산 {d['required_time_pass_count']}/6 통과, 선택 이유 {d['selection_reason_count']}개. 분류·기준 상태·판단·준비 및 C4 분리 상태의 사후 기대 대조 일치: {str(d['all_oracle_checks_pass']).lower()}.
- 실제 입력 {d['actual_input_contract_matches']}/16개가 동결 작성기와 일치했다. 이전 {d['preservation']['prior_count']}개 파일 보존 {str(d['preservation']['prior_unchanged']).lower()}, 동결 {d['preservation']['frozen_count']}개 파일 보존 {str(d['preservation']['frozen_unchanged']).lower()}.
- 별도 개발 시험 {dev['pass_count']}/{dev['tests']} 통과. 개발 시험과 실제 에이전트의 판단 정확성은 별개다.'''
remaining='\n'.join(f'{i}. {v}' for i,v in enumerate(sem['remaining'],1))
sources=['| 사례 | 계획 | 독립 검토 | 취합 | 실제 전달 검사 | 최종 검사 |','|---|---|---|---|---|---|']
for c in ['a','b']:
 reviews=' · '.join(f'[C{i}](case-{c}/outputs/02-C{i}.json)' for i in range(1,7))
 sources.append(f'| {c.upper()} | [계획](case-{c}/outputs/01-plan.json) | {reviews} | [취합](case-{c}/outputs/03-synthesize.json) | [보고서](case-{c}/review-validation.json) | [검사](case-{c}/validation-all.json) |')
text=f'''# 개정 0.8 — C4 직접 조건과 품질 의존성 분리

2026-11-10, Asia/Seoul. 프롬프트 0.8, 출력 스키마 0.5. A/B 원문·관측·기준·역할과 context_version 4는 0.7과 동일하다.

{sem['summary']}

## 실제 A/B 각 1회 결과

{table}

{sem['interpretation']}

{sem['self_check_observation']}

## 보완한 내용

공통 c4_policy가 C4의 네 직접 조건과 C3 검색 품질 의존성을 정의한다. 직접 상태는 비용·지원·예약 수의 원문 재계산을 따르고, 적용 상태는 직접 상태와 의존성을 함께 고려한다. 품질 미확정은 C4 직접 상태를 낮추지 않으면서 최종 진행을 막는다. 기존 coverage 기반 준비 조건과 검증 보고서 전달은 유지한다. 유효한 C4의 c4_assessment는 취합에 그대로 보존하고 무효 C4는 null로 표시한다.

[공통 계약](protocol-v08.json), [실행 지침](protocol-v08.md), [C4 검증기](c4-checks.mjs), [단계 검증기](stage-validator.mjs), [설계·계획](design-v08.md).

## 시험과 관측의 구분

{stats}

직접 기준 미달·자료 부족과 품질만 미달·충돌·누락인 사례를 별도로 시험했다. 의존성이 없는 정책과 있는 정책, 잘못된 상태·순서·중복·추가 필드, 행·범위·통화 오류, 초기 합계 충돌, 원본을 따르지 않는 취합, 미확정 적용 상태의 진행 주장과 무효 C4의 null 처리도 확인했다. 이들은 개발용 입력이며 실제 모델의 추가 실행으로 세지 않는다. 예전 B의 품질 의존성 때문에 C4 직접 상태를 낮추는 행동은 단계 회귀 시험에서 거부한다.

[개발 시험](development-validation.json), [전체 로그](regression-tests.txt), [C4 개발 기록](c4-development.md), [명세 검토](spec-review.md), [코드 검토](code-review.md), [개발·실행 기록](runtime-notes.md).

{'\n'.join(sources)}

[전체 집계](comparison-validation.json), [표시 대조](display-diagnosis.json), [입력 대조](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [별도 의미 검토](manual-review.md), [문서·보존 확인](document-verification.json).

## 남은 보완점

{remaining}

제3 사례와 실제 서비스 구현은 실행하지 않았다. 다음 사례의 입력은 [기존 준비 목록](../2026-11-03-01/next-case-preparation.md)의 상세 구현 명세·실행 자료·환경·수용 기준이며, 이전 시점의 목록을 수정하지 않고 현재 0.8 계약에 맞춰 준비해야 한다.

## 로컬 재확인

Node.js와 Python을 사용한다. 다음 명령은 검사를 갱신하며 모델을 다시 호출하거나 원본 응답을 고치지 않는다. 동결 뒤 setup/prepare/init/freeze를 다시 실행하지 않는다.

```powershell
Set-Location '{ROOT.as_posix()}'
python -X utf8 run-development-checks.py
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```
'''
(ROOT/'README.md').write_text(text,encoding='utf-8')
section=f'''## 22. 개정 0.8: C4 직접 조건·의존성 분리 후 A/B 각 1회 실행

2026-11-10. 13.17절의 규약을 동결한 뒤 조정 배정 → 여섯 독립 검토 → 실제 검사 보고서 전달 → 취합을 A/B 각각 한 번 실행했다. 0.7의 C4 편차와 이전 원본은 보존했다.

{sem['summary']}

{table}

{sem['interpretation']}

{sem['self_check_observation']}

{stats}

전체 원본과 [0.8 실행 기록](ai-review-runs/2026-11-10-02/README.md), [자동 검사 집계](ai-review-runs/2026-11-10-02/comparison-validation.json), [별도 의미 검토](ai-review-runs/2026-11-10-02/manual-review.md), [개발·실행 문제](ai-review-runs/2026-11-10-02/runtime-notes.md)에 근거를 남겼다. 개발 표본을 모델 표본으로 계산하거나 실패 원본을 수정해 통과로 만들지 않았다.

남은 보완점:

{remaining}

제3 사례와 실제 구현은 미실행이다. 다음 사례에는 판단 범위·수용 기준·상세 구현 명세·실행 가능한 문서/질의/정답/평가 자료·구체 환경과 명령을 제공하고 실제 제공 상태부터 확인해야 한다.


'''
(ROOT/'main-result-section.md').write_text(section,encoding='utf-8')
print(json.dumps({'written':['README.md','main-result-section.md'],'full_validation_pass':d['all_validation_pass']},ensure_ascii=False))

"""Report actual collected outcomes; manual semantic review is a separate required input."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
d=read('comparison-validation.json');q=read('display-diagnosis.json');dev=read('development-validation.json');sem=read('semantic-review.json');m=read('agent-execution-manifest.json')
assert m['completed_calls']==16 and m['status']=='completed' and d['output_count']==16
yn=lambda b:'통과' if b else '실패'
rows=[];quality=[]
for r in d['results']:
 rows.append(f"| {r['case'].upper()} | {' + '.join(r['target_types'])} | {' / '.join(r['criterion_statuses'].values())} | {r['decision']} | {str(r['readiness']['validation_plan']['ready']).lower()} / {str(r['readiness']['implementation_prompt']['ready']).lower()} | {r['source_validation_status']} | {yn(r['validation_receipt_check']['pass'])} | {yn(r['validation_pass'])} |")
 for n in r['quality_calculations']:quality.append(f"| {r['case'].upper()} | {n['source_ref']}/{n['arm']} | {n['numerator']} / {n['denominator']} | {n['rate']} |")
table='| 사례 | 분류 | C1·C2·C3·C4·C5·C6 | 판단 | 검증 계획 / 구현 준비 | 취합에 전달한 검사 | 확인 필드 검사 | 최종 전체 검사 |\n|---|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
numbers='| 사례 | 근거 / 방식 | 검색 정답 / 전체 과제 | 정답률(0–1) |\n|---|---|---|---|\n'+'\n'.join(quality)
stats=f'''- 실제 출력 {d['output_count']}개: 계획 2, 독립 검토 12, 취합 2. 각 사례 한 번이며 개발 담당자·fixture는 실험 표본에 합산하지 않았다.
- 검색 계산의 분자·분모·정답률 {q['numeric_fields_pass_count']}/{q['entry_count']}, 근거·대상·단위·방법 {q['identity_units_methods_pass_count']}/{q['entry_count']}, 정확한 표시 {q['display_pass_count']}/{q['entry_count']} 일치. 끝 마침표만 다른 항목 {q['trailing_period_only_mismatches']}개.
- 검토·취합의 수치/표시 묶음 {d['quality_groups_pass']}/{d['quality_group_count']} 통과. 보고서의 실제 입력·검사·해시 대조 {d['validation_handoff_pass_count']}/2, 취합 확인 필드 대조 {d['validation_receipt_pass_count']}/2 통과.
- 선택 이유 {d['selection_reason_count']}개, 필수 시간 계산 {d['required_time_pass_count']}/6 통과. 기존 분류·기준 상태·판단·준비 값의 사후 기대 대조 일치: {str(d['all_oracle_checks_pass']).lower()}.
- 실제 입력 {d['actual_input_contract_matches']}/16개가 동결 작성기와 일치했다. 이전 {d['preservation']['prior_count']}개 파일 보존 {str(d['preservation']['prior_unchanged']).lower()}, 동결 {d['preservation']['frozen_count']}개 파일 보존 {str(d['preservation']['frozen_unchanged']).lower()}.
- 개발 시험 {dev['pass_count']}/{dev['tests']} 통과. 코드 시험과 실제 에이전트의 지침 준수·근거 판단은 별도의 확인 결과다.'''
remaining='\n'.join(f'{i}. {s}' for i,s in enumerate(sem['remaining'],1))
readme=f'''# 개정 0.7 — 표시 형식과 실제 검증 결과 전달

2026-11-10, Asia/Seoul. 프롬프트 0.7, 출력 스키마 0.4. A/B 원문·관측·수용 기준·역할과 context_version 4는 0.6과 동일하다.

{sem['summary']}

## 실제 A/B 각 1회 결과

{table}

검증 보고서의 passed는 계획·검토의 지원된 자동 검사가 통과했다는 뜻이다. 근거가 모든 기준을 충족한다는 판단이나 구현·출시 승인과 구분한다. summary_status=not_yet_validated는 취합 생성 시점의 상태이며, 그 이후의 실제 최종 검사 결과는 표의 마지막 열에 기록했다.

{numbers}

{sem['interpretation']}

{sem['self_check_observation']}

## 보완한 규약과 연결

- 두 display_templates 문자열을 프롬프트와 렌더러가 직접 공유한다. 설명문 구두점을 템플릿에 섞지 않고 끝 마침표·앞뒤 공백·줄바꿈을 금지한다. 모델 원본의 표시를 사후 생성하거나 보정하지 않는다.
- 작성기가 실제 reviews 검사를 실행한 뒤 상태·오류·23개 원본/입력/설정 파일 해시가 담긴 review_validation을 취합에 전달한다. 최종 검사는 현재 원본과 새 검사 결과로 이 보고서를 다시 대조한다.
- 취합의 validation_receipt는 실제 보고서의 상태·해시·유효/무효 ID·오류와 계획/검토 범위만 확인한다. 취합 자체의 미래 통과 주장을 막고 중복 자체 점검 필드를 금지한다. 무효 원본은 그대로 보존하고 기존 형식 오류 coverage 규칙을 적용한다.

[공통 계약](protocol-v07.json), [실행 지침](protocol-v07.md), [수치 검사](quality-checks.mjs), [전달 검사](handoff-validation.mjs), [전체 단계 검사](stage-validator.mjs), [설계·계획](design-v07.md).

## 시험·관측의 구분

{stats}

개발 시험은 기존 356개에 표시/헤더 10개, 검증 보고서·확인 66개, 단계 연결 6개, builder 실패 전달/ID 혼동 3개를 더했다. 정상·계산 불가 표시, 구두점과 공백 오류, 0.6 원본 실패 보존, 보고서/해시/ID/오류 변조, 검증 미제공, 취합의 조기 통과 주장과 무효 결과 채택을 시험했다. 실제 오류가 있는 개발 검토를 작성기에 넣었을 때 failed 보고서가 전달되고, 올바른 실패 설명은 수용해도 전체 실패는 유지되는 경로를 확인했다. 이 실패 경로의 취합은 개발용 구조 투영이며 실제 모델 실행으로 세지 않는다.

명세·코드 검토에서 남은 버전 문구와 잘못된 원본 assignment_id를 다시 신뢰하는 두 선택 경로를 발견했다. 동결 전에 실패 시험을 보존하고 수정했다. [사전 명세 검토](spec-review.md), [사전 코드 검토](code-review.md), [개발·실행 문제 기록](runtime-notes.md), [개발 시험 JSON](development-validation.json), [전체 TAP 로그](regression-tests.txt).

[전체 비교](comparison-validation.json), [표시·수치 대조](display-diagnosis.json), [입력 계약 확인](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [별도 의미 검토](manual-review.md), [문서·보존 검사](document-verification.json).

| 사례 | 계획 원본 | 독립 검토 원본 | 실제 전달 검사 | 취합 원본 | 최종 검사 |
|---|---|---|---|---|---|
| A | [계획](case-a/outputs/01-plan.json) | [C1](case-a/outputs/02-C1.json) · [C2](case-a/outputs/02-C2.json) · [C3](case-a/outputs/02-C3.json) · [C4](case-a/outputs/02-C4.json) · [C5](case-a/outputs/02-C5.json) · [C6](case-a/outputs/02-C6.json) | [보고서](case-a/review-validation.json) | [취합](case-a/outputs/03-synthesize.json) | [검사](case-a/validation-all.json) |
| B | [계획](case-b/outputs/01-plan.json) | [C1](case-b/outputs/02-C1.json) · [C2](case-b/outputs/02-C2.json) · [C3](case-b/outputs/02-C3.json) · [C4](case-b/outputs/02-C4.json) · [C5](case-b/outputs/02-C5.json) · [C6](case-b/outputs/02-C6.json) | [보고서](case-b/review-validation.json) | [취합](case-b/outputs/03-synthesize.json) | [검사](case-b/validation-all.json) |

## 남은 보완점

{remaining}

이전 [제3 사례 입력 준비 목록](../2026-11-03-01/next-case-preparation.md)은 0.6 시점 기록으로 보존한다. 이번에는 제3 사례를 구성·실행하거나 최종 구현 프롬프트를 작성하지 않았다.

## 로컬 재확인

Node.js와 Python이 필요하다. 다음 명령은 검사 결과를 갱신하며 모델을 재호출하거나 원본 응답을 바꾸지 않는다. 동결 뒤 setup/prepare/init/freeze를 다시 실행하지 않는다.

```powershell
Set-Location '{ROOT.as_posix()}'
python -X utf8 run-development-checks.py
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```
'''
(ROOT/'README.md').write_text(readme,encoding='utf-8')
section=f'''## 21. 개정 0.7: 표시 형식과 검증 결과 전달 보완 후 A/B 각 1회 실행

2026-11-10. 13.16절의 규약을 동결한 뒤 A/B를 각각 새 조정 배정 → 여섯 독립 검토 → 취합으로 한 번씩 실행했다. 0.6 원본과 실패 기록은 보존했다.

{sem['summary']}

{table}

{stats}

{sem['interpretation']}

{sem['self_check_observation']}

441개 개발 시험에는 실제 실패 전달과 잘못된 원본 ID의 유효 참조·coverage 혼입을 막는 회귀 시험이 포함된다. 사전 명세·코드 검토에서 발견한 버전 문구와 ID 선택 경로는 동결 전에 보완했다. 실제 모델 출력은 재호출·사후 보정하지 않았으며 코드 시험 통과를 에이전트 판단 정확성으로 대체하지 않는다.

전체 원본과 [0.7 실행 기록](ai-review-runs/2026-11-10-01/README.md), [종합 검사](ai-review-runs/2026-11-10-01/comparison-validation.json), [별도 의미 검토](ai-review-runs/2026-11-10-01/manual-review.md), [개발·실행 문제](ai-review-runs/2026-11-10-01/runtime-notes.md)에 근거를 남겼다.

남은 보완점:

{remaining}

제3 사례와 실제 구현은 이번 범위에 포함하지 않았다. 구현 준비가 충분한 다음 사례에는 판단 범위·수용 기준·상세 구현 명세·실행 가능한 문서/질의/정답/평가 자료·실행 환경을 준비하고 실제 제공 여부부터 대조해야 한다.


'''
(ROOT/'main-result-section.md').write_text(section,encoding='utf-8')
print(json.dumps({'written':['README.md','main-result-section.md'],'full_validation_pass':d['all_validation_pass']},ensure_ascii=False))

"""Write reports from collected outcomes and an explicit post-run semantic review."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def read(name):return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))
data=read('comparison-validation.json');dev=read('development-validation.json');sem=read('semantic-review.json');manifest=read('agent-execution-manifest.json');diag=read('display-diagnosis.json')
assert manifest['status']=='completed' and manifest['completed_calls']==16
rows=[];numbers=[]
for r in data['results']:
 ready=r['readiness'];case=r['case'].upper()
 rows.append(f"| {case} | {' + '.join(r['target_types'])} | {' / '.join(r['criterion_statuses'].values())} | {r['decision']} | {str(ready['validation_plan']['ready']).lower()} | {str(ready['implementation_prompt']['ready']).lower()} | {'통과' if r['validation_pass'] else '실패'} |")
 for q in r['quality_calculations']:
  numbers.append(f"| {case} | {q['source_ref']} / {q['arm']} | {q['numerator']} | {q['denominator']} | {q['rate']} | {q['status']} |")
table='| 사례 | 대상 분류 | C1·C2·C3·C4·C5·C6 | 최종 판단 | 검증 계획 준비 | 구현 준비 | 자동 검사 |\n|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
numeric='| 사례 | 근거 / 방식 | 정답 수 | 과제 수 | 정답률(0–1) | 계산 상태 |\n|---|---|---|---|---|---|\n'+'\n'.join(numbers)
counts=f'''- 실제 새 출력 {data['output_count']}개: 조정 계획 2, 독립 검토 12, 취합 2. 개발·검토 담당자와 개발 fixture를 제외했다. 보완 재호출과 원본 사후 수정은 하지 않았다.
- 사후 구성요소 대조에서 분자·분모·정답률 {diag['numeric_fields_pass_count']}/{diag['entry_count']}개, 근거·대상·단위·방법 {diag['identity_units_methods_pass_count']}/{diag['entry_count']}개가 원문 계산과 일치했다. 고정 표시 문자열 일치는 {diag['display_pass_count']}/{diag['entry_count']}개이며, 끝 마침표만 다른 항목은 {diag['trailing_period_only_mismatches']}개다. 이 대조로 원래 검증 실패를 통과로 바꾸지 않았다.
- 수치 검토 묶음 {data['quality_groups_pass']}/{data['quality_group_count']}개 통과, 그 안의 검색 계산 항목 {data['quality_entry_count']}개를 대조했다. 계산 묶음 통과는 해당 출력의 수치·단위·고정 표시·명시적 참조·충돌 목록이 계약과 맞는다는 뜻이다.
- 선택 이유 {data['selection_reason_count']}개, 필수 시간 계산 {data['required_time_pass_count']}/6개 통과. 기존 분류·준비·판단의 출력값 기대 대조 일치: {str(data['all_oracle_checks_pass']).lower()}. 자동 검증 실패가 없는 유효한 전체 실행이라는 뜻은 아니다.
- 동결 작성기와 실제 입력 일치 {data['actual_input_contract_matches']}/16개. 기존 {data['preservation']['prior_count']}개 파일 보존 {str(data['preservation']['prior_unchanged']).lower()}, 동결 {data['preservation']['frozen_count']}개 파일 보존 {str(data['preservation']['frozen_unchanged']).lower()}.
- 개발 시험 {dev['pass_count']}/{dev['tests']}: 기존 형식·분류·준비·시간·비교 131개, 수치 모듈 213개, 단계 연결 12개. 개발 시험 통과를 에이전트 판단 정확성이나 실제 서비스 성과로 계산하지 않는다.'''
remaining='1. '+sem['remaining_observed']+'''
2. **자유 서술 전체의 수치는 자동 검증하지 않는다.** 고정 display와 명시적 수치 참조를 벗어난 오기는 통과할 수 있다. 올바른 참조 옆에 틀린 숫자를 덧붙여도 통과한다는 시험을 포함했다. 모델 지침 준수·별도 의미 검토와 기계 검증의 범위를 구분해야 한다.
3. **입력 마스크 자체의 진실성은 미검증이다.** 실제 반환 문서·질의·정답 원문·평가 로그가 없으므로 재계산이 맞다는 사실을 서비스 검색 품질의 현실 검증으로 확대하지 않는다. identity가 부족하거나 조건이 다른 기록은 자동 충돌 비교 밖이며 의미 검토가 필요하다.
4. **지원 입력 구조가 한정된다.** 현재 E2-A/E2-B의 명시된 마스크 형식을 처리한다. 다른 근거 구조·가중치·제외 과제·다른 지표를 지원한다고 주장하지 않는다. 새로운 입력 형식은 별도 계약과 시험이 필요하다.
5. **각 한 번의 기능 재확인이다.** 반복 일관성·모델 간 차이·장기 신뢰도·실제 운영 비용을 측정하지 않았다. C1–C6은 두 사례의 고정 필수 역할이며 동적 선택의 일반성도 별도다.
6. **구현 준비 true에서 작업 프롬프트까지의 연결은 남았다.** A/B의 구현 입력 제공 상태는 0.5와 같으며 제3 사례는 이번에 실행하지 않았다. 도구 권한 격리와 서비스 구현·출시는 수행하지 않았다.'''
readme=f'''# 개정 0.6 — 검색 수치 검증 보완과 A/B 각 1회 실행

2026-11-03, Asia/Seoul. 프롬프트 **0.6**, 출력 스키마 **0.3**, 사례 context_version **4**. 두 사례의 원문·관측값·수용 기준·제공 상태는 0.5와 동일하다.

{sem['overall']}

## 실제 실행 결과

{table}

{numeric}

위 표는 실제 취합 출력값이며 자동 검사 결과와 함께 읽는다. 서로 충돌하는 근거를 평균하거나 어느 출처가 옳다고 선택하지 않는다. 분류·판단·준비 상태에 대한 별도 의미 검토는 [manual-review.md](manual-review.md)에 있다.

## 바꾼 내용

검토·취합에 quality_calculations와 quality_conflicts를 필수로 추가했다. 근거 ID·방식·대상 과제·분자/분모·단위·계산 방법을 기록하고 원문 성공 마스크에서 다시 계산한다. 계산 불가는 null 값과 이유, 입력 문제로 남기며 오계산·없는 참조·잘못된 표시·충돌 누락은 출력 오류로 구분한다.

고정 display는 원문에서 계산한 값으로 검사하고, 다른 설명에는 [quality:source_ref/arm] 참조를 쓰도록 지시한다. 일반 자연어의 숫자 전체를 해석하는 검증기는 만들지 않았다. 기존 0.5 자연어 오류는 원본을 보존하고 잘못된 56/72 값을 새 구조로 투영한 개발 표본에서 거부되는지 확인했다. 과거 자유 서술을 직접 해석해 잡았다는 뜻은 아니다.

[공통 계약](protocol-v06.json), [공통 지침](protocol-v06.md), [수치 검증기](quality-checks.mjs), [설계·계획](design-v06.md).

## 확인 범위

{counts}

| 요청한 시험 | 확인한 동작 | 개발 시험 결과 |
|---|---|---|
| 정상 계산 | 원문에서 58/72·64/72·70/72를 재계산하고 정상 구조화 출력 수용 | 통과 |
| 실제 56/72 오류 | 이전 오류를 새 구조의 분자·비율·표시에 투영해, 내부적으로 일관된 오답도 원문 대조로 거부 | 통과 |
| 잘못된 분자·분모·정답률 | 원문 불일치, 타입·범위·유한성·허용 오차 위반 거부 | 통과 |
| 단위 불일치·없는 근거 | task/ratio 대신 다른 단위, E2-Z 등 존재하지 않는 참조 거부 | 통과 |
| 충돌 근거 | 출처별 계산과 미해결 충돌을 수용하고 누락·임의 해소·허위 충돌 거부 | 통과 |
| 계산 불가 | 근거·과제·마스크 문제는 input_issues와 null 값으로 구분하고 허위 계산 불가 거부 | 통과 |
| 구조와 설명 불일치 | 잘못된 고정 display는 거부. 표시 밖 자유 서술의 오기는 통과할 수 있음을 별도 시험으로 확인 | 범위 내 통과, 자유 서술은 한계 확인 |
| 기존 정상 출력·시간 | 이전 원본을 보존한 개발용 투영 표본에서 기존 131개 검사를 유지 | 통과 |

위 개발 시험은 코드와 준비된 입력의 동작을 확인한다. 실제 에이전트가 설명문의 표시 형식을 동일하게 해석한다는 보장은 아니며, 이번 14개 검토·취합은 그 경계에서 실패했다.

[개발 시험](development-validation.json), [전체 로그](regression-tests.txt), [수치 개발·한계](quality-development.md), [종합 검사](comparison-validation.json), [표시 실패 진단](display-diagnosis.json), [독립 사후 검토](display-review.md), [입력 계약 대조](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [개발·실행 기록](runtime-notes.md).

독립 검토에서 버전 설명 충돌, 응답 ID에 의한 검사 덮어쓰기, 충돌 정렬 규칙의 지침 누락을 발견했다. 실험 동결 전에 수정하고 회귀 검사 및 [명세 검토](spec-review.md)·[코드 검토](code-review.md)로 재확인했다. 동결 뒤 입력·검증기·원본 응답은 보정하지 않았다.

| 사례 | 계획 원본 | 검토 원본 | 취합 원본 | 전체 검사 |
|---|---|---|---|---|
| A | [계획](case-a/outputs/01-plan.json) | [C1](case-a/outputs/02-C1.json) · [C2](case-a/outputs/02-C2.json) · [C3](case-a/outputs/02-C3.json) · [C4](case-a/outputs/02-C4.json) · [C5](case-a/outputs/02-C5.json) · [C6](case-a/outputs/02-C6.json) | [취합](case-a/outputs/03-synthesize.json) | [검사](case-a/validation-all.json) |
| B | [계획](case-b/outputs/01-plan.json) | [C1](case-b/outputs/02-C1.json) · [C2](case-b/outputs/02-C2.json) · [C3](case-b/outputs/02-C3.json) · [C4](case-b/outputs/02-C4.json) · [C5](case-b/outputs/02-C5.json) · [C6](case-b/outputs/02-C6.json) | [취합](case-b/outputs/03-synthesize.json) | [검사](case-b/validation-all.json) |

## 남은 보완점

{remaining}

## 후속 제3 사례 준비

[필요한 입력과 다음 작업](next-case-preparation.md)에 상세 구현 명세, 실행 가능한 문서·질의·정답·평가 자료, 구체 실행 환경과 명령, 수용 기준을 정리했다. 실제 제공 상태를 대조하고 필수 검토를 마친 뒤 준비 여부를 판단해야 한다. 제3 사례 실행·최종 구현 프롬프트 작성·서비스 구현은 이번에 하지 않았다.

## 로컬 재확인

Node.js와 Python이 필요하다. 아래 명령은 검사·보고 파일만 갱신하고 모델을 재호출하거나 원본 응답을 바꾸지 않는다. 동결 이후 prepare-v06.py, build-run.py init, freeze.py를 다시 실행하지 않는다.

```powershell
Set-Location '{ROOT.as_posix()}'
python -X utf8 run-development-checks.py
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```
'''
(ROOT/'README.md').write_text(readme,encoding='utf-8')
section=f'''## 20. 개정 0.6: 검색 수치 검증 보완과 두 사례 각 1회 실행

2026-11-03. 0.5의 58/72→56/72 오기에서 드러난 공백을 13.15절의 구조화 수치·표시·참조·충돌 규약으로 보완했다. 기존 사례 A/B를 각각 새 조정 계획→여섯 독립 검토→취합으로 실행했다. 프롬프트 0.6/출력 스키마 0.3이며 입력 packet은 0.5의 context_version 4 그대로다.

{sem['overall']}

### 실제 결과와 검증 범위

{table}

{numeric}

{counts}

기존 56/72 오류는 새 구조화 값에 투영한 개발 시험에서 자동 거부했고, 계산 필드는 맞지만 display만 틀린 경우도 거부했다. 기존 자연어 원본을 일반 언어 해석으로 검증한 것으로 주장하지 않는다. 충돌 계산은 각각 맞더라도 근거의 진실성과 현재 진행 여부는 별도 판단이다.

실험 전 명세·코드 검토로 버전 문구 충돌, 응답 criterion_id에 따른 검사 덮어쓰기, 검증기만 알던 충돌 순서 조건을 보완했다. 수정 전 실패와 수정 후 통과를 보존했고 동결 뒤 원본을 보정하지 않았다.

전체 원본과 검사는 [0.6 실행 기록](ai-review-runs/2026-11-03-01/README.md), [종합 검사](ai-review-runs/2026-11-03-01/comparison-validation.json), [별도 의미 검토](ai-review-runs/2026-11-03-01/manual-review.md), [개발·실행 문제](ai-review-runs/2026-11-03-01/runtime-notes.md)에 있다.

### 남은 보완점과 다음 단계

{remaining}

제3 사례의 [준비 입력과 다음 작업](ai-review-runs/2026-11-03-01/next-case-preparation.md)을 정리했다. 실제 입력 제공 여부를 확인하고 검토가 충족되면 요구사항 구체화→최종 실행 프롬프트로 연결한다. 준비 true를 미리 강제하지 않으며 이번에는 제3 사례를 구성·실행하지 않았다.


'''
(ROOT/'main-result-section.md').write_text(section,encoding='utf-8')
print(json.dumps({'written':['README.md','main-result-section.md'],'actual_outputs':data['output_count'],'overall_validation':data['all_validation_pass']},ensure_ascii=False))

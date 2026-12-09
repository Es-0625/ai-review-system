"""Build factual reports after all 48 experimental outputs have been received."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,s):p.write_text(s,encoding="utf-8")
d=read(root/"comparison-validation.json")
assert d["output_count"]==48 and d["sample_count"]==6
results=d["results"]
b=lambda x:str(x).lower()
table="| 실행 | 대상 분류 | C1·C2·C3·C4·C5·C6 | 최종 판단 | 검증 계획 준비 | 구현 준비 | 자동 검사 |\n|---|---|---|---|---|---|---|\n"
for r in results:
 types="제품·서비스 + 기술 시스템" if r["target_types"]==["product_service","technical_ai_system"] else ", ".join(r["target_types"])
 table+=f"| {r['run']} | {types} | {' / '.join(r['criterion_statuses'].values())} | {r['decision']} | {b(r['validation_plan_ready'])} | {b(r['implementation_prompt_ready'])} | {'통과' if r['validation_pass'] else '실패'} |\n"
individual=0;hashes=0
for n in range(1,4):
 for s in ("a","b"):
  v=read(root/f"round-{n}"/f"case-{s}"/"validation-all.json")
  individual+=int(v.get("plan",{}).get("pass",False))+sum(int(x.get("pass",False)) for x in v.get("reviews",[]))+int(v.get("summary",{}).get("pass",False))
  hashes+=sum(x["sha256_unchanged"] for x in v.get("hash_checks",[]))
verdict="이번 6회에서 이전의 대상 분류·구현 준비 값·충돌 후속 확인 형식 편차는 재현되지 않았다." if d["all_validation_pass"] and d["all_primary_oracle_checks_pass"] else "이번 실행에서 남은 불일치가 확인됐다. 원본을 수정하지 않았으며 아래 회차별 결과와 종합 비교의 errors·oracle_checks에 기록했다."
verdict+=" 다만 2A의 C1 보고서에서 정답 수 56/72 오기가 발생했고 취합이 원문 58/72를 재집계해 명시적으로 기각했다. 따라서 A에 충돌이 없으리라는 사전 기대는 2A의 보고서 오류에서 어긋났으며, 형식 통과를 수치 정확성 보장으로 해석할 수 없다."
changes="""| 보완 대상 | 0.4의 각 3회 반복 관찰 | 0.5 규약과 이번 관찰 |
|---|---|---|
| 대상 분류 | 두 사례 모두 3회차에 work_automation 추가 | 독립 결정 대상과 검토 관점을 구분하고 6개 유형의 선택·비선택 근거를 기록 |
| 구현 프롬프트 준비 | A true·false·true, 준비 이유 키가 서로 다름 | 검증 계획/서비스 구현의 목적·조건 분리, reason 등 6개 필드를 단계별 고정 |
| 충돌 확인 형식 | B next_check가 객체·객체·문자열 | 고정 객체와 필수 하위 필드, 실행 상태 proposed, 원본 check 참조 적용 |
| 추가 정보 | 임의 추가 필드 허용 | 표준 객체 추가 키 금지, 선택적 extensions 안으로 제한 |
"""
limits="""1. **시간 외 수치 검증 공백이 실제로 드러났다.** 2A의 C1-F03은 E2-A 현재 방식 정답을 58/72 대신 56개로 적었다. 취합이 원문을 다시 세어 오류를 명시적으로 기각하고 진행·준비 판단은 유지했으나 자동 형식·참조·시간 검사는 이 보고서를 통과시켰다. 검색 정답·품질·비용 등 중요한 수치도 구조화하고 입력에서 재계산해 비교하는 보완이 필요하다. 원본과 동결 검증기는 수정하지 않았으며 semantic-gap-validation.json은 발견 뒤의 진단 기록이다. 모든 자연어 수치를 빠짐없이 검증했다는 뜻은 아니다.
2. **작은 회귀 표본이다.** 같은 두 사례의 각 3회에서 관찰한 결과이며 다른 모델·입력·장기 실행의 신뢰도나 통계적 재현성을 입증하지 않는다. 모델 오버라이드는 하지 않았고 seed·temperature를 통제한 실험은 아니다.
3. **준비 판단은 입력 목록의 정확성에 의존한다.** 기존 관측·임계값은 유지했지만 context_version=4와 artifact_inventory 제공 상태가 추가됐다. 제공 상태를 독립적으로 검증하거나 추출하는 과정은 시험하지 않았고, 프롬프트 문구만의 효과를 분리하지 못한다. 두 사례의 구현 준비가 false로 같은 것은 서로 다른 진행 판단이 사라졌다는 뜻이 아니다.
4. **구현 준비 true의 전체 에이전트 시험은 남았다.** 모든 입력 제공·모든 필수 기준 충족의 true 경로는 검증기 단위 시험에 포함했다. 실제 모델이 true로 판단해야 하는 제3의 완전 준비 사례는 이번 6회에 없다.
5. **분류 경계와 동적 역할 선택은 더 시험해야 한다.** 이번 C1–C6은 모두 필수로 고정했다. 실제 업무 절차 자체가 결정 대상인 요청, 명시적 조사·문서·계획 대상, 모호한 복합 요청과 비선택 역할의 검증이 필요하다.
6. **해소된 충돌의 표현이 제한적이다.** 현재 계약은 resolution_status=resolved여도 비어 있지 않은 next_check 객체와 proposed를 요구한다. 2A의 보고서 오류는 resolved로 기록하면서 후속 재사용 확인을 제안했다. 원천 A 자료의 충돌이 새로 생긴 것은 아니다. 추가 확인 자체가 불필요한 상태를 표현하는 규약은 여전히 후속 보완 대상이다.
7. **표준 구조의 일치와 내용 전체의 일치는 다르다.** 이유 문장·발견/제안/미해결 항목 수, 선택적 시간 계산과 extensions는 달라질 수 있다. 자연어 이유의 타당성·근거의 진실성·실제 충돌 해소를 검증기만으로 보장하지 않는다.
8. **실행 실패·현실 검증은 별도다.** 미수신·시간 초과·중복 응답·버전 변경·잘못된 inventory·null 시간 계산 사유의 전체 실행, 실제 사용자/문서/비용/보안, 구현·출시, 도구 권한 격리와 단일 에이전트 대비 비용 비교는 수행하지 않았다.
"""
metrics=f"""- 실제 새 에이전트 출력 48개: 계획 6, 독립 검토 36, 취합 6. 개발용 에이전트·fixture는 제외했다. 실험 보완 재시도는 0회이며 응답 원본을 수정하지 않았다.
- 개별 형식·참조·연결 검사 {individual}/48, 선택 이유 {d['selection_reason_count']}/36, 필수 시간 계산 {d['required_time_pass_count']}/18. 선택적으로 제공한 시간 계산은 {d['optional_time_count']}개이며 같은 검사를 적용했다.
- 실제 입력 48개 중 {d['actual_input_contract_matches']}개가 동결된 작성기·공통 계약·전달 payload와 일치했다. 취합 전 계획·검토 원본 해시 {hashes}/42개가 일치했다.
- 이전 실행 01–05의 {d['preservation']['prior_files']}개 파일 보존: {b(d['preservation']['prior_unchanged'])}. 동결된 입력·규약·코드 {d['preservation']['frozen_files']}개 보존: {b(d['preservation']['frozen_unchanged'])}.
- 개발 회귀 시험 131/131(새 형식·분류·준비·참조 119 + 기존 12), 전체 전달 개발 fixture 정상 1개 통과·잘못된 4개 거부. 실험 결과의 성공 횟수와 검증기 개발 시험 횟수를 구분한다.
"""
links="| 실행 | 계획 | 취합 | 자동 검사 |\n|---|---|---|---|\n"
for r in results:
 base=f"round-{r['round']}/case-{r['case']}"
 links+=f"| {r['run']} | [원본]({base}/outputs/01-plan.json) | [원본]({base}/outputs/03-synthesize.json) | [검사]({base}/validation-all.json) |\n"
write(root/"README.md",f"""# 개정 0.5 — 분류·준비·출력 보완과 두 사례 각 3회 재실행

2026-11-02, Asia/Seoul. 프롬프트 개정 **0.5**, 출력 스키마 **0.2**, 사례 context_version **4**.

{verdict} 실제 서비스의 수요·성능·구현을 검증한 결과는 아니다.

## 회차별 실제 결과

{table}
모든 시간 계산은 초기 설정·등록·확인·수정·찾기 총시간의 방식별 중앙값을 먼저 구한 뒤 비율을 계산한다. 필수 출력은 현재 1,365초·규칙 1,165초·후보 810초, 후보/현재 0.5934065934065934·후보/규칙 0.6952789699570815, 12명 전원 비악화를 기록했다. 품질 충돌과 유효한 시간 자료를 구분했다.

구현 누락 입력은 implementation_spec, executable_assets, runtime_contract다. B의 구현 차단 기준은 C2·C3·C6이며 A는 없다. 검증 계획을 쓸 수 있다는 사실은 실제 시험 실행 또는 구현 승인과 다르다. 상세 이유와 충돌 내용은 각 원본과 [의미 검토](manual-review.md)에 있다.

## 바뀐 기준과 검사

{changes}
공통 정의는 [protocol-v05.json](protocol-v05.json), 읽을 수 있는 지침은 [protocol-v05.md](protocol-v05.md)다. [작성기](build-run.py)는 단계별 정의를 같은 원본에서 추출하며 [형식·의미 연결 검증기](format-checks.mjs), [단계·전달 검증기](stage-validator.mjs), [시간·선택 이유 검증기](protocol-checks.mjs)가 이를 대조한다. 일반 JSON Schema 전체 구현으로 주장하지 않는다. 관측값·임계값·가정은 이전 사례와 같고 제공 상태 메타데이터만 추가했음을 [사전 기준](test-design.md)에 명시했다.

## 실제 검증 범위

{metrics}
[종합 비교 JSON](comparison-validation.json), [입력 계약 대조](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [개발·실행 문제 기록](runtime-notes.md), [독립 명세 검토](spec-audit.md), [문서 검증](document-verification.json).

{links}
각 실행의 outputs/02-C1.json부터 02-C6.json이 실제 여섯 검토 원본이다. 입력 파일에는 이전 회차 답이나 사전 예상 결론을 주입하지 않았다. 분류 의미와 예상 판단 비교는 모델 응답을 받은 뒤 별도로 적용했다.

## 남은 보완점

{limits}
## 로컬 재확인

이 README가 있는 실행 폴더에서 Node.js와 Python으로 확인한다. 아래 명령은 검사·보고 파일을 갱신하며 모델을 재호출하거나 원본 응답을 변경하지 않는다. 동결 이후 init은 실행하지 않는다.

~~~powershell
Set-Location '{root.as_posix()}'
node --test format-checks.test.mjs protocol-checks.test.mjs comparison-text.test.mjs
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
~~~
""".replace("~~~",chr(96)*3))
write(root/"manual-review.md",f"""# 개정 0.5 반복 결과의 의미 검토

2026-11-02. 이 기록의 평가자는 실행 관리자이며 새로운 독립 모델 표본이 아니다. 자동 검증과 자연어 의미 대조를 구분한다.

{verdict}

## 대상 분류

모든 계획의 target_assessments와 원래 decision_scope를 대조했다. 문서가 입력이라는 이유로 document_content를, 자료를 대조한다는 이유로 research_analysis를, 후속 시험을 제안한다는 이유로 learning_execution_plan을 선택하지 않았다. 기존 업무 방식과의 비교는 C2·C6 관점이며 기존 절차 자체의 별도 채택 요청은 없다는 비선택 이유를 기록했다. P1·D120·Q72와 기술 수용 기준은 합성 시나리오 안에서 식별된 후보이므로 제품·서비스와 기술 시스템을 함께 선택했다. 검증기는 유형의 정답을 강제하지 않고 선택 목록·근거 연결만 검사한다.

## 사례별 판단과 준비 상태

{table}
A는 E1의 12명 문제 기록, E2-A의 시간·70/72 품질, E3의 처리·메타데이터·지연·갱신, E4의 전체 원가·지원·예약, E5의 16개 경로, E6의 같은 기반 비교를 주어진 합성 관측으로 취급해 제한된 다음 시험 판단을 했다. 세부 미제공 사항을 실제 결함이나 새 수용 기준으로 바꾸지 않았다.

B는 동일 실행·출력·정답 집합의 70/72 대 45/72와 25개 상충 과제를 해소되지 않은 근거 충돌로 남겼다. 어느 쪽을 임의로 우선하거나 평균·다수결로 결론내리지 않았다. E6가 E2-A를 참조한다는 사실을 독립 해소 근거로 사용하지 않았다. C1의 문제 존재, C4의 합성 수치, C5의 명시 경로 판단은 유지하고 C2·C3·C6의 품질 확정을 막았다.

readiness.validation_plan은 판단 범위·측정 기준으로 검증 계획을 작성할 준비다. implementation_prompt는 상세 구현 명세·실행 자료·구체 환경과 모든 판정 조건이 더 필요하다. 따라서 A가 진행이어도 구현 준비는 false이고, B는 같은 자료 부족에 C2·C3·C6 근거 부족이 더해진다. 각 단계 reason은 이 차이를 설명했다. 제공 상태 메타데이터를 새 관측·실제 구현 증거로 사용하지 않았는지 원문 이유와 함께 대조했다.

## 고정 형식과 허용된 변동

준비 단계의 필수 키, conflicts[].next_check의 고정 객체, positions·unresolved·next_actions의 표준 필드를 검사했다. 원본의 결과 ID·연결된 발견·후속 확인 참조와 담당 역할을 대조했고 현재 허용 행동을 넘는 실행으로 표시하지 않았다. 표준 필드 집합의 실제 목록은 comparison-validation.json의 standard_field_shapes에 기록했다.

이유 문장·배정 ID 표현·발견과 제안의 수·부가 설명은 완전히 동일하지 않다. 이는 사전 기준에서 요구한 동일성 대상이 아니다. 추가 설명은 extensions 안에 두고 선택적으로 제공한 시간 계산에도 같은 산술 검사를 적용했다. 모든 unknowns를 현재 단계의 차단 사유로 간주하지 않고, 현재 결정 범위와 구현 준비의 누락을 구분했다.

## 검사 증거

{metrics}
자연어의 모든 진실성이나 실행 상태를 형식 검사로 보장했다는 뜻은 아니다. 실제 PDF·질의·정답·로그가 없는 합성 시나리오를 조건부로 검토했으며 실제 성능·수요·보안·법적 적합성·출시 승인을 주장하지 않았다.

## 남은 보완점

{limits}
""")
section=f"""## 19. 개정 0.5: 분류·구현 준비·세부 형식 보완 후 반복 실행

2026-11-02. 18절에서 드러난 편차를 13.14절의 규약으로 보완하고 두 합성 사례를 각각 3회 새로 전체 실행했다. 조정 배정 6·독립 검토 36·취합 6, 총 48개 실제 새 출력이다. 프롬프트 0.5·출력 스키마 0.2·context_version 4를 사용했고 모델 답의 사후 수정이나 보완 재시도는 하지 않았다.

{verdict}

### 수행 조건과 결과

기존 A·B의 관측값·임계값·가정은 유지하고 artifact_inventory에 상세 구현 명세 일부, 실행 가능한 원문 자료 없음, 구체 실행 환경 명세 없음이라는 제공 상태를 추가했다. 이는 새 실제 근거가 아니며 완전히 동일한 입력에서 문구만 바꾼 시험도 아니다. 사전 예상 판단은 에이전트 입력에 전달하지 않았다.

{table}
A는 현재 제한 시험 진입의 기준을 충족해도 구현용 자료가 부족하므로 구현 준비는 false다. B는 동일 자료 부족에 C2·C3·C6의 품질 근거 충돌이 추가된다. 검증 계획 준비는 불확실성을 확인할 절차를 적을 수 있다는 뜻이므로 두 사례의 전체 진행 판단과 구분한다.

B의 70/72 대 45/72 충돌은 원자료·집계 이력 없이 해소되지 않은 상태로 유지했고 next_check를 고정 객체로 작성했다. 문장·제안 수·선택적 추가 설명까지 같을 것을 요구하지 않았다. 관측된 필드 집합과 상세 이유는 [의미 검토](ai-review-runs/2026-11-02-06/manual-review.md)에 있다.

### 검증 범위와 보존

{metrics}
동결 전에 명세 검토로 발견한 추가 필드 허용 충돌·합성 후보 표현·필수 배정/ID 범위의 프롬프트 누락을 수정했다. 새 검증기는 오답 표본의 실패를 먼저 보존하고 구현했다. [실행·개발 기록](ai-review-runs/2026-11-02-06/runtime-notes.md)에 수정 내용과 개발 표본을 구분했다.

전체 원본·회차별 링크는 [0.5 반복 실행 기록](ai-review-runs/2026-11-02-06/README.md), 자동 대조는 [종합 검사](ai-review-runs/2026-11-02-06/comparison-validation.json), 실행 표본 수는 [에이전트 목록](ai-review-runs/2026-11-02-06/agent-execution-manifest.json)에 있다.

### 남은 보완점

{limits}
"""
write(root/"main-result-section.md",section+"\n")
print(json.dumps({"written":["README.md","manual-review.md","main-result-section.md"],"individual_valid":individual,"handoff_hashes":hashes},ensure_ascii=False))


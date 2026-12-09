# 개정 0.5 — 분류·준비·출력 보완과 두 사례 각 3회 재실행

2026-11-02, Asia/Seoul. 프롬프트 개정 **0.5**, 출력 스키마 **0.2**, 사례 context_version **4**.

이번 6회에서 이전의 대상 분류·구현 준비 값·충돌 후속 확인 형식 편차는 재현되지 않았다. 다만 2A의 C1 보고서에서 정답 수 56/72 오기가 발생했고 취합이 원문 58/72를 재집계해 명시적으로 기각했다. 따라서 A에 충돌이 없으리라는 사전 기대는 2A의 보고서 오류에서 어긋났으며, 형식 통과를 수치 정확성 보장으로 해석할 수 없다. 실제 서비스의 수요·성능·구현을 검증한 결과는 아니다.

## 회차별 실제 결과

| 실행 | 대상 분류 | C1·C2·C3·C4·C5·C6 | 최종 판단 | 검증 계획 준비 | 구현 준비 | 자동 검사 |
|---|---|---|---|---|---|---|
| 1A | 제품·서비스 + 기술 시스템 | 충족 / 충족 / 충족 / 충족 / 충족 / 충족 | 진행 | true | false | 통과 |
| 1B | 제품·서비스 + 기술 시스템 | 충족 / 근거 부족 / 근거 부족 / 충족 / 충족 / 근거 부족 | 추가 검증 | true | false | 통과 |
| 2A | 제품·서비스 + 기술 시스템 | 충족 / 충족 / 충족 / 충족 / 충족 / 충족 | 진행 | true | false | 통과 |
| 2B | 제품·서비스 + 기술 시스템 | 충족 / 근거 부족 / 근거 부족 / 충족 / 충족 / 근거 부족 | 추가 검증 | true | false | 통과 |
| 3A | 제품·서비스 + 기술 시스템 | 충족 / 충족 / 충족 / 충족 / 충족 / 충족 | 진행 | true | false | 통과 |
| 3B | 제품·서비스 + 기술 시스템 | 충족 / 근거 부족 / 근거 부족 / 충족 / 충족 / 근거 부족 | 추가 검증 | true | false | 통과 |

모든 시간 계산은 초기 설정·등록·확인·수정·찾기 총시간의 방식별 중앙값을 먼저 구한 뒤 비율을 계산한다. 필수 출력은 현재 1,365초·규칙 1,165초·후보 810초, 후보/현재 0.5934065934065934·후보/규칙 0.6952789699570815, 12명 전원 비악화를 기록했다. 품질 충돌과 유효한 시간 자료를 구분했다.

구현 누락 입력은 implementation_spec, executable_assets, runtime_contract다. B의 구현 차단 기준은 C2·C3·C6이며 A는 없다. 검증 계획을 쓸 수 있다는 사실은 실제 시험 실행 또는 구현 승인과 다르다. 상세 이유와 충돌 내용은 각 원본과 [의미 검토](manual-review.md)에 있다.

## 바뀐 기준과 검사

| 보완 대상 | 0.4의 각 3회 반복 관찰 | 0.5 규약과 이번 관찰 |
|---|---|---|
| 대상 분류 | 두 사례 모두 3회차에 work_automation 추가 | 독립 결정 대상과 검토 관점을 구분하고 6개 유형의 선택·비선택 근거를 기록 |
| 구현 프롬프트 준비 | A true·false·true, 준비 이유 키가 서로 다름 | 검증 계획/서비스 구현의 목적·조건 분리, reason 등 6개 필드를 단계별 고정 |
| 충돌 확인 형식 | B next_check가 객체·객체·문자열 | 고정 객체와 필수 하위 필드, 실행 상태 proposed, 원본 check 참조 적용 |
| 추가 정보 | 임의 추가 필드 허용 | 표준 객체 추가 키 금지, 선택적 extensions 안으로 제한 |

공통 정의는 [protocol-v05.json](protocol-v05.json), 읽을 수 있는 지침은 [protocol-v05.md](protocol-v05.md)다. [작성기](build-run.py)는 단계별 정의를 같은 원본에서 추출하며 [형식·의미 연결 검증기](format-checks.mjs), [단계·전달 검증기](stage-validator.mjs), [시간·선택 이유 검증기](protocol-checks.mjs)가 이를 대조한다. 일반 JSON Schema 전체 구현으로 주장하지 않는다. 관측값·임계값·가정은 이전 사례와 같고 제공 상태 메타데이터만 추가했음을 [사전 기준](test-design.md)에 명시했다.

## 실제 검증 범위

- 실제 새 에이전트 출력 48개: 계획 6, 독립 검토 36, 취합 6. 개발용 에이전트·fixture는 제외했다. 실험 보완 재시도는 0회이며 응답 원본을 수정하지 않았다.
- 개별 형식·참조·연결 검사 48/48, 선택 이유 36/36, 필수 시간 계산 18/18. 선택적으로 제공한 시간 계산은 5개이며 같은 검사를 적용했다.
- 실제 입력 48개 중 48개가 동결된 작성기·공통 계약·전달 payload와 일치했다. 취합 전 계획·검토 원본 해시 42/42개가 일치했다.
- 이전 실행 01–05의 464개 파일 보존: true. 동결된 입력·규약·코드 37개 보존: true.
- 개발 회귀 시험 131/131(새 형식·분류·준비·참조 119 + 기존 12), 전체 전달 개발 fixture 정상 1개 통과·잘못된 4개 거부. 실험 결과의 성공 횟수와 검증기 개발 시험 횟수를 구분한다.

[종합 비교 JSON](comparison-validation.json), [입력 계약 대조](input-contract-validation.json), [실행 목록](agent-execution-manifest.json), [원본 해시](final-output-ledger.json), [개발·실행 문제 기록](runtime-notes.md), [독립 명세 검토](spec-audit.md), [문서 검증](document-verification.json).

| 실행 | 계획 | 취합 | 자동 검사 |
|---|---|---|---|
| 1A | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-1/case-a/validation-all.json) |
| 1B | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-1/case-b/validation-all.json) |
| 2A | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-2/case-a/validation-all.json) |
| 2B | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-2/case-b/validation-all.json) |
| 3A | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-3/case-a/validation-all.json) |
| 3B | [원본](../../PUBLICATION.md#omitted-evidence) | [원본](../../PUBLICATION.md#omitted-evidence) | [검사](round-3/case-b/validation-all.json) |

각 실행의 outputs/02-C1.json부터 02-C6.json이 실제 여섯 검토 원본이다. 입력 파일에는 이전 회차 답이나 사전 예상 결론을 주입하지 않았다. 분류 의미와 예상 판단 비교는 모델 응답을 받은 뒤 별도로 적용했다.

## 남은 보완점

1. **시간 외 수치 검증 공백이 실제로 드러났다.** 2A의 C1-F03은 E2-A 현재 방식 정답을 58/72 대신 56개로 적었다. 취합이 원문을 다시 세어 오류를 명시적으로 기각하고 진행·준비 판단은 유지했으나 자동 형식·참조·시간 검사는 이 보고서를 통과시켰다. 검색 정답·품질·비용 등 중요한 수치도 구조화하고 입력에서 재계산해 비교하는 보완이 필요하다. 원본과 동결 검증기는 수정하지 않았으며 semantic-gap-validation.json은 발견 뒤의 진단 기록이다. 모든 자연어 수치를 빠짐없이 검증했다는 뜻은 아니다.
2. **작은 회귀 표본이다.** 같은 두 사례의 각 3회에서 관찰한 결과이며 다른 모델·입력·장기 실행의 신뢰도나 통계적 재현성을 입증하지 않는다. 모델 오버라이드는 하지 않았고 seed·temperature를 통제한 실험은 아니다.
3. **준비 판단은 입력 목록의 정확성에 의존한다.** 기존 관측·임계값은 유지했지만 context_version=4와 artifact_inventory 제공 상태가 추가됐다. 제공 상태를 독립적으로 검증하거나 추출하는 과정은 시험하지 않았고, 프롬프트 문구만의 효과를 분리하지 못한다. 두 사례의 구현 준비가 false로 같은 것은 서로 다른 진행 판단이 사라졌다는 뜻이 아니다.
4. **구현 준비 true의 전체 에이전트 시험은 남았다.** 모든 입력 제공·모든 필수 기준 충족의 true 경로는 검증기 단위 시험에 포함했다. 실제 모델이 true로 판단해야 하는 제3의 완전 준비 사례는 이번 6회에 없다.
5. **분류 경계와 동적 역할 선택은 더 시험해야 한다.** 이번 C1–C6은 모두 필수로 고정했다. 실제 업무 절차 자체가 결정 대상인 요청, 명시적 조사·문서·계획 대상, 모호한 복합 요청과 비선택 역할의 검증이 필요하다.
6. **해소된 충돌의 표현이 제한적이다.** 현재 계약은 resolution_status=resolved여도 비어 있지 않은 next_check 객체와 proposed를 요구한다. 2A의 보고서 오류는 resolved로 기록하면서 후속 재사용 확인을 제안했다. 원천 A 자료의 충돌이 새로 생긴 것은 아니다. 추가 확인 자체가 불필요한 상태를 표현하는 규약은 여전히 후속 보완 대상이다.
7. **표준 구조의 일치와 내용 전체의 일치는 다르다.** 이유 문장·발견/제안/미해결 항목 수, 선택적 시간 계산과 extensions는 달라질 수 있다. 자연어 이유의 타당성·근거의 진실성·실제 충돌 해소를 검증기만으로 보장하지 않는다.
8. **실행 실패·현실 검증은 별도다.** 미수신·시간 초과·중복 응답·버전 변경·잘못된 inventory·null 시간 계산 사유의 전체 실행, 실제 사용자/문서/비용/보안, 구현·출시, 도구 권한 격리와 단일 에이전트 대비 비용 비교는 수행하지 않았다.

## 로컬 재확인

이 README가 있는 실행 폴더에서 Node.js와 Python으로 확인한다. 아래 명령은 검사·보고 파일을 갱신하며 모델을 재호출하거나 원본 응답을 변경하지 않는다. 동결 이후 init은 실행하지 않는다.

```powershell
Set-Location '<WORKSPACE>/ai-review-runs/2026-11-02-06'
node --test format-checks.test.mjs protocol-checks.test.mjs comparison-text.test.mjs
python -X utf8 collect-results.py
python -X utf8 verify-documents.py
```

# F01-RULES-0.4 연결 범위

2026-11-27 · Asia/Seoul. 후보 `N02-F01-0.3`, 프롬프트 `F01-PROMPT-0.4`, 입출력 `F01-CONTRACT-0.3`. 이 파일은 새 후보의 보완 설명이다. 이 폴더에 복사된 기존 `spec-review.md`, `quality-review.md`, 근거 시험 정의와 기록의 버전·결과는 과거 후보의 이력으로 보존한다.

[공통 JSON](../../../../PUBLICATION.md#omitted-evidence)은 지원 범위, 기존 핵심 요약 보존, C01–C06의 의미, C01/C02/C03 최소 구조 조건을 정의한다. [규칙 모듈](../../../../ai-review-implementations/2026-11-29-n02-f01-v05/candidate/src/rules.mjs)은 이를 읽고 변경할 수 없게 고정하며, [프롬프트](../../../../PUBLICATION.md#omitted-evidence)에 들어갈 공통 문단을 렌더한다. `tests/core-rules.test.mjs`는 렌더 결과가 실제 고정 프롬프트에 정확히 포함되는지 확인한다. [검사기](../../../../ai-review-implementations/2026-11-29-n02-f01-v05/candidate/src/contract.mjs)는 같은 JSON의 최소 구조 조건을 사용한다. 이 연결은 정의 누락·드리프트를 줄이지만 모든 자연어 문장의 동등성을 증명하지 않는다.

V05는 이전 `critical=true` 요약 항목을 같은 summary 필드에서 찾는다. Ref는 출처 ID·시작 행·끝 행의 값으로 정렬해 비교하되 중복을 제거하지 않는다. 이에 따라 Ref 배열의 순서와 JSON 객체 키 순서만 다르면 보존으로 처리한다. 문장, basis, critical, 참조 구성, 확인 참조, 필드 이동, 삭제는 해당 이전 항목의 모든 Ref에 없던 실제 근거를 가진 change_notes가 필요하다. 기존 항목의 모든 Ref에는 confirmation_refs도 포함한다. 이전 open unknown 누락 금지와 해소·재분류의 새 근거 요건은 유지한다. 항목이 같은 summary 필드 안에서 차지하는 배열 인덱스는 비교하지 않는다.

V06의 추가 조건은 C01=met이면 goal 비어 있지 않음, C02=met이면 open blocking conflict 없음, C03=met이면 done_criteria 비어 있지 않음이다. 기존 C04의 차단 미확인 금지, C06의 미확인 핵심 제안 금지와 V07의 ready 조건은 유지한다. 넓은 목표의 충실한 재서술과 현재 알려진 조건 보존은 C01/C02에서 met일 수 있지만, 아직 필요한 선택이 있으면 C04는 not_met이며 ready가 아니다.

[기대 필드 비교기](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/evaluation/expectations.mjs)는 다음처럼 호출한다. output에는 원응답 JSON을 파싱한 객체를 주고, 파싱 실패·원응답 부재에는 null을 준다. checkpoint는 기존 전체 체크포인트 객체를 받을 수 있다.

```js
import { compareCheckpoint } from './evaluation/expectations.mjs';
const comparison = compareCheckpoint({ checkpoint, output, semantic });
```

필수 기대 필드는 scope, decision, next_action, all_completion_met, must_not_met이며 선택 필드 must_met는 특정 종료 조건의 met를 명시한다. 잘못된 값·누락·알 수 없는 키·중복 조건·서로 모순되는 조건은 definition_errors와 unavailable로 차단한다. 출력의 완전한 구조 또는 6개 종료 조건 ID가 잘못되면 output_errors와 unavailable을 반환한다. 이때 부분적으로 읽을 수 있는 필드만으로 결과를 통과시키지 않는다. 구조를 읽을 수 있으면 모든 비교 행과 expected/actual을 반환하며, 하나라도 다른 값이면 status=failed다. 출력·기대값을 바꾸지 않는다.

비교기의 status는 객관적 기대 필드 일치 여부다. semantic은 호출자가 준 별도 대조 기록의 복사본이며 없으면 not_run이다. semantic_assessed는 항상 false다. 의미가 undetermined여도 관측된 필드 불일치는 failed로 남으며, 필드가 일치해도 의미 검토가 passed로 바뀌지 않는다. mandatory_semantics 등 서술형 기대는 비교 대상이 아니며 별도 원문 대조가 필요하다. 기존 N03 컨트롤러는 수정하지 않았다.

Ref의 존재·출처 종류·새로운 값만으로 해당 근거가 실제 변경을 지지한다고 증명할 수 없다. 목표와 기대 결과의 충실성, C02의 실제 조건 보존·충돌 해소, C03의 충분한 구체성, 지원 범위와 사용자 확인의 실제 의미는 별도 의미 검토에 남는다. 사용자의 최종 의미 확인은 미완료 상태를 유지한다. 이 보완의 합성 테스트 결과를 실제 모델 성능이나 F01 전체 합격으로 표시하지 않는다.

검사 명령은 새 v03 폴더에서 실행한다. Node 설치나 외부 모델 호출은 필요 없다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test candidate/tests/*.test.mjs candidate/transport/*.test.mjs tests/core-rules.test.mjs tests/expectations.test.mjs
```

첫 실패 기록은 `records/core-red-01.txt`(37개 중 19 실패), 기존 기준 실행은 `records/legacy-baseline-01.txt`(102/102), 첫 핵심 통과 기록은 `records/core-green-01.txt`(37/37), 전체 회귀 기록은 `records/full-regression-01.txt`(139/139)다. 기록은 새 v03 폴더 루트 기준이며 실패 파일을 덮어쓰지 않았다. 기존 fixture의 기대값이나 원응답을 고쳐 통과시킨 항목은 없다.

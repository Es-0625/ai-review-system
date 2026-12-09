# M07 관찰·미래 의존 보완 적용 계획

> **For agentic workers:** Use subagent-driven-development and test-driven-development. Preserve the entire source bundle and failed attempt. No model/probe invocation, runtime installation, or latency implementation.

**진행 위치:** M1 → N05-P3. 직전 실제 평가 계획18·실행2·유효1·실패1·미실행16. 이번 작업은 분류 구현·로컬 검사다.

**Goal:** 승인된 보완안 0.3의 RB07/RB08·진단 표시·기대 도출 연결을 의미 규약 0.6으로 적용하고 B01~B14를 로컬로 검증한다.

**Architecture:** 구 v05/plan-v05와 실제 실패 원본을 그대로 유지한다. 새 `candidate/v06`, `plan-v06`과 로컬 전용 진입점을 추가한다. 신규 코드가 기존 순수 검사를 재사용할 수 있으나 구 0.5 기대표를 새 버전으로 조용히 해석하거나 과거 실제 응답을 수정·재채점하지 않는다. 실행 제어 v06은 별도의 0.5용 역사 경로이며 지연 수정/v07/새 실제 평가 연결은 이번 범위 밖이다.

**Tech stack:** 기존 Node.js ESM, node:test, 기존 JSON 스키마 검사기와 파일 해시·증거 저장소. 추가 설치 없음. Git 저장소가 아닌 작업 공간이므로 사용자가 지정한 별도 폴더로 격리한다.

## 1. 원본 확보와 기준 확인

- [x] `records/boundary-v06/setup-copy.mjs`로 부모 선정 명세와 직전 실패 실행 명세를 확인하고 선택 파일만 복사한다. 대량 임시 테스트 폴더는 복사하지 않는다.
- [x] 원본·기획 파일 해시 목록과 사본 대응을 `source-copy-baseline.json`에 저장한다.
- [x] 복사 직후 후보 코드 해시와 기존 1298건 전체 검사 원기록을 재대조한다. 동일 코드의 전체 검사를 이유 없이 반복하지 않는다.

## 2. 실패 검사부터 작성

파일: 새 `candidate/test/m07-observation-v06-*.test.mjs`, 필요한 `*-fixtures.mjs`.

- [x] RB07/RB08·0.6/정책0.3 연결이 없어서 실패하는 버전·문안·자산 검사부터 작성한다.
- [x] OC25/26 잘못된 other의 작성 사본을 써서, 기대/실제 이유·묶음 진단·후보 차이2를 요구하는 검사 실패를 보존한다.
- [x] 실패 표시에서 검사 자체 호출0과 대상 관측 호출1/0/null을 구분하는 검사를 작성한다.

```powershell
node candidate/scripts/run-tests.mjs boundary-v06-red candidate/test/m07-observation-v06-core.test.mjs
```

최초 실패는 기능 부재/진단 누락을 입증해야 한다. 환경 경로 오류는 해당 사유를 별도 기록하고 기능 실패와 혼동하지 않는다. 실제 raw를 고쳐 테스트 자료로 쓰지 않고 새 작성 자료와 lineage를 만든다.

## 3. 새 규약·기대표·진단 구현

파일: `candidate/v06/{contracts,catalog,expected,validator,coverage,other-relations,diagnostics,model-request,report,workflow}.mjs` 중 필요한 파일, `plan-v06/{prompts,schemas,private,catalogs,samples}`, `candidate/scripts/m07-observation-v06-local.mjs`.

- [x] 의미/판단/검사 0.6, other policy/expected/derivation0.3의 pins·subject index·approval bridge를 함께 고정한다. 공개 모델 decision 필드는 그대로 유지한다.
- [x] 정책에 RB07/RB08과 겹침 규칙을 넣고 중복 RB06 두 단락의 의미를 단일 항목으로 통합한다.
- [x] 6쌍 204개 결정값은 그대로 유지한다. 새 audit before는 보존한 0.5 expected, after는 새0.6 expected와 같아야 한다. R1-C25/26과 인접 근거의 rule_ids·reason을 보완한다.
- [x] 고정 자료·후보의 ID/문장/인용/해시는 유지한다. 사본에서 별도 상대경로 또는 엄격한 해시 매핑을 사용해 private audit의 이전 절대경로가 자동으로 부모에 쓰지 않게 한다.
- [x] 기존 route/target/exclusion 진단에 expected_reason·actual_reason을 추가한다. 묶음 차이는 `ROUTING_GROUP_MISMATCH`, field=items, candidate_id=null, expected/actual 항목 벡터, related_candidate_ids로 표시한다.
- [x] 실제로 차이가 있는 후보 수와 묶음 차이를 별도로 집계한다. 모델 이유의 의미나 규칙 번호 자기 신고를 정답으로 삼지 않는다.
- [x] 실패/보고 표시에는 다음 구분을 사용한다. 대상 수가 불명이면 null/unknown을 유지한다.

```json
{
  "validation_model_calls": 0,
  "subject_actual_model_calls": null,
  "subject_call_status": "unknown",
  "user_final": "not_run"
}
```

- [x] 결과·진단·MD에서 새 필드와 원문을 유지한다. private 기대표/도출 이유/승인 근거를 모델용 요청에 넣지 않는다.
- [x] 로컬 전용 실행 경로를 제공하고 실제 전송 요청은 명시적으로 거부한다. 실패/unavailable/unknown 후의 슬롯·배치 진행 차단은 작성 자료로 검사한다. 현재 사용자 원문은 실제 평가 승인이 아니다.

## 4. 정상·오류 경계와 보존 검사

- [x] B01/B02: R1-C 정상 작성 답과 OC25/26 오류 작성 답, 후보 차이2·파생 묶음 차이 분리.
- [x] B03~B06: E01~E12의 관찰/독립 미래/현재 의존/출처/가상 확장/일반화/범위/기준/같은 인용/미해결 분해를 source-backed 작성 자료로 검사한다.
- [x] B07/B08: 204결정·24언급/21묶음 유지, 구/신 버전 혼합·해시 불일치 거부, 누락/pending/gap 차단.
- [x] B09/B10: R3-B undetermined/recognized/preparation_only·동일성 open/비차단, B의 정확한 DEC와 해시만 연결. C/new other/U01/U02/전체 user_final not_run.
- [x] B11/B12: 진단·MD 전달과 private 유출 차단, 실행1/0/불명과 검사0의 구분.
- [x] B13/B14: 작성 결과 실패·불가·불명·중단에서 후속 차단·재호출0, 구 원본/실패 raw/판정 불변.
- [x] 요구사항 검토를 통과한 뒤 코드 품질 검토를 진행한다. 지적 사항은 고친 뒤 해당 검사를 재실행하고 실패 기록을 남긴다.

```powershell
node candidate/scripts/run-tests.mjs boundary-v06-targeted candidate/test/m07-observation-v06-core.test.mjs
node candidate/scripts/run-tests.mjs boundary-v06-full
```

파일이 더 나뉘면 지정한 실제 파일명 전부를 targeted 인수로 전달한다. 존재하지 않는 검사 파일을 생략해 성공으로 표시하지 않는다. 전체 검사가 통과한 뒤에는 새 변경·실패·미해결 우려 없이는 반복하지 않는다.

## 5. 결과 고정

- [x] 새 소스 해시·실제 로컬 검사 증거·B01~B14 대응표를 저장한다.
- [x] 부모 원본·기획·직전 실제 실패 파일의 변경0을 확인하고 새 파일 명세를 만든다.
- [x] `results-and-remaining-boundary-v06.md`와 `START-HERE-boundary-v06.md`에 완료/미완료/미검증을 구분한다. 제품 로컬 통과를 모델 판단 일관성·최종 의미 승인으로 바꾸지 않는다.

다음 단계는 전송 지연 보완의 별도 적용·로컬 제어 검사다. L01~L07, 새 실제 환경·모델 평가, 사용자 최종 의미 판단은 이번 완료 조건에 넣지 않는다.

완료 근거: [최종 결과](results-and-remaining-boundary-v06.md). 이번 완료는 분류 적용·로컬 검사이며 M1 전체나 실제 모델 평가 완료가 아니다.

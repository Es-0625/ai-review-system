# 지정 검사 파일 누락 차단 0.1 — 적용·로컬 검사 결과

2026-12-05 · Asia/Seoul

**이번 요청 4/4 완료. 대상 검사 16/16, 전체 로컬 검사 913/913 통과. 실제 모델 재평가와 실제 환경/전송 프로브는 하지 않았다.**

사용자가 승인한 보완은 새 폴더에서만 수행했다. 이번 완료는 검사 실행기의 파일 누락 차단과 로컬 검증이며, 전체 1차 목표나 제품 모델의 의미 정확성 완료를 뜻하지 않는다.

## 바뀐 동작

이전에는 정상 파일과 없는 comparison-recovery.test.mjs를 함께 지정하면 Node가 없는 경로를 무시하고 정상 파일만 실행해 종료 0을 반환했다. 새 실행기는 목록 전체를 먼저 확인하고 하나라도 오류면 **아무 검사도 시작하지 않고 종료 1**을 반환한다.

| 항목 | 적용 내용 |
|---|---|
| 실행 전 선택 검사 | candidate/preparation/test-selection.mjs 추가. 경로 전체를 확인하고 오류 시 실행용 paths=[] |
| 실행기 연결 | 사본 준비 확인 뒤, 유일한 자식 테스트 실행 전에 선택 검사 기록/차단 추가 |
| 구체적 진단 | 인수 인덱스·입력 경로·해석된 절대 경로·오류 코드·OS 이유 |
| 추가 경계 | 빈/공백 인수, 디렉터리, 없는 중간 경로, 빈 전체 검사 목록 차단 |
| 정상 방식 | 상대 경로는 묶음 루트 기준. 절대 경로와 한글/공백 파일명, 복수 지정, 전체 탐색 유지 |
| 기록 | 고유한 test-selection-checks 파일 추가. 정상 test-run은 selection_check로 연결. 실패/성공 원본 덮어쓰기 없음 |
| 호환성 | 비교 계획 NEW의 실행기 해시 1개와 plan.json 잠금만 갱신. OLD·원문·기대 판정 불변 |

## 실제 적용본의 차단 확인

현재 새 폴더에서 정상 검사 파일과 없는 파일을 함께 전달해 직접 확인했다.

```text
requested[0] = candidate/test/test-selection.test.mjs
requested[1] = candidate/test/comparison-recovery.test.mjs
status = failed
error = TEST_FILE_NOT_FOUND
tests_started = 0
paths = []
exit_code = 1
```

이 failed는 **의도한 선택 차단**이다. 로컬 테스트 자체의 실패나 실제 모델 의미 오류로 집계하지 않는다. 정상 형제 파일도 시작하지 않았고 해당 호출의 test-run/성공 증거가 생성되지 않았다. [차단 근거](../../PUBLICATION.md#omitted-evidence)

## 검사 결과

| 단계 | 검사 수 | 통과 | 실패 | 기록 |
|---|---:|---:|---:|---|
| 보완 전 최초 재현 | 16 | 0 | 16 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 재현 검사 진단 보강 | 16 | 0 | 16 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 보완 후 대상 검사 | 16 | 16 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 최종 전체 회귀 | 913 | 913 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |

신규 16개 기대 조건에는 원래 오류 재현뿐 아니라 정상 실행에 선택 기록을 연결하는 요구도 포함된다. 최초 재현에서는 기록 부재에 대한 일부 검사 진단이 TypeError로 나타나, 명시적인 단언으로 개선한 두 번째 재현을 남겼다. 두 실패 기록 모두 보존했고 제품 코드 보완은 재현 확인 뒤에 적용했다.

최종 전체는 기존 897개+신규 16개이며, 실제 검사 파일 38개를 열거하여 실행했다. 취소·건너뜀·todo는 0이다. [전체 성공 증거](../../PUBLICATION.md#omitted-evidence)는 해당 코드 해시와 원문 로그를 연결한다.

새 경계: 정상+누락의 양쪽 순서, 누락 단독/복수, 디렉터리, 빈/공백, 파일을 부모로 사용한 경로, 절대 경로 누락, 존재하지 않는 와일드카드 인수, 정상 상대/절대 경로, 한글/공백의 복수 파일, 전체 탐색/빈 탐색, 반복 실패 기록을 확인했다. 잘못된 선택에서 형제 실행 표식이 생기지 않는지도 검사했다.

## R3-B·승인 범위와 과거 실패

의미 프롬프트·출력 스키마·판단 검증기·승인 근거를 수정하지 않았다. 저장 원출력의 로컬 재검사도 다음처럼 유지됐다. 새 모델 출력이 아니다.

| 대상 | 이전 → 현재 로컬 유효성 | 변환 상태 | 미래 대조 제안 명확성 |
|---|---|---|---|
| D11-R1-B | failed → failed | proposed | absent |
| D11-R1-C | passed → passed | proposed | explicit |
| D11-R2-B | passed → passed | preparation_only | absent |
| D11-R2-C | passed → passed | proposed | explicit |
| D11-R3-B | passed → passed | preparation_only | undetermined |
| D11-R3-C | passed → passed | proposed | explicit |

- R3-B: aligned / optional / recognized 의도 / undetermined 제안 명확성. 해당 불확실성 open·비차단·요약 유지.
- R1-B 원래 proposed 오류는 failed를 유지. 실패를 면제하거나 성공으로 다시 쓰지 않음.
- 승인 적용은 기존 정확한 B 쌍의 쟁점만 유지: R1/R2-B 01·03, R3-B 01·02·03. C는 승인 없음.
- 전체 M07·전체 보고서·다른 기준 및 기존 U01/U02 의미 확인의 최종 사용자 승인은 추가하지 않음.

세부 근거: [보존·경계 검사](analysis/preservation-and-boundaries.json), [이전 승인·확인 목록](../../PUBLICATION.md#omitted-evidence).

## 원본 보존·코드 검토

이전 묶음 manifest의 핵심 459개 파일과 해당 무결성 기록을 대조해 변경 0을 확인했다. 이전 대량 생성 임시 검사 폴더는 그대로 두었으며 전부 다시 해시했다고 주장하지 않는다.

새 사본의 최초 465개 파일 중 462개는 동일하고, 기존 파일 변경 3개는 실행기·비교 계획·계획 잠금이다. 새 제품 파일은 선택 검사 모듈과 신규 검사 파일 2개다. 승인 근거 4개, 원출력·실패 자료 및 이전 검사 로그/MD 사본은 보존했다.

코드 검토에서 요청 범위를 차단하는 Critical/Important 결함은 없었다. Minor인 읽기 권한 보장 표현은 문서에서 정정했다. [코드 검토](code-review.md), [정확한 연결 해시 변경](../../PUBLICATION.md#omitted-evidence).

현재 candidate SHA-256: d7786194bee373e51fd67976e95da00b6a2339631bdef1ec7ffdaea918728399

인터페이스/판단 기준 0.3과 앞선 상태 정의 보완을 그대로 유지하며 이번 납품 개정은 검사 경로 누락 차단 0.1이다. 새 manifest는 코드·자료·문서·선택 검사/전체 검사 원문·성공 증거를 고정한다. 생성된 대량 임시 테스트 사본은 보존하되 manifest 제외 범위를 명시한다.

## 남은 한계와 다음 작업

1. 검사는 실행 전 시점의 관찰이다. 직후 다른 프로세스가 파일을 변경/삭제하는 일을 잠금으로 막지는 않는다.
2. 기본 접근성 확인은 Windows의 세부 ACL까지 검증하지 않으므로 실제 읽기 성공 보장으로 확대하지 않는다. 별도 ACL 오류 실험은 하지 않았다. [Node.js 공식 문서](https://nodejs.org/download/release/v24.20.0/docs/api/fs.html#fsaccesspath-mode-callback)
3. 기존 oracle 12개와 역사적 manifest의 외부 경로 의존성이 남아 있다. 완전히 독립된 재현 묶음으로 전환하지 않았다.
4. 실제 모델이 보완된 preparation_only/proposed 정의를 일관되게 따르는지는 여전히 미검증이다. U01/U02 최종 의미 확인도 그대로 남아 있다.

다음 권고는 현재 적용본을 기준으로 새 환경·전송 사전검사와 고정된 실제 평가 계획을 연결하는 것이다. 실제 모델 재평가는 별도 실행 범위로 진행하며, 이번에는 실행하지 않았다. 기존 EP01 실패와 EP02/EP03 미실행 기록은 계속 보존한다.

사용·재개 방법: [실행기 안내](runner-guide.md), [구현 계획](implementation-plan.md).

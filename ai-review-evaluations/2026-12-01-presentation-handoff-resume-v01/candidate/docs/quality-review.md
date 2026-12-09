# D08 근거 분류 명확화 품질 검토

**판정: PASS — 후보 동결과 사전 지정된 실제 관측으로 진행 가능. Critical·Important 차단 사항 없음.**

2026-11-27 · Asia/Seoul. 후보 `N02-F01-0.2`, 프롬프트 `F01-PROMPT-0.3.1`, 입출력 규약 `F01-CONTRACT-0.3`. `requesting-code-review` 절차에 따라 새 검사·기록 코드, 고정 사례, 문서와 코드의 일치, 원출력 보존, 통과 주장의 범위를 검토했다. Git 저장소가 아니므로 이전 후보 `../2026-11-26-n02-f01-v01`과 직접 파일 비교를 사용했다.

## 확인한 강점

- [evidence-fixtures.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-fixtures.mjs) 42–94행은 기존 실제 검증기·workflow·ArtifactStore를 실행하고 모델 어댑터만 고정 응답으로 대체한다. 72행에서 `result.modelReport ?? result.report`를 선택하므로 거부된 원출력의 실패와 안전 안내 보고서의 통과를 혼동하지 않는다. 97–139행의 검사는 판정뿐 아니라 정확한 입력·출력 바이트, 보고서 결합, 채택 기록, 상태, 전달 차단, 실제 호출 수를 확인한다.
- [evidence-basis.test.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-basis.test.mjs) 27–55행은 14개 사례의 목록·버전·독립 runtime 상수와 D08 파생 출력의 변경 범위를 고정한다. N01·P05는 과거 실제 출력의 재생이고 P03은 새 합성 기대 출력이라는 계보를 분리한다. fixture와 사례 원문을 읽어 P03의 사용자 정책·문서 설명 분리 및 P05·P06의 직접 채택 발언을 확인했다.
- [evidence-fixtures.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-fixtures.mjs) 154행은 기록 시작 전에 배타적으로 새 디렉터리를 만든다. 기존 경로는 빈 폴더여도 거부하고 기존 ArtifactStore의 배타적 파일 생성 방식을 유지한다. [evidence-basis.test.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-basis.test.mjs) 58–65행은 `EEXIST`와 기존 파일의 내용·목록 보존을 검사한다.
- [prompts.md](../../../../PUBLICATION.md#omitted-evidence) 81–87행, [기준 문서](../../../../PUBLICATION.md#omitted-evidence) 177–185, 302, 321행과 [설명 문서](evidence-basis-rules.md)의 분류 규칙은 실제 `src/contract.mjs` 192, 205–209행과 일치한다. V02의 참조 존재, V03의 직접 사용자 근거, 별도 의미 대조를 구분하며 문서 주장을 사용자 권한으로 승격하지 않는다.
- 정상 사례 6개는 모두 `ready_for_review`이고, 오류 8개는 모두 미채택·전달 차단이다. 문서와 기록은 내부 `handoff.eligible`를 실제 후속 전달로 집계하지 않으며 `semantic=not_run`, 실제 모델 호출·사용자 전달·후속 전달 0, 토큰·비용 미관측 `null`을 유지한다. N05의 빈 배열은 V03을 분리해 검사하며 필수 키 누락과 혼동하지 않는다.

## 문제

**Critical:** 없음.

**Important:** 없음.

**Minor — 기대 객체의 키 순서에 따른 불필요한 불일치 가능성.** [evidence-fixtures.mjs](../../../../ai-review-implementations/2026-12-01-f01-resume-v02/candidate/tests/evidence-fixtures.mjs) 79행의 `match`는 `JSON.stringify(observed) === JSON.stringify(caseSpec.expected)`를 사용한다. 같은 값의 객체라도 JSON 키 순서만 정리하면 `assert.deepEqual`은 통과하면서 `match=false`가 된다. 검토 중 메모리에서 P01 기대 객체의 키 순서를 뒤집어 이 차이를 재현했다. 경계 테스트 23행은 이를 실패로 잡지만 기록 명령의 169행 검사는 깊은 값 비교만 하므로, 향후 키 순서만 바꾼 경우에는 정상 관측을 기록하면서 `expected_matches`를 작게 집계할 수 있다. 선택적 정리 시 `node:util`의 `isDeepStrictEqual`처럼 객체 키 순서에 독립적인 값 비교를 사용하면 된다. **현재 고정된 14개 사례는 모두 일치하므로 이번 동결·관측을 막는 결함이나 미충족 요구사항은 아니다.**

## 검증 근거와 실제 수행 범위

| 검증 | 이번 검토에서 확인한 결과 |
|---|---|
| 이전 후보와 파일 직접 비교 | `src` 4개, `transport` 8개, 기존 `tests` 4개, 총 16개 바이트 동일. 변경·누락 0개 |
| 문서 실제 차이 | README·프롬프트·예시의 diff를 읽음. 근거 문구·개정 상태·관련 링크·별도 경계 예시 추가이며 실행 소스 변경 없음 |
| 검사된 파일과 현재 파일의 결합 | 구현 검증 기록의 변경 파일 8개 SHA-256을 다시 계산하여 모두 일치 |
| 저장된 기록 무결성 | [경계 manifest](../../../../PUBLICATION.md#omitted-evidence)의 파일 289개 바이트 수·SHA-256을 다시 계산하여 불일치 0개 |
| 저장된 14개 사례 직접 점검 | 각 outcome과 실제 model report·원입출력·사용량을 읽고 기대값, 실패 검사 ID, 채택, 내부 전달 가능 여부, 빈 전달 목록, 입력·출력 해시와 채택 기록 존재를 비교. 14/14 일치, 자동 통과 6개·예상 거부 8개 |
| 실패 구분 | N01–N07은 V03만 실패, N08은 V02만 실패하고 V03 통과. 오류 원출력을 안전 안내문의 통과로 대체 집계하지 않음 |
| 기존 전체 회귀 실행 기록 | [전체 TAP](../../../../PUBLICATION.md#omitted-evidence)의 102/102 통과·실패 0 확인. 기존 86개+추가 16개이며 현재 변경 파일 지문이 기록과 일치 |
| 작은 회귀 로그의 표시 | [구현 검증 기록](../../../../PUBLICATION.md#omitted-evidence)이 앞선 79개 로그를 `tests/*.test.mjs`만 실행한 부분 집합으로 명시하며 전체 회귀로 주장하지 않음 |
| 추가 표적 확인 | 쓰기 없는 Node 검사로 위 8개 지문·289개 기록·14개 관측 결합을 검증하고 키 순서 문제를 메모리에서 재현. 명령 종료 코드 0 |

전체 회귀 묶음이나 경계 workflow를 이번 검토에서 다시 실행하지 않았다. 위 102/102는 직접 읽고 현재 파일과 결합을 확인한 **기존 실행 기록**이며, 이번 검토의 새 실행 결과로 표시하지 않는다. 원본 1,064개 전체에 대한 별도 검토자의 확인은 [명세 검토](spec-review.md)에 있으며 이번 품질 검토에서 전부 다시 해시했다고 주장하지 않는다.

## 진행 판단과 한계

현재 변경은 기존 검사 규칙을 느슨하게 만들지 않고, 그 규칙을 설명하는 프롬프트와 경계 증거를 보완한다. 새 검사·기록의 현재 관측을 무효화하는 결함을 발견하지 않았으므로 후보 동결과 지정된 D08·D12 각 1회 관측을 진행할 수 있다. 위 Minor 항목은 선택적 유지보수 사항이며 새 운영 기능·의미 판별기·자동 복구·재시도·스키마 변경을 요구하지 않는다.

실제 새 프롬프트의 D08/D12 결과, 반복 일관성, 사용자 최종 의미 확인은 아직 검증하지 않았다. 검토 시점에 실제 관측 산출물이 없는 것은 예정된 작업 순서에 맞으며 이 단계의 결함이 아니다. 합성 경계 통과와 과거 원출력 재생만으로 새 프롬프트 효과나 전체 작업 완료를 판정할 수 없다.

검토자는 이 보고서만 작성했다. 구현·이전 후보·과거 원출력 수정, 설치, 실제 모델 호출, 사용자 전송을 하지 않았다.

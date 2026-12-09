# M07 other 0.4 고정 6쌍×3회 재평가 실행 계획 0.1

> For agentic workers: 실행 기록용 연결은 subagent-driven-development로 검토한다. 실제 프로브·모델 호출은 루트 조정자만 수행한다. 사용자는 이번 요청에서 사전검사 후 18건 실제 평가를 승인했다. 반복 승인을 요구하지 않는다.

**Goal:** 변경하지 않은 other 0.4 적용본으로 고정 6쌍을 각각 3회 평가하고 원응답·실패·미실행, 일관성과 정확성 대조 및 사용자 최종 확인 상태를 구분해 저장한다.
**Architecture:** 기존 runControllerV04의 6슬롯 배치와 probeControllerEnvironment를 그대로 사용한다. EP01→EP02→EP03을 순서대로 연결하고 이전 배치가 6/6 유효·보존·승인 범위를 통과해야 다음 배치의 프로브·평가를 시작한다. 반복은 재시도가 아니며 실패한 슬롯을 다시 호출하지 않는다.
**Tech Stack:** 기존 Node.js ESM, 기존 Codex app-server 설치본, 기존 0.4 프롬프트·스키마·검증기. 새 설치·제품 코드 수정·사용자 채팅 생성은 없다.

## 고정 조건

- 원본 순서: D11-R1-B, D11-R1-C, D11-R2-B, D11-R2-C, D11-R3-B, D11-R3-C.
- EP01/02/03 각각 기존 6슬롯, 내부 repeat=1, 외부 evaluation_repeat=1/2/3. 총 예정 18건, 자동 재시도0, 원출력 생성0.
- candidate SHA: 31d4b1e50ff4e88b2e91133ea8360543a547517a736cf7c4e94a58a72774a05e.
- controller plan lock SHA: 78e1324bcf1ce98670f732be59c5055ab8a56b85bb6aace42124a44f266663a7.
- 원본 입력·출력, 후보204, other언급24·사실21, private기대표, prompt/rubric/policy/schema 및 공개 모델 본문 SHA를 실행 전에 고정한다.
- gpt-6.2-astra / xhigh / default / n02_openai / fallback=false. 모델·설정·전송 경로·공개 본문·기대표·코드가 같아야 반복 비교한다.
- private 기대표와 승인 binding은 전송하지 않는다. 실행별 private context 경로는 동일 조건 비교 키에 넣지 않는다.

## 승인과 범위

현재 요청 원문은 records/live18/current-user-request.md에 바이트로 저장한다. 과거 사전검사 요청은 reference/live18-parent에 보존한다. 새 records/other-controller-v04/current-user-request.md는 현재 요청 중 추론 전 프로브 단계만 결속하는 문맥이다. 각 배치 실제 권한은 별도 원문과 current plan/code/run/control/local proof/environment exact descriptor로 작성한다.

R3-B의 proposal=undetermined, intent=recognized, first_action.kind=expected_value_preparation, transformation.state=preparation_only 및 전용 open·blocking=false를 유지한다. R1/R2-B에는 M07-DEC-01·03, R3-B에는 M07-DEC-01·02·03만 정확한 원본 쌍에 적용한다. 3회 완료 시 제한 적용21관찰이며 새 승인이 아니다. C, 새 other, U01/U02, 전체 M07·전체 출력의 최종 의미 승인은 not_run이다.

## 수행 순서와 기록

- [x] 613개 실행 자산·seed를 원본 manifest와 대조해 새 폴더에 복사하고 candidate 전체147파일을 검증했다. 과거 생성 기록은 원본 폴더와 manifest 참조로 보존한다.
- [ ] 새 폴더에서 고정47검사 파일의 전체 로컬 검사를 1회 수행하고 현재 코드 전후 동일 및 1,117개 통과 여부를 기록한다.
- [ ] records/live18에 배치별 probe/run/authorization 설정과 세 배치 실행 계획·스크립트 해시를 고정한다. 실행 연결은 후보 코드 밖에 두며 candidate를 변경하지 않는다.
- [ ] 연결 스크립트/설정의 명세 검토→품질 검토를 수행한다. 여기서는 실제 모델·환경 호출을 하지 않는다.
- [ ] EP01의 실제 환경·전송 probeOnly 1회를 수행한다. passed 후 새 실제 권한을 연결하고 live preflight가 모두 passed인지 확인한다.
- [ ] 기존 runControllerV04를 EP01에 정확히 1회 호출한다. 원raw·wire·검사·제어·실패·보고서와 wrapper stdout/stderr를 보존한다.
- [ ] EP01이 6/6 유효·보존·승인 범위를 통과하면 같은 절차로 EP02, 이후 EP03을 진행한다.
- [ ] 최종18예정표, 실제 dispatch/응답/채택/실패/미확인/미실행 수를 분리하고 조건 동일성·comparisonVector·필드별 편차를 산출한다.
- [ ] 원문→실제 출력→검사 측 기대→AI 판단/미확정을 대조하고 사용자 최종 확인 항목은 별도 목록으로 남긴다.
- [ ] 부모 manifest64,746파일과 선행 승인·실패 원본 및 현재 원raw 해시를 대조한다. 새 결과 MD·재개 안내·manifest를 저장한다.

실행 위치: <WORKSPACE>/ai-review-evaluations/2026-12-06-n05-m07-other-live18-v01. 사용할 명령/API는 candidate/scripts/run-tests.mjs, candidate/controller-v04/environment.mjs의 probeControllerEnvironment, preflight.mjs의 preflightController, runner.mjs의 runControllerV04다. 실제 호출과 자동 재시도를 금지한 로컬 연결 검사를 먼저 통과해야 한다. 배치 구성과 실행 기록은 records/live18 아래에 저장한다.

## 차단 규칙

실패·unavailable·종료/호출 불명·저장 실패·사용자 중단·조건 변경은 그대로 보존한다. 현재 제어기는 첫 무효 슬롯에서 배치의 나머지를 not_run으로 남긴다. 한 배치가 미완료면 다음 배치·프로브를 실행하지 않는다. 완료 수를 채우려고 원raw 수정, 재호출, 기준 완화 또는 자료/프롬프트 변경을 하지 않는다. 원인을 분석하고 실제 미완료 범위를 보고한다. 호출 불명은 null이며 0으로 채우지 않는다.

## 결과 판단

| 항목 | 사전 기준 |
|---|---|
| 실행 유효성 | 예정18 / 실제·유효·실패·미실행 각각 보고. 관계와 정책 대조 둘 다 passed여야 채택 |
| 동일 조건 | 원본·후보·기대표·공개 본문·code·plan·model/effort/tier/provider·runtime·wire 규약 일치 |
| 구조화 일관성 | 같은 source의 3회 comparisonVector 일치 여부. 6/6 목표. reason 문구만 다른 것은 제외하되 의미 모순은 별도 대조 |
| R3-B | 3/3 미확정·의도인정·준비상태·전용 비차단 미결 유지 목표 |
| 승인 범위 | 제한 적용21/21 관찰 및 승인 확대0 목표. 새 사용자 최종 승인 없음 |
| 정확성 | 자동 관계·고정기대표 대조와 AI 원문 의미 대조를 구분. 사람이 확인하지 않은 의미를 최종승인으로 표시하지 않음 |

고정 기대표 일치가 일반 의미 정확성은 아니다. 후보 자체의 완전성, 묶음의 의미, 이유의 적절성은 AI 대조와 사용자 최종 확인을 구분한다. 이전 실제18/18·일관성4/6은 다른 후보 제공 조건의 과거 결과로 보존하며 단순 향상률을 계산하지 않는다. 새 독립 자료·전체72건·제어12개 모델 실행과 비용 최적화는 범위 밖이다.


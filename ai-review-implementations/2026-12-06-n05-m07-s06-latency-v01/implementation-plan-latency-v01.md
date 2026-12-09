# 전송 준비 지연 보완 적용 계획 0.1

> **For agentic workers:** Use subagent-driven-development, systematic-debugging and test-driven-development. Preserve originals and every failed observation. This is implementation plus local verification, not actual evaluation authorization.

**진행 위치:** M1 → N05-P3. 실제 기존 평가18계획·2실행·1유효·1실패·16미실행 유지.

**Goal:** 승인된 지연 A안의 빠른 제어·worker 검사를 연결하고 L01~L07을 로컬에서 확인한다.

**Architecture:** 신규 버전 경로에서 제어 파일/직접 권한 바이트 확인은 주 처리 흐름에 유지하고, 코드·계획·증거 전체 검사는 worker_threads의 한 검사 실행 흐름으로 분리한다. 전체 검사 관문은 비동기로 기다리며 매 관문에 새로운 세대·바인딩을 요구한다. 새 실행 경로는 기존 의미0.5 기반 제어 구조를 보존해 로컬로 검증하고, 새 의미0.6을 실제 운영 경로에 연결하는 작업과 실제 프로브·평가는 다음 단계로 둔다.

**Tech stack:** 현재 Node.js ESM, worker_threads, performance.now, 기존 파일 증거·스키마 검사. 설치 없음. Git 저장소가 아닌 폴더이므로 사용자가 승인한 별도 사본으로 격리한다.

## 1. 범위와 보존

- [x] 원본 명세4901파일을 새 폴더에 복사하고 해시 확인. 원본·실패 원응답 수정0.
- [x] 새 사본의 경로 메타데이터2개는 원바이트 보관 후 재연결. 초기 코드 SHA와 기존1383통과 증거 일치 확인. 같은 코드를 불필요하게 전체 재실행하지 않음.
- [x] 새 의미0.6의 private audit 절대 경로6개를 정확한 원래 descriptor와 동일 사본 바이트 사이에서만 연결한다. 임의 부모 폴더 접근·basename fallback은 금지한다. `candidate/v06/contracts.mjs` 사본 변경 전 바이트를 보관하며 의미·규약·기대표204개·승인 자료는 바꾸지 않는다.
- [x] 원본, 구 v05/v06, 기존 controller/transport 파일은 보존한다. 신규 기능은 `candidate/latency-v01`, 필요 시 `candidate/controller-latency-v01`, `candidate/transport-latency-v01`으로 분리한다. 기존 코드를 복제할 경우 바뀐 부분과 단순 복제를 인계 기록에 구분한다.

## 2. 모듈과 인터페이스

다음 계약을 유지하되 파일 분해는 같은 책임 안에서 조정할 수 있다. 기존 함수 호출 지점은 실제 코드를 확인하고 빠짐없이 await한다.

| 경로 | 책임 |
|---|---|
| candidate/v06/audit-relocation.* | 고정6개의 private descriptor만 동일 사본 바이트에 대응. 독립 의미 변화 없음 |
| candidate/latency-v01/monitor.mjs | 빠른 제어, 차단 고정, 단일 worker 요청, 세대·바인딩 검사, 비동기 관문 |
| candidate/latency-v01/worker*.mjs | 기존 순수 무결성 검사 호출, 요청·결과 연결, 오류/종료 분리. 전송·프로브 호출 없음 |
| candidate/latency-v01/integrity*.mjs | 기존 checkCurrent의 코드·계획·local proof·권한 종속·환경 검사 유지. 검사 자산을 임의 통과시키지 않음 |
| candidate/latency-v01/timing.mjs | 허용된 단계명·단조 시계(ms)·상태만 저장, 원문·인증·토큰 비밀 미기록 |
| candidate/controller-latency-v01/* | 준비→원문 검토→전송 직전→raw 보존→채택→슬롯/배치 공개 관문 연결. 기존 선행 배치·실패/불명·재호출 차단 유지 |
| candidate/transport-latency-v01/* | runtime·appserver의 단계 계측, 실제 turn/start를 쓰기 직전 비동기 관문/빠른 재확인 |
| candidate/test/m07-latency-*.test.mjs | L02~L07과 이동 경로, 정상·오류·취소·저장 실패의 로컬 회귀 |
| records/latency-v01/benchmark-* | L01 사전 고정 계획·측정 코드·개별 원시 결과·집계. 실제 모델 실행과 분리 |

관문 사용 형태:

```javascript
await monitor.gate('initial_preparation');
const response = await monitor.track(() => transport.invoke({
  signal: monitor.signal,
  beforeDispatch: () => monitor.gate('before_turn_start'),
  assertCurrent: () => monitor.assertCurrent(),
}));
// raw bytes are preserved before interrupted/invalid responses are rejected.
await monitor.gate('after_raw_preserved');
await monitor.gate('before_adoption');
await monitor.gate('before_slot_publication');
await monitor.gate('before_batch_publication');
```

이는 인터페이스 계약이다. `before_turn_start`는 런타임 읽기·격리·App Server 초기화 이후 실제 `turn/start` 직전에 연결해야 한다. 고수준 invoke 이전 호출로 대체하지 않는다. 네트워크·런타임·auth는 로컬 시험에서 명시적인 가상 경계로 대체하며 생산 코드에 몰래 통과 우회를 넣지 않는다.

## 3. 빠른 검사와 worker 계약

- [x] 제어 action·authorized·정확한 바인딩·요청·직접 권한 파일 바이트를 빠르게 확인한다. pause/cancel/change·철회·누락·손상을 관측하면 즉시 고정하고 활성 신호를 중단한다. 파일 복원 뒤 자동 재개0.
- [x] 무거운 순수 검사에는 기존 조건 전부가 포함된다. 주기 검사는 기존 `checkCurrent(full:false)`를 유지하며, 최초 준비·전송·채택·공개의 필수 관문은 새 `full:true` 검사 완료가 필요하다. `inspection_kind`를 요청·응답에 묶고 필수 관문이 background 검사로 위장하지 못하게 한다. 주 처리 흐름에서 전체 checkCurrent를 다시 주기 실행하지 않는다.
- [x] 각 요청에 유일한 generation/checkpoint와 코드·계획·요청·권한·증거 descriptor를 묶고 결과가 정확히 같은 요청에 속하는지 확인한다. 메시지 불일치, 오래된 세대, 중단 전 작업의 뒤늦은 성공은 채택하지 않는다.
- [x] 무거운 검사는 최대1개. 진행 중 타이머는 새 작업을 무한히 쌓지 않는다. 필수 관문은 과거 성공을 재사용하지 않고 새 검사를 요구하며, 경쟁 요청은 제한된 방식으로 직렬화/차단한다.
- [x] stuck worker 동안도 빠른 제어를 계속 읽는다. worker error·messageerror·예상 밖 exit·검사 failed/unavailable은 차단한다. 알려진 failed를 뒤의 unavailable로 덮지 않는다. 임의 제품 실행 시간 한도는 추가하지 않는다.
- [x] worker는 검사 코드와 descriptor만 받으며 모델 전송·프로브를 실행하지 않는다. 실제 권한을 가상 자료에서 만들지 않는다. test-owned worker/graph를 쓰는 경우 가상 출처와 바꾼 경계를 기록한다.

실패부터 검사한다:

```javascript
const pending = monitor.gate('before_turn_start');
changeControl({ action: 'cancel' });
await assert.rejects(pending);
assert.equal(monitor.signal.aborted, true);
restoreControl();
await assert.rejects(monitor.gate('before_adoption'));
assert.equal(dispatchCount, 0);
```

별도 실제 worker·가상 자료를 사용해 현재 제어만 바꾸며, 위 검사는 제품의 관문·타이머·메시지 경로를 통과해야 한다.

## 4. 계측·로컬 비교의 고정 조건

- [x] L06: runtime read / hash / version, 격리 준비, appserver 자료 준비, 초기화, 실제 dispatch, raw 저장의 start/end/실패 시각을 분리한다. `duration_ms = end_monotonic_ms - start_monotonic_ms`, 단조 시계 기준·상관용 UTC를 기록한다. 프로세스 CPU에는 worker가 포함됨을 밝힌다. 동기 CPU 측정과 벽시계 시간을 합산하지 않는다.
- [x] 정상·중단·단계 오류에서 누락 시각은 null/not_run으로 유지하고 0ms 성공으로 바꾸지 않는다. 기록 저장 실패도 출력/호출 관측을 잃지 않게 한다.
- [x] L01은 수정·로컬 검토 완료 뒤 1회 고정 비교한다. 자료4MiB(0x5A), 공통 prime40ms, 순서 `no_monitor → old_monitor → new_monitor → new_monitor → old_monitor → no_monitor`를 사전에 저장한다. 처음 새 경로는 첫 기준, 둘째 새 경로는 마지막 기준에 대응한다.
- [x] 기존 원본 경로의 같은 읽기 전용 전체 검사를 두 감시 방식에 연결한다. 가상 작업만 사용하고 실제 런타임·인증·모델을 실행하지 않는다. 비교 입력/검사 내용이 달라지면 속도 비교를 유효하다고 표시하지 않는다.
- [x] 통과 기준은 각 새 읽기가 `max(500ms, paired_baseline_ms * 20)` 이하, 주 처리 흐름의 단일 동기 검사 구간50ms 이하. 원시 CPU·읽기 시간·콜백 간격·동기 검사 구간을 보존한다. 측정 범위를 명시하고 bootstrap/worker drain을 숨기지 않는다.
- [x] 45초 보호는 가상 비교의 중단 장치일 뿐 제품 운영 한도가 아니다. 환경 부하 또는 실패를 보존하며 성공할 때까지 측정을 반복하지 않는다.

## 5. 검증과 보고

- [x] L02 제어6종·직접 권한 변조를 느린/stuck worker에 적용해 차단·복원 후 재개0 확인.
- [x] L03 code/local_proof/environment/permission과 계획·요청·근거 훼손을 실제 바이트로 시험하고 기존 검사의 누락0 확인.
- [x] L04 늦은 passed·세대/바인딩 혼합 거부, 이미 도착한 raw 및 호출1/0/불명 유지.
- [x] L05 최대 동시 검사1·bounded queue, worker throw/exit/messageerror, dispose 후 늦은 결과 무시.
- [x] L06 계측 경계·계산·비밀 미기록을 로컬 가상 App Server 경로로 확인.
- [x] L07 선행 배치 전체 유효·부분 캐시 재개 금지·raw 보존·저장 실패·승인 범위·R3-B·204분류 불변 확인. 새 실제 평가0 유지.
- [x] 독립 검토 SPEC-01 보강: 마지막 잠금 정리/저장 실패가 이전 완료 기록으로 가려지지 않도록 새 경로의 최종 확인 기록을 필수로 한다. 각 발행 시도의 시작·완료·보고서·최종 확인을 정확한 바인딩/바이트로 대조하고, 실패 표시 저장이 불가해도 미완료 시도가 남으면 후속 배치를 차단한다. 정상 재조회·전체3배치, 완료 기록 변조, 누락/실패 구분, 이전 성공 기록 오용을 함께 검사한다. 구 evidence/원응답은 바꾸지 않는다.
- [x] 의미0.6 이동 전 RED와 각 기능 RED를 보존하고 지정한 파일이 없으면 검사 실행기는 차단한다.

```powershell
node candidate/scripts/run-tests.mjs latency-v01-red candidate/test/m07-latency-monitor.test.mjs
node candidate/scripts/run-tests.mjs latency-v01-targeted candidate/test/m07-latency-monitor.test.mjs
node candidate/scripts/run-tests.mjs latency-v01-full
```

실제 검사 파일이 분리되면 해당 경로를 빠짐없이 지정한다. 요구사항 검토→수정→코드 품질 검토→수정 후 부모가 전체 검사를1회 수행한다. 추가 변경이 없고 통과하면 재실행하지 않는다. L01은 전체 검사와 동시에 실행해 부하를 섞지 않는다.

### 첫 전체 실패 뒤의 로컬 검사 보강

첫 전체 실행은 1,472개 중 1,464 통과·3 실패·5 시간초과 취소로 보존했다. 별도 Node 진단에서 시간초과된 body/finally가 계속되어 다음 검사의 전역 파일 오류 주입을 해제하거나 다른 검사의 쓰기를 집계하는 순서를 재현했다. 고정 대기 뒤 assertion 실패 시 Worker 정리가 빠진 경로도 확인했다. 제품 코드의 새로운 결함으로 단정하지 않는다.

- [x] 영향받은 latency 검사 5개와 해당 fixture 지원을 보강한다. 오류 주입을 fixture 경로와 소유별로 분리하고, 취소·예외 뒤 자원 정리와 body 종료를 확인한다. 실제 Worker 관측 신호를 기다리며 단순 sleep 증가로 대체하지 않는다.
- [x] 기존 `candidate/scripts/run-tests.mjs` 원바이트를 보존한다. 별도 `candidate/scripts/run-tests-latency-v01.mjs`는 같은 전체 선택·준비 검사·전후 코드 해시·원출력·proof 규칙과 명시적 파일 동시성 4를 사용한다. 실패·취소·건너뜀·todo·관측 누락을 통과로 인정하지 않는다.
- [x] 수정본의 좁은 회귀와 별도 요구사항·품질 재검토를 마친 뒤 부모가 새 버전 전체 실행을 수행한다. 첫 실패는 그대로 두며, 새 통과가 기존 기본 병렬 실행의 성공을 소급 증명하지 않는다. 검사 전용 정리·관측 한도는 제품 운영 한도가 아니다.

보완 후 전체 검사 명령:

```powershell
node candidate/scripts/run-tests-latency-v01.mjs latency-v01-full-v02
```

위 실행도 종료 결과와 코드 해시를 확인해야 통과로 표시한다. 이 보강안을 작성한 시점에는 L01이 미실행이었다. 새로운 전체 통과 증거 이후 기존 고정 계획으로 한 번만 실행하며, 최종 상태는 별도 결과 문서에 남긴다.

- [x] 새 MD에 실제 L01~L07 결과, 실패·미완료·미검증을 구분하고 원본/사본/새 파일 명세와 재개 안내를 저장한다.
- [x] 실제 기존 평가2/18, R3-B 미확정, 정확한 B 승인만 유지. 일관성→정확성→비용관리 순서 유지. 새0.6 실제 연결·프로브·실제 평가·일반 성능 개선 주장은 보류한다.

근거 설계: [지연 A안·L01~L07 원본](../../ai-review-planning/2026-12-06-n05-m07-observation-boundary-v03/latency-investigation-v01.md). 구현 API 참고: [Node.js worker_threads 공식 문서](https://nodejs.org/docs/latest-v24.x/api/worker_threads.html), [performance 공식 문서](https://nodejs.org/docs/latest-v24.x/api/perf_hooks.html). 현재 로컬 Node24.18.0에서 쓰는 API를 로컬 검사로 확인하며 설치·업데이트하지 않는다.

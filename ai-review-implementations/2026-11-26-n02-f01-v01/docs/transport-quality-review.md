# N02 전송 계층 CODE QUALITY 검토

2026-11-26 (Asia/Seoul). 검토 대상은 `transport/appserver.mjs`, `codex.mjs`, `development-inputs.mjs`, `run-development.mjs`, `preflight.mjs` 및 전송 시험이다. `src/`는 연결부 확인에 필요한 부분만 읽었으며 별도 소유자의 검토·수정 범위다.

**최종 판정: 발견한 중요 결함 Q01–Q05의 수정과 회귀를 확인했으며, 현재 검토 범위에서 실제 개발 연결을 막는 열린 중요 결함은 없다.** 최종 전송 시험을 직접 실행한 결과는 **23 passed, 0 failed**다. 아래 최초 발견과 중간 재검토는 실패 근거를 보존한 이력이고, 현재 상태는 뒤의 최종 확인 표를 따른다.

이 판정은 동결된 기본 6사례의 개발 연결을 위한 코드 품질 검토다. 실제 모델 가용성·F01 의미 정확성·N02 전체 완료는 아직 확인하지 않았다. 실행 전 manifest 동결과 별도 core 검토 조건은 그대로 유지한다.

실제 모델 호출·설치·live `run-development.mjs` 실행은 하지 않았다. 기존 원본·실패한 preflight 기록·전송 소스는 변경하지 않았다. 추가 재현은 `node -e`로 실행한 합성 child와 별도 임시 디렉터리만 사용했다.

## 중요 발견 사항 — 최종 수정 확인 완료, 최초 재현 이력

### Q01 — 실패 후 지연된 config/read 응답의 비밀 값 마스킹 누락

- 위치: [appserver.mjs](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs)의 수정 전 46행, 63–66행.
- 원인: `fail()`이 `pending`을 비운다. 출력 마스킹은 응답 ID가 아직 `pending`에 있고 그 method가 `config/read`일 때만 적용된다. 따라서 오류가 먼저 처리된 뒤 이미 파이프에 들어온 config 응답을 읽으면 원본 설정이 로그에 남는다.
- 재현: 모의 child가 `config/read`를 받은 뒤 하나의 stdout write에 `{"id":900,"method":"unexpected/approval","params":{}}`와 해당 config 응답을 순서대로 보냈다. 설정 안에는 실제 비밀이 아닌 `SYNTHETIC_REDACTION_MARKER`만 넣었다. 전송은 failed였지만 `stdout.raw.jsonl`에 이 값이 그대로 보존됐다.
- 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-probe-TL5wWX/config-redaction-after-failure/`. probe 결과 `synthetic_marker_persisted=true`.
- 영향: 취소·프로토콜 오류 뒤 수신된 설정에 실제 connector URL/자격 증명 값이 있다면 의도한 기록 경계를 벗어날 수 있다.
- 필요한 최소 조치: 마스킹할 요청 ID를 pending promise 수명과 독립적으로 유지한다. 실패 뒤 buffered config 응답을 넣는 회귀를 추가한다. 실제 자격 증명을 시험에 사용하지 않는다.
- 중간 수정본의 추가 재현: 잘못된 JSONL 한 줄 뒤 config 응답을 같은 write로 보내면 parser의 조기 return이 남은 `carry`를 원본으로 저장했다. `<USER_HOME>/AppData/Local/Temp/n02-quality-config-tail-WpfjaV/capture/`에서 `SYNTHETIC_CONFIG_TAIL_MARKER`가 남는 것을 확인했다. 이 분기도 최종 수정과 회귀에 포함됐다.

### Q02 — completed 후 감지한 오류가 이미 확정된 성공을 취소하지 못함

- 위치: [appserver.mjs](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs)의 수정 전 46행, 62행, 78행, 89–112행.
- 원인: `turn/completed`가 `finished=true`와 promise resolve를 먼저 설정한다. 그 뒤 `fail()`은 `finished` 때문에 오류를 따로 저장하거나 성공을 무효화하지 않는다.
- 재현 A: 하나의 stdout write에 `turn/start` 응답, 정상 final, completed, `{INVALID}\n`를 보냈다. 전송이 `status=completed,error=null`로 resolve했다.
- 재현 B: 정상 final, completed 뒤 두 번째 final을 같은 write로 보냈다. `Multiple final messages` 분기에 진입해도 결과는 똑같이 completed였다.
- 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-probe-TL5wWX/malformed-after-completed/`와 `second-final-after-completed/`의 `transport.json` 및 `stdout.raw.jsonl`.
- 영향: 어댑터가 자신이 발견한 잘못된 프로토콜을 성공으로 반환하여 후속 검사·채택 경로에 넘긴다. 입력/출력 JSON 검사는 전송 사건의 이 오류를 대신 판정하지 못한다.
- 필요한 최소 조치: fatal error를 완료 promise와 별도로 단조롭게 보존하고 반환 직전 확인한다. 정리용 프로세스 종료와 예상치 못한 종료를 구분한다. completed 이후 오류·복수 final·예상치 못한 EOF 회귀를 추가한다.

### Q03 — 초기화 단계의 EOF 뒤 새 RPC가 영구 대기할 수 있음

- 위치: [appserver.mjs](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs)의 수정 전 48–49행, 54행, 98–106행.
- 원인: config 응답 직후 child가 종료하면 `localSkillPaths()`/파일 쓰기 await 동안 close 처리가 먼저 실행될 수 있다. 이후 코드가 종료된 stdin에 `thread/start`를 쓰고 새 pending promise를 등록한다. 기존 `fail()` 호출은 이 미래 promise를 거부할 수 없다.
- 재현: child가 initialize와 config/read에 정상 응답한 뒤 config 응답의 stdout write callback에서 `process.exit(0)`했다. 어댑터가 자체적으로 종료하지 않아 모의 probe만을 위한 1초 watchdog으로 abort해야 했다. 기록은 원래 EOF 실패가 아닌 cancelled가 됐다.
- 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-close-probe-trOW7A/capture/transport.json`. 출력: `PROBE_WATCHDOG: unresolved after 1 second`; 이후 `Cancelled by caller`.
- 영향: 실제 실행이 응답을 영원히 기다리며 정상적인 실패 기록도 남기지 못한다. 인위적 생산 시간 상한이 아니라, 이미 관측된 EOF/fatal 상태에서 후속 RPC를 즉시 거부하면 해결할 수 있다.
- 필요한 최소 조치: `rpc`/`send` 진입에서 종료·fatal 상태를 확인하고 await 사이 초기화 진행을 중단한다. watchdog은 회귀 시험용이며 실행 정책 상한을 새로 추가하지 않는다.

### Q04 — JSON null을 받으면 예외가 기록 경로 밖으로 탈출함

- 위치: [appserver.mjs](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs)의 수정 전 62–65행.
- 재현: initialize 요청을 받은 합성 child가 `null\n`을 보냈다. `JSON.parse`는 성공하지만 다음 `m.id` 접근이 TypeError를 던져 Node 프로세스가 exit 1로 끝났다.
- 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-envelope-probe-JvYXSC/capture/`. 오류는 `Cannot read properties of null (reading 'id')`, 초기 검토 시 63행이었다.
- 영향: `stdout.raw.jsonl`·`transport.json`을 쓰기 전에 프로세스가 종료하므로 잘못된 프로토콜과 실패 원인이 정규 기록에서 사라진다.
- 필요한 최소 조치: 최소 JSON-RPC object 여부를 필드 접근 전에 검사하고 기존 기록 가능한 실패 경로로 처리한다. 새 스키마 프레임워크는 필요하지 않다.

### Q05 — 원출력 저장 중 발생한 취소가 completed로 반환됨

- 위치: 최초 검토 [appserver.mjs](../../2026-11-30-f01-presentation-handoff-v01/candidate/transport/appserver.mjs) 115–139행 및 [run-development.mjs](../../2026-12-01-f01-resume-v02/candidate/transport/run-development.mjs) 24–38행. 첫 수정본의 해당 전송 위치는 123–148행이다.
- 원인: 프로세스 정리 시작 시 abort listener를 제거하고 이후 여러 파일 저장 await를 수행한다. 그 사이 signal이 취소돼도 반환 전 signal 상태를 재검사하지 않는다.
- 재현: 정상 모의 child를 실행하고 `fs.watch`가 `output.raw.json` 생성 사건을 받으면 실제 AbortController를 abort했다. 전송은 `abort_observed=true,signal_aborted=true`인데 `status=completed`로 resolve했다. 생산 실행의 시간 상한이나 모형 호출은 사용하지 않았다.
- 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-late-abort-ELJgko/capture/`.
- 영향: runner의 SIGINT는 batchAbort를 통해 전송에 연결되지만 runtimeProvider는 `control=none`을 제공한다. 이 시점의 batch 중단을 전송이 놓치면 core가 출력을 채택하고 합성 질문 sink로 전달할 수 있다. SIGINT를 허구의 F01 사용자 지시로 꾸미지 않고도 반환 직전 취소를 확인할 수 있어야 한다.
- 필요한 최소 조치: 반환과 기록 확정 경계까지 실제 signal 취소를 유지·확인하고 이미 관측한 output/usage를 보존한 실패로 연결한다. 반환 직전 core/runner 경계도 실제 batch 중단을 존중해야 한다.
- runner의 별도 정적 확인: 결과 파일 쓰기 await 동안 SIGINT가 발생하면 `stopAll=true`이지만 아직 waiter가 없다. 현재 코드는 이 값을 다시 확인하지 않고 `nextCommand()`에 들어갈 수 있다. 명시적 중단을 기록한 뒤 새 원장 대기를 시작하지 않도록 중단 latch를 대기 직전에도 검사해야 한다.

## 첫 수정본 재검토

직접 다시 실행한 `node --test transport/*.test.mjs`는 **19 passed, 0 failed**였다. Q01의 configReadIds 독립 유지, Q02의 fatalError latch, Q03의 닫힌 child에 대한 RPC guard를 확인했다. Q04의 null 재현도 새 시험에서 기록 가능한 failed로 바뀌었다.

다만 object 형태의 잘못된 protocol 자료는 여전히 stdout callback 내부에서 예외를 일으킬 수 있다. 숫자 `method`를 보내는 추가 probe는 실제로 `m.method?.startsWith is not a function`으로 exit 1을 재현했다(`<USER_HOME>/AppData/Local/Temp/n02-quality-method-probe-mg95KM/capture/`, 첫 수정본 76행). object `agentMessage.text`의 `Buffer.from`도 같은 종류의 처리다. null 하나만 막는 대신 동일 handler의 파싱/필드 처리 예외를 기존 실패 기록 경로로 수렴시킬 필요가 있다. Q05도 이 시점에는 수정 확인 대기다. 따라서 19개 시험 성공을 최종 승인으로 해석하지 않는다.

## 최종 수정 확인

최종 코드 읽기와 `node --test transport/*.test.mjs` 재실행으로 **23 passed, 0 failed, 0 skipped**를 직접 확인했다. 구현 담당자가 보존한 [green-03](../../../PUBLICATION.md#omitted-evidence)도 같은 시험 집합의 기록이다. 초기 [red 기록](../../../PUBLICATION.md#omitted-evidence)과 이 문서에 적은 별도 Temp 재현을 구분하며, 모든 추가 시험을 수정 전에 정식 red 파일로 저장했다고 주장하지 않는다.

| 발견 | 현재 구현 및 확인 | 판정 |
|---|---|---|
| Q01 | configReadIds를 pending과 독립 유지하고 method 자료형 검사보다 먼저 마스킹한다. JSON 파싱 실패 뒤에도 완성된 후속 줄을 처리한다. EOF의 알려진 config 응답·미완성 config 조각도 마스킹한다. 실패 뒤 config·malformed-before-config 회귀 통과. 별도 EOF probe에서 완성 JSON/부분 JSON 모두 marker 미보존 확인 | 해결 |
| Q02 | fatalError를 별도로 유지하고 완료 후·프로세스 정리 후·최종 기록 전 확인한다. hostClosing으로 의도한 정리 종료를 구분한다. completed 뒤 malformed JSON과 복수 final 회귀 통과 | 해결 |
| Q03 | rpc/send가 fatal·closed·non-writable 상태에서 새 pending 작업을 만들지 않는다. config 직후 child 종료 시험이 watchdog 취소에 의존하지 않고 failed로 종료 | 해결 |
| Q04 | object envelope, method 문자열, final text 문자열을 검사해 callback 예외 대신 기록 가능한 실패를 만든다. null·숫자 method·숫자 final text 회귀 통과 | 해결 |
| Q05 | abort listener를 저장 종료까지 유지하고 반환 직전 취소를 확인한다. 이미 transport.json을 쓴 뒤 취소되면 원본을 덮어쓰지 않고 보충 기록을 만든다. fs.watch 저장 중 취소 회귀 통과. runner는 stop latch를 대기 전/결과 저장 후 재확인하고, batch 중단 시 runtimeProvider가 unavailable 관측을 만들도록 해 core의 다음 채택/전달 gate를 차단 | 해결 |

최종 코드 위치는 `appserver.mjs` 43–54행(오류 latch/RPC), 64–104행(기록·검사), 125–162행(종료·tail·취소 보존), `run-development.mjs` 22–38행과 54행(대기/런타임/오류 전달)이다. EOF 추가 probe는 `<USER_HOME>/AppData/Local/Temp/n02-quality-config-eof-UXPtlE/{complete,partial}/`이며 실제 비밀 값은 사용하지 않았다. runner SIGINT 변경은 코드와 core 연결 계약을 대조한 확인이고, live runner를 실행한 관측은 아니다.

검토 중 생성된 [preflight-09](../../../PUBLICATION.md#omitted-evidence)도 읽었다. 설치된 실행 파일을 통과한 loopback success/failure/tool 분기에서 각각 `/responses` 1회, `tools=[]`, 예상하지 않은 인증 헤더 없음, 상태 completed/failed/failed를 기록한다. 이 검토자가 그 preflight를 재실행한 것은 아니며 실제 모델 호출은 0회다.

## 확인된 범위와 제한

| 항목 | 코드/시험에서 확인한 내용 |
|---|---|
| 실제 모형 호출 | 이 검토에서 0회. 기존 preflight-08도 loopback 합성 서버 기록이며 실제 모델 가용성을 입증하지 않음 |
| 기본 시험 | 수정 전 `node --test transport/*.test.mjs`를 직접 실행: 14 passed, 0 failed. Q01–Q04를 기존 시험이 검출하지 못함 |
| 설정 | 고정 model/effort/tier를 `thread/start` 반환과 비교한 후 생성. 도구 비활성·재시도 0의 설치본 근거는 수용된 SPEC/preflight-08 범위를 따름 |
| 원본 보존 | 새 artifact 디렉터리와 `wx` 생성 사용. 기존 run/preflight를 덮어쓰는 정상 경로는 발견하지 못함. Q04의 실패 기록 누락은 별도 결함 |
| 사용량 | 별도 probe로 raw r1=12를 두 번, r2=5를 한 번 주입해 17로 중복 제거됨을 직접 확인. 같은 raw 사건들과 thread total=24/last=5를 함께 넣으면 24를 사용함. 근거: `<USER_HOME>/AppData/Local/Temp/n02-quality-usage-probe-gugXrg/`. 원시 로그·실측 금액 부재·unknown null을 구분함 |
| 입력 경계 | `initialInput`은 원래 event/sources만 고르고 oracle·미래 답변 필드를 복사하지 않음. `replyInput`은 실제 sent·미답변 question ID와 채택된 이전 출력만 연결함 |
| 원장 흐름 | D02의 `requires_answers`를 검사하고 매 회차 실제 선택한 답변만 추가함. 답변 의미 매칭은 현재 세션 AI의 기록된 판단이며 자동 검사나 사용자 최종 의미 승인으로 간주하지 않음 |
| 사례 수 | runner는 동결 manifest의 case_ids를 각 한 번 순회하고 run 디렉터리를 재사용하지 않음. 최종 manifest가 D01·D02·D03·D07·D08·D12만 포함하는지는 아직 생성 전이라 확인하지 못함 |
| 실패 중단 | `execution_failure`는 batch를 중지하고 남은 사례를 not_run으로 남김. 검증 실패/원장 no_match는 해당 대화를 끝내며 다른 독립 사례가 이어질 수 있음 |
| 제어 | pre-abort/in-flight abort/저장 중 abort 시험 통과. runner SIGINT는 합성 F01 사용자 발언을 만들지 않고 batch abort로 표현하며 이후 runtime 관측을 중단함. core 자체의 채택/전달 직전 제어 검토를 대신하지 않음 |
| 모델 외부의 시험 정보 | `expected_next_ledger_id`와 원장 이유는 개발 controller 출력/기록에만 쓰이며 모델 입력 object에는 넣지 않음 |

## 비차단 유지보수 사항

- `appserver.test.mjs`의 “thread total usage overrides raw response/last usage” 시험은 실제로 rawResponse 사용량을 주입하지 않는다. 이름이 암시하는 raw+total 동시 입력과 responseId 중복 경로는 별도 회귀가 있으면 더 정확한 근거가 된다. 구현을 읽은 것과 해당 시험의 실행 범위를 구분한다.
- `run-development.mjs` 최종 69행의 잘못된 question ID 선택은 `replyInput`에서 throw되어 다음 호출을 차단하지만, 상위 catch가 없어 execution-summary를 남기지 못할 수 있다. 입력을 조작하거나 답변을 만들어 이어가지는 않는다. 현 수동 원장 controller는 정상 ID를 보내야 한다.
- runner의 stdin EOF는 현재 질문에 대한 답변 부재로 처리되어 해당 대화를 끝낸다. 명시적 `action=stop` 또는 SIGINT만 전체 batch stop이다. EOF를 전체 취소와 같다고 설명하지 않아야 한다.
- `preflight.mjs` 마지막 종료 코드 판정은 failure 모드의 요청 수가 1인지 검사하나 `status=failed` 자체는 검사하지 않는다. 현재 보존된 preflight-08은 실제로 failed여서 관측 결론을 바꾸지 않지만, 향후 판정 회귀에는 status도 포함하면 좋다.
- `codex.mjs`의 `runCodex`는 초기 조사용 경로다. 실제 후보 runner는 `runAppServer`를 호출한다. 전자를 동등한 도구 격리 경로로 바꾸어 쓰면 accepted SPEC 범위를 벗어난다.

전역 AGENTS 추가 문맥은 제거를 요구하지 않는다. 동결 manifest가 실제 추가 메시지 스냅샷/해시와 승인된 설정·자료를 연결하고 실행 관측과 대조해야 한다는 기존 조건을 유지한다. 모든 기존 실패 preflight는 그대로 보존한다. 품질 수정·모의 회귀만으로 N02 전체 완료나 실제 F01 성공을 표시하지 않는다.

## 초기 검토 코드 지문

아래는 Q01–Q04를 재현한 코드의 SHA-256이다. 수정 후 지문·재검사 결과는 별도로 추가한다.

| 파일 | SHA-256 |
|---|---|
| `transport/appserver.mjs` | `4942ba1c143994fd78450f816ba54c4ca1421d6f2ab7b4413b36d6c00845dafd` |
| `transport/codex.mjs` | `2fb830ca837162872196ea5495994f50e03126c1f21ad0d4746aa954e9005616` |
| `transport/development-inputs.mjs` | `58ffef006ffcd5146d3c05213bc639b731685e3ed3ddd6bc693763e4134029a3` |
| `transport/run-development.mjs` | `90d85665d62fa4ea2a72fd9c875873c81bc91dc4eba7af0a6a488f5fb7115ada` |
| `transport/preflight.mjs` | `bd0754ed2c39de58dac15d4cf9efc993240211634068095f932ca6598659cbe9` |
| `transport/appserver.test.mjs` | `c96276a8ca4d0989c22be868edd47e5624df075c87aa1995b3b80e677567b77b` |
| `transport/adapter.test.mjs` | `4f57672739a2d28e1b54bf18524c2c56002630cf0c688cd923e05015147bffca` |
| `transport/development-inputs.test.mjs` | `ea0c904885eaaf30e42dc1bda788e923869383d80d992a5db6a7f7d6a838ae83` |

## 최종 검토 코드 지문

초기 표에서 달라진 파일은 다음 세 개다. 다른 다섯 파일은 최종 재해시에서도 초기 지문과 같았다. 아래 코드에서 추가 변경이 생기면 해당 변경 부분은 다시 검토해야 한다.

| 파일 | SHA-256 |
|---|---|
| `transport/appserver.mjs` | `640cf3a504e4d33818834105c7137c630779bbcbec6568b0ba09e13f287851db` |
| `transport/run-development.mjs` | `d8b1fb05155ad2c65c3f674749ef4be18698cb2f084bdb7f44b8755c6c7b40f3` |
| `transport/appserver.test.mjs` | `33909e6baa33edaa290d4a16d69dcf2a59a21655422ed432aa4f699d2362c9fc` |

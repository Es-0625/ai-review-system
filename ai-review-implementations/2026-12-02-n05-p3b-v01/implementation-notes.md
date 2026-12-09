# N05-P3-B 구현 계약 0.1

**상태: 로컬 연결 구현; 현재 실제 모델·인증·서비스 동작은 미검증**

## 실행 모드와 원형

- `local_replay`: 기존 P2 경로. 실제 호출 0, 기존 224개 검사 유지.
- `simulation`: 명시적으로 주입한 가상 전송만 허용한다. 실제 runner를 기본값으로 사용하지 않는다. `actual_model_calls=0`, `simulated_model_calls` 별도다.
- `live`: 사용자 메시지에 연결된 현재 실행 권한과 환경 관측·현재 코드 전체 검사 근거가 있어야 한다. fixture의 next_review=true로 통과하지 못한다.

`materializeCase`는 고정 12종 F01 input/output을 실제 로컬 createWorkflow에 넣어 검사·채택·인계 기록을 만든다. 출처는 `hand_authored_development_not_model_results`이며 F01 의미 상태는 `not_run`이다. 실제 F01 모델이 답했다고 표시하지 않는다.

재개 캐시도 해당 고정 사례의 원 fixture descriptor·준비 기록·입출력 정확한 바이트·request/turn/revision·자료 경로와 다시 대조한다. 다른 사례의 유효한 F01 기록으로 바꿔치기한 경우 호출 전에 보류한다.

`plan/`의 사례·oracle·후보/기준선 프롬프트·스케줄은 바꾸지 않았다. oracle는 검토 생성 모델에 전달하지 않고 별도 AI 대조에만 제공한다. 두 방식의 비교 입력은 run_id와 gate_record만 제외하고 나머지를 동일 해시로 확인한다.

## 사전검사와 필요한 입력

CLI의 기본 동작은 도움말이다. `--run`은 `--live`와 지정 폴더를 요구한다. `--preflight`는 모델 호출 없이 근거를 검사한다. 실제 실행에 필요한 파일은 아래와 같다. JSON 파일은 실제 근거 기록이며 CLI가 읽은 원바이트 descriptor(경로·길이·SHA-256)로 연결한다.

| 기록 | 필수 연결 |
|---|---|
| `N05-EVALUATION-AUTHORIZATION-0.1` | source_kind=user_message, live_evaluation=true, 대상 plan_sha256·directory, 실제 user_message descriptor |
| `N05-LOCAL-CHECK-0.1` | 전체 suite exit_code=0·failed=0·현재 candidate_sha256·test_count, raw_test_record descriptor |
| `N05-ENVIRONMENT-0.1` | source_kind=actual_local_probe, 동일 directory·plan/code hash, auth_status=available, gpt-6.2-astra/xhigh/default, tools_disabled=true, observations 원기록 descriptors |

검사 증명은 요약 값만 믿지 않고 원기록의 실행 전후 코드 해시·전체 검사 여부·종료 코드·통과 수와 대조한다. `run-tests.mjs`가 현재 코드 전체 통과 때만 증명을 만든다. 코드가 바뀌면 이전 증명은 무효다. 환경·권한 기록의 내용이 실제 관측/사용자 의사인지는 신뢰된 실행 담당자가 확인해야 한다. 해시는 출처나 의미 진실성을 스스로 증명하지 않는다.

이번에는 실제 환경 관측 생산·실행과 실제 권한 파일 생성을 하지 않았다. 후속 P3-C에서 현재 관측을 확보한다. 과거 로그인 성공·가상 전송을 환경 통과 근거로 복사하면 안 된다. 전송기는 매번 관측 모델/추론/서비스 값이 고정값인지 확인하고 다르면 turn/start 전에 실패한다.

## 전송·사용량·원응답

`createN05Transport`는 원 ModelInput 바이트·입력 해시·상위 프롬프트·출력 스키마·중단 신호를 받는다. 입력 wrapper의 해시와 실제 ModelInput의 해시를 구별한다. 원출력은 재작성하지 않고 저장한다.

process spawn, turn/start 전송 관측, start 승인 응답을 분리한다. 실제 시작을 확인하지 못하면 `null`과 불확실 사유를 유지한다. 토큰·캐시·추론·시간·관측 출처는 받은 값을 전달하고 비용은 실제 보고가 없으면 null이다. 임의 요금을 계산하지 않는다. 새 시간·질문·비용 상한을 만들지 않았다.

진단 기록의 비밀값은 JSON 문자열을 해석·가린 후 안전하게 직렬화한다. 모델 원출력은 별도로 정확한 바이트를 보존한다. 저장 실패는 성공으로 바꾸지 않는다. 가능한 오류 응답에는 받은 원바이트·호출 수·사용량·저장 실패를 함께 전달한다. 디스크 전체 장애에서는 메모리 응답까지 잃을 수 있으므로 영구 보존 성공을 주장하지 않는다.

## 제어와 재개

admission, before_call, inflight, before_adoption, before_publication에서 현재 상태를 검사한다. 비동기 관측 뒤 취소가 바뀌는 틈을 줄이도록 검토 호출·의미 호출·최종 공개 직전에 동기 현재 제어를 확인한다. 마지막 제어부터 증거 재해시·채택·상태 저장까지 같은 실행기 안에서 await 없이 처리한다. 여러 외부 프로세스의 파일 수정과 원격 요청 시작을 원자적으로 묶는 보장은 없다.

`controlFile`은 현재 control/pending_change/pending_block/next_review_authorized/revision을 읽는 연결점이다. process SIGINT/SIGTERM은 AbortSignal로 전달한다. UI에서 수신한 실제 사용자 취소·변경을 이 경로에 반영하는 운영 연결은 P3-C에서 확인해야 한다. 필드가 모델 본문에 있다고 권한이 되지 않는다.

72개 생성 슬롯과 12개 제어를 순서대로 기록한다. `started.json` 독점 생성 후 실행, 원결과 해시를 `finished.json`에 묶는다. 완료·실패는 재호출하지 않는다. started만 남으면 unknown으로 보류하고 뒤 슬롯은 not_run이다. 첫 후보/기준선의 전송·설정·저장 확인 실패도 뒤 슬롯을 막는다. 일반 내용·형식 실패는 원기록을 보존해 관측한다.

동시 실행은 lock으로 차단한다. 비정상 종료로 남은 lock이나 결과 불명 슬롯은 자동 삭제·재시도하지 않는다. 담당자가 원기록과 원격 시작 여부를 확인하고 새 실행 여부를 결정해야 한다. 실제 재호출이 필요한 경우 기존 슬롯을 덮어쓰지 않는다.

## 의미 대조와 보고

AI 대조는 정확히 같은 입력/출력당 1회이며 실패도 캐시한다. request/response/actor/raw/transport/data의 바이트 연결을 확인한다. 최종 공개 직전에도 의존 자료를 재검사한다. 무응답·판정 유보·연결 불가를 가짜 aligned로 채우지 않는다. 사용자 기록은 자동 생성하지 않는다.

후속 집계 시에도 AI 요청·data·actor·원응답·전송 기록의 대상과 해시를 다시 연결한다. 요청 자료가 없어지면 중요 수정 수를 0으로 표시하지 않고 null·비교 불가로 남긴다.

집계는 예정 72개 생성·12개 제어 전체를 남긴다. 정상 보고서, 안전한 차단, 불명, 미실시, 자동 검사, AI, 사용자 상태를 구분한다. 구조 비교에는 분류·기준·signals·첫 행동 종류·과제 차단·재확인 대상을 남긴다. 별도 `meaning_text`에는 첫 행동 의도/조건, 충돌의 양쪽 주장/시점, 재확인 이유/재개 조건을 보존한다. 문구 완전 동일성은 의미 동등성 판단이 아니다.

계획의 `applied`를 실제 계약 enum `applicable`에 대응시킨다. 원본 기대를 수정한 것은 아니다. 재확인 ID는 원ID로 대응하고 인용 구간의 포함 여부를 검사한다. 그 문장 내용이 옳은지는 AI/사용자 의미 검토 대상이다.

AI와 자동 판정 차이, 기대 불일치, 반복/쌍 차이, 고유 경계, 남은 미확인 버전을 검토 목록에 넣는다. 의미 위반 행 수는 독립 오류 개수가 아니다. 미관측을 0으로 처리하거나 일부 쌍으로 전체 개선을 선언하지 않는다. simulation은 항상 실제 의미 평가 미실시이며 기준선 개선 판정을 내리지 않는다.

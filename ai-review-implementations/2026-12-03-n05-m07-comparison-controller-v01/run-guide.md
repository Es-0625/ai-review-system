# 고정 원출력 비교 제어기 사용·재개 안내

2026-12-03 · Asia/Seoul. **전체 위치: M1 → N05-P3. 이 폴더는 비교 제어기 적용·로컬 검사 자료다. 실제 36건 평가 결과가 아니다.**

## 입력과 비교 단위

`comparison-plan/plan.json`에 D11 원출력 여섯 개와 두 평가기, E1–E3 반복의 36슬롯을 고정했다. D11-R1-B에서 R1은 과거 생성 반복, B는 과거 기준선이다. 이번 OLD/NEW는 의미 평가 규약의 구·신 버전이며 과거 생성 후보/기준선과 다른 축이다.

두 버전의 입력 원문·원출력·기존 기대 필드는 같다. NEW의 M07 개발 기대 보강과 프롬프트·스키마·관계 검증이 의도한 변경이다. 이 실험은 프롬프트 한 문장의 효과만 분리하는 시험이 아니다. 과거 AI 판정과 별도 개발 권고 라벨은 모델에게 주지 않는다. 기존 의미 평가기가 제거하던 요청 식별자·source_binding을 그대로 제외하며, 실제 근거 ID까지 지우는 것은 아니다. 모든 자연어에서 출처를 추정할 수 없도록 익명화했다는 주장은 하지 않는다.

구 0.1의 평가 실패 분류는 보존한다. 같은 형식 오류를 OLD가 unavailable, NEW가 failed로 남길 수 있으므로 무효·미관측과 의미 위반은 별개로 비교한다. NEW의 형식 요구를 구버전까지 낮추지 않는다.

## 로컬 재현

원본 보존을 위해 이 폴더를 직접 재실행해 자료 목록을 변경하지 말고 새 폴더에 candidate·legacy·plan·comparison-plan·reference·scripts와 records/preparation.json을 복사한다. 나머지 records의 과거 검사 결과를 새 실행의 증거로 사용하지 않는다. 원본 참조 경로는 유지하고 새 사본의 코드·계획 해시를 검사한다. 기존 Node.js 설치 외에 패키지는 필요하지 않다.

새 사본의 루트에서:

```powershell
node candidate/scripts/run-tests.mjs comparison-recheck
node scripts/demo-comparison.mjs
```

두 번째 명령은 명시적 합성 응답 36개로 **실제 두 보존 평가기의 형식·관계 검사와 제어기**를 확인한다. 모델을 호출하지 않는다. B=violation/C=aligned라는 합성 응답은 검사를 위해 작성한 값이므로 정확성 개선의 관측값으로 읽지 않는다.

원출력·전송 기록·평가 기록은 실행별 하위 폴더에 남고, 상위 `records/*-local-demo.json`이 결과·MD 보고서를 연결한다. 일반 API는 `runMeaningComparison(options)`이며 시뮬레이션은 명시적인 `transportFactory`가 필수다.

## 향후 실제 36건 실행에 필요한 것

현재 폴더에는 실제 실행 허가나 현재 환경 관측을 만들어 넣지 않았다. 다음 실행 폴더에 아래 자료를 연결한 뒤 사전검사가 모두 통과해야 한다.

1. 현재 사용자의 실제 36건 비교 지시와 이를 연결한 `N05-COMPARISON-AUTHORIZATION-0.1`: `scope=fixed_output_meaning_only`, `planned=36`, `generation_calls=0`, `live_evaluation=true`, `source_kind=user_message`, 원 사용자 메시지 descriptor, 실행 폴더·현재 코드·계획 해시.
2. 현재 코드의 전체 로컬 통과 원기록과 `N05-LOCAL-CHECK-0.1` descriptor. 과거 585 통과를 새 코드의 통과로 바꾸지 않는다.
3. 같은 실행 폴더·코드·계획에 연결된 현재 `N05-ENVIRONMENT-0.2` 관측. 실제 실행 파일·인증·모델/설정·추가 지침/도구 차단·전송 사전검사·제어 검사 근거를 확인한다. 이 단계의 실제 사전검사는 이번에 실행하지 않았다.
4. 현재 사용자 제어 파일. 계획 해시가 맞는 다음 구조를 사용한다. `revision=1`은 비교 제어 규약의 고정 회차이며 F01의 accepted_revision을 대체하지 않는다.

```json
{
  "schema_version": "N05-COMPARISON-CONTROL-0.1",
  "action": "none",
  "authorized": true,
  "plan_sha256": "실제 비교 계획 묶음의 SHA-256",
  "revision": 1
}
```

위 해시 설명은 실행 가능한 값이 아니다. 실제 계획 파일의 해시로 채운다. action은 none/pause/cancel/change다. authorized=false는 권한 철회다. 누락·잘못된 파일도 확인 불가로 차단한다. 앱의 중지 버튼과 파일 쓰기를 연결한 UI 기능을 구현한 것은 아니다.

설정 JSON에는 `directory`, `planDirectory`, `executionMode=live`, `authorizationRef`, `localCheckRef`, `environmentEvidenceRef`, `controlFile`, 필요한 `roots`를 넣는다. 각 Ref는 record_ref·bytes·sha256 구조다. 다른 실행 코드 폴더를 bundleDirectory로 주거나 일부 슬롯만 고르는 필터는 허용하지 않는다.

```powershell
node candidate/scripts/compare-meaning.mjs live-config.json
```

이 명령은 실제 실행 단계에서만 사용한다. 설정·권한·환경이 없으면 호출 전 보류한다. 실행 종료와 의미 품질 통과는 별개이며 종료 코드 0은 36슬롯 처리가 끝났다는 뜻이다. 실패·무효 건수는 결과 JSON과 MD에서 별도로 확인한다.

## 중단과 재개

- 입력·계획·코드·모드·권한·제어 파일 경로의 실행 연결이 달라지면 기존 슬롯을 재사용하지 않는다.
- 종료가 기록된 슬롯은 다시 호출하지 않는다. 현재 근거를 다시 읽어 누락·변조를 별도 검사로 기록하며 원결과와 finished 파일은 수정하지 않는다.
- 종료가 확인된 실패는 원래 실패 분류를 보존하고 다음 예정 슬롯으로 진행한다. 상위 어댑터가 종료 필드를 생략한 경우에는 해시와 관측 내용이 일치하는 하위 원기록의 종료 확인을 사용한다.
- 시작만 있고 종료가 없으면 unknown이다. 자동 재호출하지 않으며 이후 새 슬롯도 차단한다. 실제 사용량이 확인되지 않으면 null로 남긴다.
- 실행 도중 취소·보류·변경·권한 철회 또는 제어 읽기 실패가 있으면 현재 전송에 중단 신호를 보내고 남은 슬롯을 중단한다. 이미 도착한 바이트는 보존하며 유효한 의미 비교로 채택하지 않는다.
- 제어로 중단한 완료 슬롯이 있는 회차는 같은 폴더에서 자동으로 이어 가지 않는다. 사용자 결정 후 새 회차 계획/폴더로 남은 범위와 분모를 명시해야 한다. 아직 시작하지 않은 신호 중단은 새 명시적 호출에서 재검토할 수 있다.
- 원자료 반복이므로 독립 자료 검증이 아니다. 사용자 최종 의미 상태는 not_run이며, 진행 승인을 개별 판정 승인으로 전환하지 않는다.

이번 다음 단계는 **현재 환경·전송 사전검사 후 고정 36건 실제 의미 대조**다. 이후 전체 N05 재평가와 F01부터 보고서까지의 M1 검증, 사용자 최종 의미 확인·미뤄 둔 독립 자료는 별도로 남는다.

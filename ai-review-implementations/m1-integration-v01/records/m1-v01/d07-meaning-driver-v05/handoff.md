# 드라이버 0.5 구현 인계

새 정책 0.4에 연결한 드라이버 0.5의 고정 36개 검사를 한 번 실행하여 36/36, exit 0, fail/cancel/skip/TODO 0을 확인했다. 정책도 새 proof-001에서 66/66이다. 실제 호출 0, 환경 probe 0, 인증 접근 0이며 새 actual18/전체156은 준비·실행하지 않았다. `runs/test-*`는 로컬 경계 검사의 새 synthetic 자료다. 그중 proof 없는 live 준비 음성검사는 준비 실패만 남기며 실행하지 않는다.

여섯 원출력 바이트·18순서·3회·9위치/27비교·checker-side-only 승인·fresh thread·자동 retry 0·record_only를 유지했다. prepare/execution/receipts/simulation/CLI/checks 알고리즘은 정책 import 경로 변경 외에 기존 driver0.4 코드와 같다. 현재 `d07-runtime-observation-v01/selection.json`을 명시적으로 고정·전달하며 로컬 작업에서 실행 파일이나 인증을 사용하지 않았다. collect는 raw/receipt/checkpoint·원본 쌍·scoped check·fingerprint 검증과 집계를 하며 `prepareMeaningRequest`를 재호출하지 않는다.

검토 자료:

- [정책 구현·원근거 인계](../d07-meaning-policy-v04/handoff.md), [드라이버 경계](boundary-review.md), [고정 36-case 계획](fixed-suite-plan.json).
- [결과](local-checks/proof-001/summary.json), [TAP 원문](local-checks/proof-001/stdout.tap), [종료 상태](local-checks/proof-001/launch.json), [소스 해시](current-source-hashes.json), [구현 manifest](implementation-manifest.json), [proof manifest](proof-manifest.json), [보존 결과](preservation-after.json), [상세 JSON](handoff.json).

실행 전 소유 소스 17개를 `source-snapshots/proof-001`에 캡처했고, 계획 자체는 runner의 implementation-before에 별도로 고정했다. 정책 62/드라이버119 의존성과 이전버전14,286개 파일의 해시·목록이 같다. 이전 actual18 408파일·기존 실패·사용자 확인 자료는 원래 위치에 그대로 남았다.

드라이버 소스 집계 SHA-256은 `d5932d00d7ae27938f596663faf487be3cbacb6c74ae79f993227024abe3651d`이다. 산식·개별 해시는 current-source-hashes에 있다. implementation-manifest 자체 SHA-256은 `8f4f9efd21681b9b0fc783e49fd5dce76d497bf820e0dd3637a2aaba5ecf1a8e`이다.

이 디렉터리에서 읽기 전용 검증:

```powershell
node proof-tools.mjs verify
node --input-type=module -e "import {inspectPolicyProof,inspectLocalProof} from './checks.mjs'; console.log(JSON.stringify({policy:inspectPolicyProof().summary.status,driver:inspectLocalProof('local-checks/proof-001').summary.status}));"
```

첫 명령은 실행 전 case 계획·현재 소스·스냅샷·TAP·보존을 검증한다. 두 번째 명령은 실제 준비가 사용하는 현재 정책/드라이버 proof gate를 검사하며 둘 다 passed였다. 명령은 테스트나 모델을 다시 실행하지 않는다. driver helper의 material flag false는 자체 자료 callback이 없음을 뜻하며 정책 자료의 불일치를 뜻하지 않는다. 정책 7종 current export 확인은 true이며 [별도 해석 기록](verification-interpretation.json)에 남겼다.

synthetic 27/27 성공과 U04 음성 24/27은 구조·계수·의미 불일치 시 관측 계속 동작의 증거다. 원출력 의미 정확성이나 새 사용자 승인으로 해석하지 않는다. root의 독립 명세→품질, 현재 환경/전송 사전검사와 별도 실제18 평가가 남으며 old actual18의 채택 차단은 그대로다. 전체156과 정책0.3 바인딩 전체 흐름의 후속 연결은 이번 범위 밖이다. `D11 R3-B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`.

# 정책 0.4 구현 인계

별도 정책 0.4와 드라이버 0.5 구현 및 고정 로컬 검증을 완료했다. 정책 66/66, 드라이버 36/36이며 각각 고정 suite를 한 번 실행했다. 두 실행 모두 exit 0, fail/cancel/skip/TODO 0이다. 자연어 의미 개선은 아직 실제 모델로 검증하지 않았다. 실제 호출 0, 환경 probe 0, 인증 접근 0이다. 새 actual18과 전체156은 준비·실행하지 않았다.

변경은 미래 실제 결과의 역할, 대조 상대의 역할, 둘을 직접 대조하도록 제안한 행위의 연결을 기존 `future_comparison.reason`에서 구별하도록 한 일반 명세다. 미래 활용 목적·효용 속성·기준의 장래 용도만으로 빠진 관계를 채우지 않는다. 적용 여부→현재 필수 여부→의도→명확성, 조건부·지시어·정성 비교 허용, optional 비차단, 분류와 요구 독립성을 유지했다. 불충분한 기존 explicit 문장을 material builder에서 교체하고 공유 지침·후보/기준선·루브릭·필드 설명을 일치시켰다. 새 JSON 필드·키워드 분류·사례 ID 예외·기대값 변경은 없다.

`evaluator.mjs`, `validator.mjs`, `checker.mjs`, `index.mjs`, `baseline-contract.mjs`는 정책 0.3과 바이트가 같다. metadata model-view, UTF-8 bytes strictParse, 원문/계보/조건/상태·이유 보존과 기존 API·검증기 관계는 그대로다. [경계 원문 대조](boundary-review.md)에 D07 U03·U04, S08 B/C, D11 R3-B를 구별했다. 기존 9필드 위치/27비교만 유지하며 승인 범위를 넓히지 않는다.

확인할 증거:

- [고정 검사 계획](fixed-suite-plan.json): 실행 전 66 case 이름·순서·명령·소스사본 해시. 소스사본은 `source-snapshots/proof-001`의 31개 소유 파일이며 외부 의존성은 원래 경로로 참조한다.
- [정책 결과](local-checks/proof-001/summary.json), [원문 TAP](local-checks/proof-001/stdout.tap), [종료 기록](local-checks/proof-001/launch.json), [드라이버 결과](../d07-meaning-driver-v05/local-checks/proof-001/summary.json).
- [현재 소스 해시](current-source-hashes.json), [구현 manifest](implementation-manifest.json), [proof manifest](proof-manifest.json), [원본 보존 결과](preservation-after.json), [상세 인계 JSON](handoff.json).

현재 정책 소스 집계 SHA-256은 `b26e35caf76d8b7b6c59a95fef2c414d849e7ad4beddcb0989076506db216471`이다. 정렬한 구현 manifest 행의 UTF-8 `JSON.stringify(files)`를 해시한 값이며 상세 파일 해시와 산식을 current-source-hashes에 남겼다. implementation-manifest 파일 자체 SHA-256은 `f357d087fd801834dc0c3d78baf859cb9c6a3869aa4bbb2779dce2792acea1aa`이다.

새 source-pins는 정책 62개, 드라이버 119개 의존성을 포함한다. 이전 정책 0.1–0.3·드라이버 0.1–0.4의 14,286개 파일과 그 목록이 그대로이며, 그 안에 완료된 driver0.4 actual18의 408개 파일이 포함된다. 과거 run/proof를 새 버전으로 복사하지 않았다. old 정책0.3 실패 소스는 사후 한 줄 복원 후 기록 해시와 일치한 자료이며 동시 캡처로 주장하지 않는다. 새 소스사본은 이번 실행 전에 캡처했다.

정책 디렉터리에서 아래 명령은 테스트·모델·probe를 재실행하지 않고 현재 소스·스냅샷·TAP·계획·보존 증거를 읽어 검증한다.

```powershell
node proof-tools.mjs verify
```

정책의 7개 materialized 파일은 현재 export와 모두 같았다. 드라이버 helper의 `materialized_current_exports_match=false`는 드라이버 자체 material callback을 지정하지 않았다는 표시이며 실패가 아니다. 정책 쪽은 true이고 드라이버는 해당 현재 정책 proof를 별도 검증·고정한다. 혼동을 피하도록 [해석 기록](verification-interpretation.json)을 추가했으며 성공한 원 proof는 수정하지 않았다.

root의 독립 명세→품질 검토, 현재 환경·전송 사전검사, 별도 새18 실제 평가와 U01 이유 검토가 남는다. synthetic 27/27 및 U04 음성 24/27은 checker/계수 경계 검사일 뿐 실제 의미 성공이 아니다. 기존 actual18의 23/27·5/6 실패는 유지한다. 정책0.3에 묶인 전체 흐름 기술 증거의 새 연결은 채택 후 별도 작업이다. `D11 R3-B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`.

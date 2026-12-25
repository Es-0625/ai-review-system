# F01 속성 규칙·실패 진단의 전체 경로 연결

기존 전체 평가 제어기·보고서 작성·최종 재검사를 새 F01 속성 규칙과 실패 진단에 연결한 별도 적용본이다. 실제 모델 실행은 제한되어 있으며, 이 폴더를 생성하거나 가져오는 것으로 기존 실행을 재개하지 않는다.

- `pipeline/evaluate.mjs`: 전체 제어기 → 보고서 저장 → 독립 재검사.
- `controller/`: 기존 순서·현재 제어·실패 정책을 유지한 연결본.
- `source.mjs`, `wiring/`: 고정 소스·실행 위치·원 지침·추가 지침·전송 기록 대조.
- `prompt.mjs`: 두 F01 역할에 공통 규칙을 적용하고 기준선의 적용 항목 0개를 구분.
- `diagnostic-display.mjs`: 최초 의미 실패·부차 오류·근거 연결 미검증을 별도 표시.
- `tests/`: 실제 모델 대신 합성 응답을 사용하고 네트워크·모델 프로세스·인증 자료 접근을 차단하는 로컬 검사.

[결과·실패·남은 범위](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v27/RESULT.md)와 [연결 구조](../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v27/INTERFACE-v01.md)에 검증 범위를 정리한다. 진단 근거 연결의 passed와 원출력의 의미 failed/unavailable은 다른 상태다. 중간 F01 실패 후 다음 독립 사례를 허용하도록 정책을 확대하지 않는다.

## 로컬 재현

기존 작업 폴더의 전체 의존 모듈·보존 자료, Python과 Node가 필요하다. 아래 명령은 작업 폴더 루트에서 실행하며, 이미 존재하는 검사 이름을 재사용하지 않는다. 두 주 검사 묶음은 서로 다른 폴더를 사용하고, 두 묶음 모두 통과해야 한다.

```powershell
python -X utf8 ai-review-runs/m1-completion-v01/m1-completion-continuation-v27/run-local-v04.py manual-core-v01 core
python -X utf8 ai-review-runs/m1-completion-v01/m1-completion-continuation-v27/run-local-v04.py manual-quality-v01 quality
python -X utf8 ai-review-runs/m1-completion-v01/m1-completion-continuation-v27/run-supplement-v02.py manual-core-v01 manual-supplement-v01
```

`core`는 14개, `quality`는 1개, 보충 검사는 3개다. 보충 검사는 완료된 core 원기록을 재사용하며 모델을 재호출하지 않는다. 검사기의 `summary.json`에 있는 실제 종료 코드·검사 수·실패·건너뜀과 원로그를 함께 확인한다. 실행 중단·실패는 성공으로 합산하지 않는다.

형식 실패로 첫 F01 턴이 저장되지 않으면 세부 진단은 `null`이고 표시에는 ‘미검증’을 남긴다. 불완전한 감사의 호출 수 `null`도 그대로 보존한다. 합성 실행에서는 확인된 호출 수만 0이어야 하며, 미확인 호출 수를 가진 행을 유효로 인정하지 않는다. 전체 검사 실행기의 실제 모델 호출 0회와 개별 실패 기록의 미확인 집계는 구분한다.

공개 사본은 원시 실행·인증 자료를 제외한 보관 자료다. 개인 경로를 치환한 공개 저장소만으로 모든 원본 재생이 가능하다고 하지 않는다. 로컬 지문과 원기록이 실행 근거이며 공개 사본은 실행 권한이 아니다.

실평가에는 새 실행 계획·권한·현재 제어·환경 및 전송 근거와 이 소스 목록을 연결하는 후속 준비가 필요하다. 합성 전송 제한을 제거하는 것으로 이를 대신하지 않는다. R3_B=undetermined · 전체 user_final=not_run · approval_expanded=false · M1_complete=false.

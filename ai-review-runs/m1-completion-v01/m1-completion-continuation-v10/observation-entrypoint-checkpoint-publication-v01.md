# 진입점 v01 결과와 명세 실패의 공개 반영 0.1

**진입점 v01의 로컬 53/53·source 249개·8개 역할 검사 연결과 독립 명세 FAIL 1건을 구분해 GitHub에 반영했다. v02 보완 완료나 실제 평가 통과를 공개한 것은 아니다.**

[공개 커밋 098ae53](https://github.com/Es-0625/ai-review-system/commit/098ae53496dcf80835bc573141694950918cf96f)의 부모는 `42db2e6c8796e8732ed1f8881b4ec607b8d7a9a1`, tree는 `aad1ac760e7bfa713dc5adb478c409f9ccb95bad`다. 명시한 원본 17개·탐색 문서 4개·공개 매핑 1개, 총 22개 파일의 원격 blob과 로컬 공개 사본이 일치하고 작업 트리가 깨끗함을 확인했다.

[공개 영수증](../records/publication-receipt-entrypoint-checkpoint-v01.json)과 [링크 검사](../records/publication-links-entrypoint-checkpoint-v01.json)를 남겼다. 새로 추가·갱신한 MD 11개의 상대 링크 1,452개에서 누락 0개다. 기존 보관 문서의 누락 대상 28개는 그대로이고 해당 문서가 부모 커밋과 같은 바이트임을 확인했다. 전체 저장소 링크 문제를 모두 해결했다고 표시하지 않는다.

공개 범위는 결과·API·명세·인계·독립 검토·읽기 전용 증거 인증과 문제를 확인한 단일 `final-report.mjs`다. v02 작업 중 소스, 원시 실행·인증·전송 로그, 중복 가상 실행·snapshot 묶음은 포함하지 않았다. 비공개·중복 자료로 향하는 링크 2개는 공개 사본에서 로컬 참조 문구로 표시했다. 개인 경로는 공개 사본에서 치환했으며 원본은 보존했다. 공개 사본은 전체 비공개 증거의 재생 자료나 실행 권한이 아니다.

공개 선택 보조 스크립트의 첫 호출은 검토 JSON의 `status` 필드를 `verdict`로 읽으려다 `KeyError`로 중단됐다. 선택 파일이나 공개 사본을 쓰기 전의 보조 도구 오류이며, 관측 요약 (local reference: `ai-review-runs/m1-completion-v01/records/publication-selection-entrypoint-checkpoint-v01-first-failure.json`)과 변경 전 보조 스크립트를 보존했다. 해당 필드명을 맞춘 뒤 준비·게시·원격 대조를 완료했다. 이 요약은 도구 결과에서 확인한 기록이며 원시 프로세스 로그라고 표시하지 않는다. 제품·검사 원본이나 모델 평가 결과를 변경한 오류는 아니다.

이 문서는 공개 후 작성한 로컬 확인 기록이므로 위 커밋에 포함됐다고 주장하지 않는다. 다음 작업은 [재개 안내 10.4](../START-HERE-v104.md)의 v02 부분 보고서 보완·검증이다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.

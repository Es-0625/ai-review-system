# 다음 기대값 정렬 계획 보완 — 구조화 값과 설명문

**실제 평가 전 명세 검토에서 기준 설명의 불일치를 발견했다. 첫 적용본과40개 로컬 통과 기록은 보존하고 새 버전에서 보완한다.**

첫 계획은 D02/P02 각각 `/provenance/original_checkpoints/0/scope` 한 곳만 supported에서 unclear로 바꾸도록 제한했다. 구현은 이 제한을 지켰다. 그러나 기존 reporter는 `schedule.checkpoints[0].mandatory_semantics[1].description`과 최상위 `mandatory_semantics[1].description`에 복제된 옛 STATE 설명도 현재의 대조 대상 항목으로 전달한다. “기존 개발 기획 기대”라는 표현만으로는 superseded 상태가 명확하지 않다. 그 결과 새 보고서에 현재 unclear 필드와 현재처럼 보이는 supported 설명이 함께 실릴 수 있다.

이 문제는 사용자가 새 값을 더 승인해야 하는 문제가 아니다. 같은 검사 기준을 표현하는 구조화 값과 설명문을 일치시키는 작업이며 최초의 ‘한 위치만 수정’이라는 구현 계획 제한을 보완한다.

새 적용본에서 각 D02/P02의 허용 변경은 다음 세 위치로 제한한다.

1. 최초 scope 기대: unclear.
2. 일정 내 최초 STATE 설명: 현재 검사 기대의 scope=unclear를 명시한다.
3. 최상위에 복제된 같은 최초 STATE 설명: 위 설명과 동일하게 정렬한다.

두 설명의 배열 위치는 원자료에서 item_id가 initial-STATE로 끝나는 index1이다. index0은 SOURCE 항목이므로 변경하지 않는다. 최초 계획 전달의 index0 표기는 구현 전 원자료 대조로 바로잡았다.

정확한 원문·답변 원장·도착 순서·이후 턴의 supported 기대·나머지 필수 의미·26종/156개 일정은 바꾸지 않는다. old supported와 설명문은 원래 사례 및 첫 적용본에 그대로 보존하고 새 보강표에서 해시로 참조한다. 미래 출력의 사용자 의미 승인으로 표시하지 않는다.

P02의 표현 동등성 연결도 원래 승인·입력의 동일성과 위 세 검사 측 위치만 달라졌음을 확인한다. runtime 검사기나 생성 프롬프트를 바꾸지 않는다. 연결 기록에 새 사용자 확인이 아니라는 표시를 유지한다.

새 폴더의 적용본·입력 계약·얇은 실행 래퍼 및 필요한 로컬 검사만 갱신한다. 기존40개 검사를 현재 새 버전의 통과로 재사용하지 않는다. 추가 검사는 실제 reporter의 기대 항목에 현재 unclear 설명이 나타나며 옛 supported를 현재 기준으로 내보내지 않는지 확인한다. 명세 재검토와 품질 검토 뒤에만 실제 환경·전송·모델 평가를 시작한다.

WHOLE05-D02-U01은 원래 D02-R1-candidate T001 `/scope/status` 한 필드만 확인한 상태다. 과거17유효·1무효·138미실행·85호출, 원래 불일치, D11 R3-B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false를 유지한다.

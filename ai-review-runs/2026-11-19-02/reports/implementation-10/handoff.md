# 개발 후보 10 고정 기록

공개 1위/3위 이내 적중은 AX 59/60·59/60, AZ 58/60·58/60, BB 60/60·60/60, BD 59/60·59/60이다. 후보는 각각 60/60·60/60, 59/60·60/60, 53/60·60/60, 59/60·59/60이다. 네 자료의 무정답은 각각 12/12 비었다. 공개·충돌 목록의 비정답 문서 0개, 재귀 원문 인용 위치 688/688 일치다. 인용 위치 일치와 정답 문서 회수는 인용 의미의 독립 승인과 별개다.

AX/AZ/BB의 216개 정상 API 응답 데이터(공개·후보 순위·점수·인용 포함)는 부모 구현24의 저장 데이터와 정확히 일치한다. BD에서는 부모 단발 평가에서 회수하지 못한 50개 중 49개를 1위로 회수했다. BD021의 채점 정답 BC035는 유지했다. 11월 12일의 수행 사실과 보고서 전달은 확인되지만, 현 파서는 11월 13일 기록일을 전달일에 연결할 독립적인 관계를 입증하지 못해 공개하지 않았다. 이를 원문의 미확정 상태나 무정답으로 재분류하지 않았다. 세 개발군의 기존 미회수 AX048, AZ005, AZ058은 그대로다.

상태형 질문의 문서별 문의/조건·상태 종류·방향은 27/27, 28/28, 24/24, 36/36이며 범위는 15/15, 15/15, 12/12, 22/22다. 정답 있는 상태 필터 12개를 각 집합에서 모두 회수했다. BD 유형별 공개 적중은 직접 사실 12/12, 상태 24/24, 시점 11/12, 짧은 탐색 6/6, 표기 변형 6/6이다. AV013/049의 기존 인용과 판단이 일치했다. 겹치는 역사 대조 328·882·233회는 각 출처 안에서 상태와 인용 차이가 0이었다.

11월 19일 새 폴더의 요구·사실 연결 구현은 업무명 선언과 별칭, 원문의 업무 전환, 수행/결재/전언 및 속성 관계를 읽는다. 모든 검색 결과와 충돌은 공통 근거 관문을 지난다. 기존 전문 판독기가 확인한 수치 문법은 유지한다. 직접 새 시험 13개, 공개 API 합성 25호출, 관련 시험 268개 통과. 부모의 이전 전체 기준시험은 이 변경 후 검증을 대신하지 않는다. 새 독립 자료는 열지 않았다.

재현은 작업 폴더에서 아래처럼 실행한다. 출력 경로는 사용하지 않은 새 이름이어야 한다. 첫 명령은 기존 봉인 결과를 덮어쓰지 않는다.

~~~powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$py = '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe'
& $py -B -X utf8 reports/implementation-tools-01/check.py implementation-recheck current-dev promoted-dev expanded-dev recovery-dev
& $py -B -X utf8 reports/implementation-tools-01/diagnose.py reports/implementation-recheck
& $py -B -X utf8 reports/implementation-tools-01/public_checks.py reports/implementation-recheck
& $py -B -X utf8 reports/implementation-tools-01/replay.py reports/implementation-recheck
& $py -B -X utf8 reports/implementation-tools-01/final_trace.py reports/implementation-recheck
~~~

변경 파일 7개와 실행 스냅샷 대조는 source-sha256.json, 네 개발 결과는 summary.json 및 direct-diagnostics.json, 50개 각각과 원본 사례는 recovery-50-trace.json과 original-priorities.json에 있다. 이 개발 검사는 오프라인 인용과 업무 기록을 대상으로 한다. 명시되지 않은 날짜·역할 연결, 임의의 일반 한국어 문장, 새 원천 성능은 확정하지 않는다.

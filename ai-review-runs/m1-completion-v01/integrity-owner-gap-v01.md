# 무결성 검사의 취소와 Worker 소유권 연결 보완안 0.1

**수정할 구체적인 연결 누락을 확인했다. 정식 07의 실패와 취소는 그대로 유지하며, T01 및 최초 지연의 원인은 아직 확정하지 않았다.**

정식 07의 같은 호스트 시계·시험 시작/종료·Worker 생성/종료 사건을 대조했다. 코드·계획·요청 검사에서 생성된 Worker가 검사 취소 뒤 다음 검사까지 살아 있었다. 코드 자체를 해석해 정상 종료를 가정한 것이 아니라 원래 사건 기록에서 확인한 결과다.

| 취소된 검사 | 검사 종료 뒤 Worker가 남은 시간 | Worker 종료 전에 시작한 후속 검사 수 |
|---|---:|---:|
| latency real worker retains code guard over isolated bytes during active transport | 125.01초 | 3 |
| latency real worker retains plan guard over isolated bytes during active transport | 60.21초 | 2 |
| latency real worker retains request guard over isolated bytes during active transport | 18.11초 | 1 |

이 파일의 7개 검사는 node:test를 직접 사용했다. 공유 fixture의 currentSignal·ownMonitor는 기존 수명주기 래퍼가 만든 소유 범위가 있어야 취소와 정리에 연결된다. 이 연결이 없으면 native 시간 초과만으로 기존 비동기 본문이나 Worker가 중단되지 않는다. 전체 파일 종료 때는 모두 정리됐지만 개별 검사 사이의 분리는 지켜지지 않았다.

보완은 별도 폴더에서 해당 시험 파일의 test 가져오기만 기존 수명주기 래퍼로 바꾼다. 7개 본문·단언·30초 선언과 제품 코드, T01 단계 조건은 유지한다. 기존 수명주기 검사 4개에는 의도적인 native 취소 뒤 이전 본문·늦게 등록된 Worker·파일 오류 주입이 다음 검사 전에 정리되는 사례가 있다. 이를 새 7개 연결과 함께 11개로 검사하고, 정상 7개의 Worker 종료 순서도 사건 기록으로 대조한다.

11개와 원본 보존이 확인되면 기존 파일을 백업한 뒤 적용하고 새 후보를 동결한다. 다음 정식 검사는 다른 로컬 검사·사본 생성 작업을 함께 실행하지 않는 조건을 사전에 기록한다. 이는 도구가 시작하는 작업의 운영 조건이며 사용자의 모든 백그라운드 프로그램을 통제했다는 뜻이 아니다. 이번 진단이 전체 실행 지연의 원인을 증명하거나 다음 전체 통과를 보장하지 않는다.

검사 조건을 바꾸지 않은 분리 진단은 19/19였지만 전체 139파일의 통과 증명은 아니다. 실제 모델 평가 전환에는 새 후보의 유효한 정식 전체 근거가 필요하다. 기존 원본·실패·R02 입력 확인 범위·R3-B undetermined·전체 user_final not_run·승인 확대 false를 유지한다.

[사건 시각과 원근거](integrity-owner-gap-v01.json) · [정식 07 결과](formal07-result-v01.md) · [분리 진단](formal07-diagnostic-result-v01.md)

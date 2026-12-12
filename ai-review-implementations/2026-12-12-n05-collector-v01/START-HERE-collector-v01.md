# 재개 안내 — 실행기 연결 0.1

**M1 미완료 · N05-P3 · 연결29+회귀56 완료 · 다음은 실제 고정10개/전체126파일 로컬 실행.**

1. [결과](results-and-remaining-collector-v01.md)와 [구현 범위](implementation-collector-v01.md)를 읽는다. 원시 기록은 records/collector-v01에 있다.
2. 후보·정책·기존 실패·R3-B 미확정·제한 승인을 보존한다. 코드 사본을 만들거나 실행 환경이 달라지면 이전 계획을 그대로 재사용하지 않고 새 고정 계획을 만든다.
3. 현재 코드의 고정 계획은 records/collector-v01/frozen-plan-v02다. v01은 이전 후보라 차단된다. v02는 아직 실행 사용 기록이 없다.
4. 아래 명령은 이번에 실행하지 않았다. 이 적용본 루트에서, 새로운 결과 폴더 이름으로 다음 작업 때 사용한다. 실행기는 준비·결속을 재검사하고 고정 결과가 모두 유효할 때만 전체로 진행한다. 같은 계획 자동 재시도·프로필 변경은 금지된다.

```powershell
node candidate/acceptance-v02/cli.mjs execute records/collector-v01/frozen-plan-v02 records/collector-v01/actual-fixed-full-01
```

결과의 summary.json, 고정 각 항목의 collected.json, full/collected.json 및 원시 spec/TAP·이벤트·Job·Worker·T01 기록을 대조한다. 전체 조건을 통과할 때만 full-local-proof.json이 생성된다. 취소는 소유 Job을 정리하고 남은 항목을 미실행으로 남긴다.

최종 전체 수용 전에는 실제 모델 평가로 넘어가지 않는다. 전체 로컬 통과 뒤에도 의미0.8 연결·환경/전송·새18건과 나머지 M1 검토가 남는다. 사용자 최종 의미 확인 not_run을 유지한다.

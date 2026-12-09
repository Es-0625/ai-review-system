# M07 실제 평가 후 재개 안내

**현재 위치: N05-P3 · 실제 6/18 · 유효 5·실패 1·미실행 12 · 다음 작업은 별도 버전의 국소 보완**

2026-12-05 · Asia/Seoul.

## 현재 상태를 먼저 읽을 파일

1. `review-report.md` — 실제 결과와 판정 범위.
2. `analysis/summary.json`, `records/batch-index-final.json` — 고정 분모·호출 수·보류 이유.
3. `analysis/execution-rows.json` — 18개 슬롯의 raw·검사·전송 연결. 실패 응답은 분석용이며 채택되지 않았다.
4. `user-review-list.md` — 새 의미 확인 2묶음. 기존 승인과 구분하며 기술 보완의 차단 조건이 아니다.
5. `records/preparation-copy-addendum.json` — 누락된 준비 파일과 외부 비교 기준 12개의 의존성.
6. `verification.md`, `records/post-run-check.json`, `bundle-manifest.json` — 보존 대조와 최종 파일 목록.

## 고정 결과와 유지할 조건

- 실제 모델 요청·응답 확인·종료 확인 각 6개. 자동 재시도·새 N05 출력 생성 0.
- R1-B의 `purposes.transformation.state=proposed`가 현재 B 규칙 `preparation_only`와 다르다. 원응답과 failed 판정은 보존한다.
- R1-B의 첫 행동 aligned, 필수성 optional, 명확한 제안 absent, 실물 동일성 open·비차단은 관측됐다. 상태값 실패를 이 모든 의미 판단의 오류로 확대하지 않는다.
- R3-B는 aligned / recognized / undetermined, 미확정 open·비차단을 이번 1회에서 유지했다.
- R2-B에는 결정 01·03, R3-B에는 01·02·03만 유효 적용됐다. C·전체 M07·다른 기준·전체 보고서의 사용자 최종 확인은 not_run이다.
- EP01의 정상 보고서는 null이고, EP02·EP03은 시작하지 않았다. 기존 제어 파일의 none은 사용자가 중단을 요청하지 않았다는 상태다. 다음 묶음을 막은 것은 실험 계획의 진행 조건이다.
- 일관성은 3회 비교가 없어 미측정이다. 18회 전체 수행이나 의미 정확성 통과로 표시하지 않는다.

## 다음 권고를 실행할 때의 범위

사용자가 다음 보완을 요청하면 원본을 보존한 새 폴더에서 다음을 수행한다.

1. 프롬프트·스키마 설명·검증 기준에서 preparation_only와 proposed가 어떤 첫 행동을 가리키는지 같은 정의로 맞춘다. 기대값 준비/서면 추적, 명확한 후속 실제 출력 대조 제안, 명확성이 미확정인 R3-B의 구분과 우선순위를 명시한다.
2. R1-B 실패에서 실제 어긋난 필드·기대값·실제값을 오류에 제시하도록 보완한다. 정상적인 N001 유지가 실물 동일성 위반으로 오해되지 않도록 한다.
3. 복사 의존성 목록에 과거 preparation.json과 외부 비교 기준 연결을 반영한다. 복사 명령의 프로세스 종료와 해시 대조를 끝낸 뒤에만 로컬 검사를 시작한다.
4. 원실패 1개와 정상 경계 5개, R3-B 미확정·C 승인 없음·기존 제어 검사를 유지하는 로컬 검사를 한다. 원실패 raw를 수정하지 않고 새 로컬 사례를 별도 생성한다.
5. 수정본과 로컬 결과를 고정한 후 실제 반복 평가를 별도 버전·새 실행으로 연결한다. 이 폴더의 뒤 12개 슬롯에 수정본 결과를 이어 붙이지 않는다.

현재 실행 요청의 18회 범위는 `records/live-execution-request.md`에 있다. 새로운 의미 승인이나 변경본 모델 실행 권한을 이 파일의 내용으로 소급 생성하지 않는다. 이후 실제 실행 요청이 오면 그 문맥을 새 고정 버전에 연결한다.

## 원본 보존 범위

원본 구현 묶음은 `<WORKSPACE>/ai-review-implementations/2026-12-04-n05-m07-controller-v03`이다. 기존 계획은 `<WORKSPACE>/ai-review-planning/2026-12-04-n05-m07-live-evaluation-v01`이다. 두 폴더의 자료를 수정하지 않았다.

이번 사본에 추가된 preparation.json은 이전 개발의 원기록 그대로다. 현재 실행 준비 기록은 isolation-copy.json 및 preparation-copy-addendum.json이고, 현재 실제 실행 요청은 live-execution-request.md다. 파일 이름만으로 과거 기록을 현재 결과·권한으로 재해석하지 않는다.

모델 실행 명령을 재개 확인용으로 호출하지 않는다. 상태·결과·현재 무결성 확인은 저장된 자료를 읽어 수행한다. 원실패, 늦은 응답, 검사 오류, 사용량을 삭제하거나 성공 결과로 덮어쓰지 않는다.

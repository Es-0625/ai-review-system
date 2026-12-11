# 공개 소스와 근거 범위

이번 공개본은 의미 0.6·other 정책 0.3을 바꾸지 않고 실행한 조건부 평가의 계획·집계 규칙·결과·AI 의미 대조·M1 상태 보충·선별 요약·실행 및 읽기 전용 감사 보조 코드다. [기존 실제 경로 적용본 안내](../../ai-review-implementations/2026-12-11-n05-live-v01/PUBLIC-SOURCE-NOTES.md)의 재사용 의존성을 따른다.

| 파일 | 역할 | 실행 성격 |
|---|---|---|
| scripts/prepare-run.mjs | 고정 자료·기존 로컬 증거 확인, 새 실행 폴더·현재 지시 연결 | 이번 소모된 지시의 기록. 복사해서 새 실행 허가로 재사용하지 않음 |
| scripts/run-stage.mjs | 명시된 한 단계의 probe/inspect/batch 실행과 종료·stdout/stderr 기록 | 실제 외부 모델 호출을 시작할 수 있음. 이번 실행 중단 뒤 추가 실행하지 않음 |
| scripts/progress.mjs | 저장된 슬롯 진행 조회 | 읽기 전용 |
| scripts/collect-analysis.mjs | 고정 18슬롯 상태와 반복 가능 여부 집계 | 원응답 수정 없음; --save는 새 파생 기록만 작성 |
| scripts/inspect-rows.mjs, scripts/inspect-failure.mjs | 원문·검사·원응답의 선택 항목 확인 | 읽기 전용 |
| scripts/verify-results.mjs | 해시·호출·유효성·실패 미채택·후속 차단 재검사 | 모델 호출 없음; 새 감사 기록 작성 |
| scripts/protect-originals.py | 선택한 기존 파일의 전후 바이트 지문 대조 | before/after 명세 작성, 원본 수정 없음 |
| scripts/build-summary.py | 검증된 집계에서 공개용 수치·지문 선택 | 새 선별 요약 작성; 원시 내용·인증 정보 제외 |

모든 보조 코드는 원래 로컬 폴더 구조와 이전 적용본 및 제외된 실행 자료에 의존한다. 이 GitHub 공개본만으로 같은 평가를 독립 재현할 수 있다는 뜻이 아니다. 특히 검사 측 기대표·원시 프로토콜/모델 로그·권한 연결 원본·전체 파일 지문 명세·중복 입력/실행 사본·인증 자료는 공개에서 제외한다. 코드에 기록된 과거 지시는 현재의 새 실행 승인이 아니다.

[선별 요약](actual-evidence-summary-v01.json)은 원시 자료의 로컬 상대 경로·해시와 결과만 공개한다. 존재하지 않는 공개 원시 자료 링크로 제시하지 않는다. [의미 대조](meaning-review-v01.md)는 두 불일치를 이해하는 데 필요한 가상 자료와 기대 판정만 발췌했다. 전체 기대표나 원응답 전문은 포함하지 않는다.

원본 보존 감사는 선택한 5,579개 파일에 대한 것이며 전체 작업 공간 전수 검사는 아니다. 실제 유효성 4/5와 기대표 결정 일치 163/165를 사용자 최종 의미 승인이나 M1 완료로 표시하지 않는다. GitHub 반영 여부는 게시 후 별도 로컬 `records/publication-receipt.json`에서 확인한다.

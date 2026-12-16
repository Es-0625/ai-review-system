# 사양 검토 및 품질 검토 인계

**DONE_WITH_CONCERNS** — 요청한 일반 계약과 새 baseline 생성 연결, 원본 보존, 모델 없는 검증은 완료했다. 실제 모델 준수율과 controller 통합은 미검증이다. 이 제한을 수용하는 로컬 구현 검토를 요청한다. Git 저장소가 아니므로 commit은 없다.

검토 시작 파일은 `README.md`, `traceability.md`, `baseline-contract.txt`, `instructions.mjs`, `../wholeflow-baseline-workflow-proposal-v11/turn.mjs`다. `wiring-manifest.json`에 한 줄 변경 전후가 있고, `frozen-inputs.json`은 원본·의존43개·경계4개를 바이트와 SHA로 묶는다. `changed-files.json`은 새 파일만 목록화한다. `result.json`이 최종 상태와 실제 검사 결과를 정리한다.

사양 검토에서 특히 확인할 점은 요약/finding의 kind와 공개 근거 설명, 정확한 coverage OR 집합 및 선택 항목 제외, 모든 신호 우선순위와 낮은 활성 신호 이유, hold·needs_evidence 각각의 두 첫 행동 허용, 기준과 finding의 양방향 관계, 순환 없는 new 과제, 상태별 null/배열 관계다. 표는 후보 전용 공통 모듈 함수를 baseline 요구사항으로 잘못 가져오지 않았는지도 설명한다. 생성 자료에는 사례 수치·슬롯·기대 답·승인·가상 시험 답이 없다.

품질 검토에서는 v11 turn의 한 줄 prompt 원천 변경 이외가 v10과 동일한지, reply·monitored-turn이 바이트 동일한지, instruction 로더가 누락·내용 불일치에서 닫히는지 확인한다. 실제 호출 경로 시험은 `attempts/green-v02/cases/capture`에 지시문·스키마·입력과 receipt/검사/결과를 남긴다. 모델 대신 작성된 전송만 사용했고 기존 adapter·controls·checker·renderer는 실제 실행했다.

최종 TAP은 `attempts/green-v02/stdout.tap`의 26/26 통과, 종료0이다. `attempts/red-v01`의 의도된 실패와 `attempts/green-v01`의 테스트 파서 오류도 숨기지 않고 보존했다. 후자는 스키마 뒤의 실제 전송 설명 문장을 구분하도록 시험만 수정했다. 원본 D09의 세 오류는 `original-reproduction.json`에 validator 1회로 재현했고, 이후 시험은 원본·validator 해시와 해당 기록의 동등성을 확인해 불필요한 재현 반복을 피한다.

다음 단계는 상위 작업자가 진행한다: 사양 검토 후 품질 검토, 그 결과에 따른 새 버전 통합, 동결된 controller/entrypoint의 새 baseline 버전 연결과 별도 검증. 현재 wholeflow `dependencies.py`의 경로 탐색은 new URL/readText/read 리터럴을 대상으로 한다는 상위 작업자의 확인이 있다. 새 로더의 `readBound` 인수는 그 자동 탐색에 잡히지 않으므로 다음 통합에서 `baseline-contract-alignment-v01/baseline-contract.txt`와 `wholeflow-baseline-proposal-v02/baseline-prompt.txt`를 명시적으로 의존성에 묶어야 한다. 이 작업은 해당 통합 도구·기존 준비 경로·실제 run 폴더를 변경하지 않는다. 새 실제 실행을 시작하거나 과거 실패 trial을 교체하지 않는다. 모델 호출과 승인 범위는 이 인계로 늘어나지 않는다.

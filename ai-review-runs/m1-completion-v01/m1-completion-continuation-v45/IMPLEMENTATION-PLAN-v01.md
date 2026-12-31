# Current runtime and full proof implementation plan

> **For agentic workers:** Use `subagent-driven-development` for the isolated implementation, then independent specification and quality reviews. The user has authorized execution and GitHub publication; no additional execution-choice question is needed.

**Goal:** 현재 실행 파일을 근거와 함께 고정하고 새 적용본의 전체 로컬 검사 근거와 비활성 준비 상태를 검증한다.

**Architecture:** C44 원본과 모든 과거 실패를 보존한다. C45의 환경 관측은 부모 작업자가 담당하고, 새 `wholeflow-runtime-proof-v01` 소스·계약·검사 실행·근거 조립은 하나의 구현 작업자가 담당한다. 실제 검사 결과는 변경하지 않은 최종 근거 검사기에 전달하고 모델 실행 승인과 분리한다.

**Tech Stack:** 기존 Node ESM 검사·Python unittest·Windows CLI 보호 검사·JSON 근거 연결·Markdown 기록·GitHub 공개 기록.

## 1. 원본과 현재 실행 환경

- [x] `capture-baseline-v01.py`로 소유 원본 88개와 명시된 기존 자료 지문 2,003개를 저장했다.
- [x] `read-current-runtime-v01.py`로 PATH·현재 Codex 프로세스 경로·설치 패키지·버전 명령의 원시 결과를 저장했다.
- [x] PATH와 현재 프로세스가 같은 `codex-cli 0.180.0` 실행 파일을 선정하고 바이트·SHA-256을 확인했다. 다른 설치 후보는 관측만 기록했다.
- [x] `run-formal-runtime-check-v01.py`로 기존 `formal-plan-09`와 `formal-run-09`를 실제 현재 환경에서 다시 검사해 통과했다. 실행 환경 수집 함수의 대체 없이 확인했고 입력은 불변이다. 과거 2,108개 검사를 새로 실행한 결과는 아니다.

실행 위치는 작업 폴더 루트다. 환경 명령은 버전 확인만 수행한다.

```powershell
python -X utf8 ai-review-runs/m1-completion-v01/m1-completion-continuation-v45/read-current-runtime-v01.py
python -X utf8 ai-review-runs/m1-completion-v01/m1-completion-continuation-v45/run-formal-runtime-check-v01.py
```

두 명령은 각기 새 결과 폴더를 한 번만 생성한다. 같은 출력 폴더로 재호출하지 않는다. 실패 시 원시 결과를 남기고 보완한 별도 버전으로만 진행한다.

## 2. 새 소스와 전체 검사 계약

- [ ] `PRESERVATION-BEFORE-v01.json`의 `owned_sources`만 `wholeflow-runtime-proof-v01`에 복사한다.
- [ ] `CURRENT-RUNTIME-v01.json`의 `selected`에서 실행 파일·버전·지문을 새 runtime-selection 파일에 옮기고 현재 준비 입력에 연결한다. 이전 선택 파일은 수정하지 않는다.
- [ ] 이전 실제 전체 계약 `wholeflow-meaning-boundary-v01/runtime/local-check-contract.json`의 Node 199개·Python 32개·cold CLI 6개 조건을 새 버전 경로로 명시적으로 연결한다.
- [ ] C41의 옛 경로가 고정된 cold CLI preload는 새 파일로 작성하고 새 진입점에 연결한다. 기존 preload는 보존한다.
- [ ] 새 소스·의존성·프롬프트 지문·계획·검사 계약을 순환 없이 고정한다. 의미 규칙과 26종 자료·156 순서는 원본과 대조한다.

참고 구현은 C42의 `TASK07-metadata-v04.py`, `TASK07-freeze-v06.py`, `TASK07-check-v06.py`, `TASK07-cold-cli-v06.py`, `TASK07-assemble-v06.py`다. 새 수집기는 이 구현의 실제 근거 구조와 완전한 감시 조건을 유지하되 이전 실행 경로·성공 기록을 새 결과로 바꾸지 않는다.

## 3. 실제 전체 로컬 검사와 근거 조립

- [ ] 실행 전에 계약의 정확한 명령·검사 이름·소스·테스트·수집기·로더·감시 코드의 지문과 사본을 고정한다.
- [ ] 계약에 고정된 하나의 통합 Node 실행, Python 실행기 검사, 여섯 cold CLI 조건을 실행한다. 검사 추가가 필요하면 실행 전에 새 계약에 반영하고 기존 필수 검사는 유지한다.
- [ ] stdout·stderr·종료 코드·검사 수·감시·제어 복원·실행 후 불변을 확인한다. 검사 준비 실패와 제품 실패를 구분하고 원시 자료를 보존한다.
- [ ] 실제 결과를 조립하고 새 적용본의 `runtime/final-proof.mjs`가 제공하는 `inspectFinalProof`로 검증한다. C44의 합성 full-proof 대체를 사용하지 않는다.

모델·전송 사전검사·인증 조회를 금지하는 기존 감시를 유지한다. cold CLI의 의도한 실패 종료 1은 보호 동작 확인 결과와 구분해 기록한다. 전체 통과는 계약에 필요한 모든 자료가 있는 경우에만 발급한다.

## 4. 실제 준비 연결과 부정 사례

- [ ] 현재 바이너리의 실제 바이트로 읽기 전용 runtime evidence를 작성하고 새 전체 근거·앵커와 묶는다.
- [ ] 새 비활성 폴더에서 실제 `prepareRun`·`inspectPrepared`·`inspectEvidenceBinding`을 호출한다. proof/runtime 대체 함수를 사용하지 않는다.
- [ ] 이전·누락·변조·다른 소스의 근거를 거부하는 검사를 확인한다. 원래 오류가 있는 경우 먼저 실패 회귀를 남기고 최소 보완 후 새 출력 폴더에서 검사한다.
- [ ] 최종 제어가 보류·미승인이고 실제 평가 폴더·실행 승인이 없음을 확인한다.

## 5. 검토·기록·공개

- [ ] 구현 인계의 코드·검사 근거를 고정한 뒤 명세 검토를 먼저 마친다.
- [ ] 같은 고정 후보로 품질 검토를 진행한다. 중요한 지적이 있으면 구현 작업자가 보완하고 해당 검사를 다시 확인한다.
- [ ] 부모 작업자가 원시 결과·계약·소스·원본 보존을 대조하고 새 결과 MD와 재개 지점을 작성한다.
- [ ] 검토된 초안과 최종 문서는 별도 버전으로 관리한다. 보고서마다 다른 필드명은 실제 스키마를 읽어 명시적으로 연결한다.
- [ ] 공개 사본의 경로·인증 정보·링크를 점검한 뒤 GitHub에 반영하고 실제 커밋의 파일을 대조한다.

실제 환경·전송 사전검사와 고정 156건 모델 평가는 후속 단계다. 이번 로컬 검사·비활성 준비 확인을 R3-B·최종 의미 승인·M1 완료로 확대하지 않는다.

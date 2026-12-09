# 재개·검사 안내

2026-11-27 · Asia/Seoul. 실행 후보 `N02-F01-0.2`, 프롬프트 `F01-PROMPT-0.3.1`, 입출력 규약 `F01-CONTRACT-0.3`.

## 다시 읽을 순서

1. [현재 결과 요약](../README.md)과 [실제 결과](results.md)를 읽는다.
2. [근거 기준 대응표](evidence-basis-rules.md), [고정 프롬프트](../../../PUBLICATION.md#omitted-evidence), [의미 대조 초안](semantic-review.md)을 함께 본다.
3. [고정 후보 목록](../../../PUBLICATION.md#omitted-evidence)에서 실제 관측에 사용한 파일 지문과 설정을 확인한다. `candidate-v02/`는 그 시점의 별도 사본이다.
4. [남은 작업](remaining-work.md)의 범위와 조건을 확인한다. 문서의 실행 안내 자체는 새 평가·추가 모델 호출을 시작하라는 지시가 아니다.

## 로컬 자동 검사

작업 위치는 `<WORKSPACE>/ai-review-implementations/2026-11-27-n02-f01-v02`다. 설치된 Node.js 기본 모듈만 사용한다. 아래 검사는 가상 응답과 로컬 모의 연결을 사용하며 실제 모델 생성을 하지 않는다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' --test tests/core-contract.test.mjs tests/core-workflow.test.mjs transport/adapter.test.mjs transport/appserver.test.mjs transport/development-inputs.test.mjs tests/evidence-basis.test.mjs
```

14개 경계 사례의 새 감사 기록이 필요하면 **존재하지 않는 새 출력 폴더명**을 지정한다. 기존 결과 폴더가 있으면 덮어쓰지 않고 실패한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' tests/record-evidence-cases.mjs records/evidence-cases-check-02
```

예시의 `check-02`는 이번에 실행한 결과가 아니다. 자동 검사는 Ref의 출처 유형·실재 여부·채택 및 전달 차단을 확인한다. 문장이 실제 사용자 의도를 정확히 담았는지는 별도 대조가 필요하다.

## 실제 실행 기록의 보존

이번에 예정한 관측은 D08과 D12 각각 한 대화·한 최초 회차다. 원입력·원출력·전송 로그·실제 검사 보고서는 `runs/d08-clarification-v01/`에 보관한다. 원장에 없는 답을 임의로 만들거나 실패를 고쳐 같은 실행을 다시 이어 붙이지 않는다. 연결 실패가 있다면 이후 사례는 미실행으로 남는다.

기존 실행기를 같은 폴더에 다시 실행하면 기존 실행 디렉터리가 있어 거부된다. 새로운 모델 관측은 별도의 새 버전/실행 묶음으로 범위·기대 행동·실행 횟수를 먼저 고정하고, 원본을 보존한 채 진행해야 한다. 단일 관측의 성공만으로 N03 반복 평가를 통과 처리하지 않는다.

현재 `createWorkflow`의 상태는 인스턴스 메모리에 있다. 로그가 남아 있다고 프로세스 종료 후 상태가 자동 복원되는 것은 아니다. [기존 Core API](../../2026-11-26-n02-f01-v01/docs/core-api.md)와 [기존 실행 한계](../../2026-11-26-n02-f01-v01/docs/remaining-work.md)를 함께 따른다.

## 사용자 의미 확인

[의미 대조 초안](semantic-review.md)은 AI 검토 기록이다. 사용자가 직접 확인한 범위만 별도 후속 기록으로 남기며, 확인 전에는 `not_run`을 유지한다. 과거 실제 검사·원출력을 소급 수정하지 않는다.

# 검사 파일 누락 차단 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. 현재 요청의 별도 폴더에서 수행하고 검사 증거로 완료를 확인한다.

**Goal:** 지정한 검사 파일 중 하나라도 유효하지 않으면 자식 테스트 프로세스를 시작하지 않고 구체적인 실패 기록을 남긴다.

**Architecture:** 기존 사본 준비 검사 다음에 검사 파일 목록 전체를 확인한다. 정상 목록만 기존 Node 실행기로 전달하고 실패 목록은 부분 실행하지 않는다. 의미 프롬프트·검증기·승인 근거를 변경하지 않는다.

**Tech Stack:** 기존 Node.js ES modules, node:test, 로컬 JSON/MD. 설치·실제 모델 재평가·실제 환경 프로브 없음.

2026-12-05 · Asia/Seoul

## 승인과 선택

사용자는 직전 권고인 지정 검사 경로 누락 차단의 구현과 로컬 검사를 명시적으로 승인했다. 이 범위의 설계·구현을 이어서 진행한다. Git 저장소가 아닌 기록형 작업 폴더이므로 별도 폴더로 격리하고 커밋·병합을 만들지 않는다.

- Node에만 맡기면 없는 경로를 조용히 무시하여 잘못된 범위의 성공이 발생한다.
- 존재 여부만 확인하면 디렉터리나 빈 경로를 파일처럼 넘길 수 있다.
- **선택:** 정확한 파일 목록 전체를 실행 전에 확인한다. 상대 경로는 기존처럼 묶음 루트 기준, 절대 경로는 그대로 허용한다. 경로를 자동 수정하거나 패턴으로 확장하지 않는다. 존재하는 일반 파일과 기본 접근성 검사를 통과한 경로만 전달한다. 실제 읽기 권한 전체를 보장한다는 뜻은 아니다.

## 규칙과 완료 조건

1. 명시 경로 하나만 없음, 정상+누락 혼합(순서 양쪽), 여러 누락 모두 실행 전 차단한다.
2. 빈/공백 경로와 디렉터리는 파일 입력 오류로 남긴다. 잘못된 목록에서 정상 파일만 먼저 실행하지 않는다.
3. 오류 기록에 입력 인덱스·원래 인수·해석된 절대 경로·오류 코드·이유를 남긴다. 종료 코드는 비정상, tests_started=0, 실제 모델 호출=0이다.
4. 정상 상대/절대 경로, 공백이 포함된 정상 파일명과 복수 파일을 그대로 실행한다. 모든 파일을 생략하면 기존 디렉터리의 전체 검사 파일을 열거한다. 빈 전체 목록도 Node의 암묵적 탐색으로 확대하지 않고 차단한다.
5. 준비 검사 차단·원래 실패 보존·R3-B 미확정·정확한 승인 범위를 유지한다.
6. 대상 검사와 기존 전체 회귀를 완료하고 모든 중간 실패를 보존한다. 실제 모델 재평가는 하지 않는다.
7. 실행 전 검사와 자식 실행 사이에 파일이 변경될 수 있는 시점 차이는 남는 한계이며, 해당 시점 이후의 모든 파일 변경을 원천 봉쇄했다고 주장하지 않는다.

## 작업 1 — 재현 검사

파일: candidate/test/test-selection.test.mjs

- [x] 실제 CLI를 사본 fixture에서 실행하는 검사를 먼저 작성한다. 정상 파일은 실행 표식을 남기고, 잘못된 경로와 함께 지정했을 때 표식/검사 실행 기록/성공 증거가 없어야 한다.
- [x] 정상·오류·혼합·전체 탐색 경계를 확인한다. 자식 검사에서는 NODE_TEST_CONTEXT를 제거하여 Node의 중첩 테스트 생략과 혼동하지 않는다.
- [x] 보완 전 실패 기록을 records/test-runs에 남긴다.

핵심 검증:

```javascript
assert.notEqual(result.status, 0);
assert.equal(existsSync(marker), false);
assert.equal(selection.status, 'failed');
assert.equal(selection.tests_started, 0);
assert.equal(existsSync(join(fixtureRoot, 'records/local-checks')), false);
```

## 작업 2 — 실행 전 검사와 기록

추가: candidate/preparation/test-selection.mjs  
수정: candidate/scripts/run-tests.mjs

- [x] selectTestFiles(root, requested)를 추가한다. 각 파일을 statSync/accessSync로 확인하고 모두 검사한 뒤 결과를 반환한다.
- [x] 오류가 있으면 실행용 paths를 빈 목록으로 반환한다. diagnostics에는 정상/오류 항목 전체를 보존한다.
- [x] run-tests에서 records/test-selection-checks에 매번 고유한 기록을 쓰고 실패 시 TEST_SELECTION_BLOCKED를 표시한 뒤 종료한다.
- [x] 정상 실행의 기존 test-run 기록에 selection_check 경로를 연결한다. 사본 준비 검사는 앞선 순서를 유지한다.

연결 형태:

```javascript
const selection = selectTestFiles(root, requested);
writeFileSync(selectionPath, JSON.stringify(selectionRecord, null, 2), {flag: 'wx'});
if (selection.status !== 'passed') {
  console.error('TEST_SELECTION_BLOCKED ' + selectionPath);
  process.exit(1);
}
const paths = selection.paths;
```

## 작업 3 — 연결 해시와 회귀

수정: comparison-plan/plan.json, comparison-plan/bundle-manifest.json

- [x] NEW의 candidate/scripts/run-tests.mjs 바이트/해시만 현재 값에 맞춘다. OLD·기대 판정·원문·승인 근거는 변경하지 않는다.
- [x] 대상 검사를 통과시킨 뒤 전체 회귀 검사를 실행한다. 검사 도구 자체의 실패와 실제 모델 평가를 구분한다.

실행 위치는 현재 새 폴더이며 기존 Node로 실행한다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'selection-red' 'candidate/test/test-selection.test.mjs'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'selection-green' 'candidate/test/test-selection.test.mjs'
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' 'candidate/scripts/run-tests.mjs' 'full-local'
```

## 작업 4 — 결과와 보존

- [x] 이전 묶음 manifest의 459개 핵심 파일과 추가 integrity 기록의 해시를 대조한다. 이전 대량 임시 검사 폴더는 그대로 두며 이번에 전부 재해시했다고 표시하지 않는다.
- [x] 이번 사본의 기존 프롬프트·검증기·승인 근거·과거 raw/실패 자료가 동일한지 확인한다.
- [x] 결과 MD, 사용법/재개 안내, 실패·정상 실행 대조와 남은 한계를 새로 저장한다.
- [x] 현재 코드 해시·전체 검사 원문·핵심 납품 파일의 manifest를 연결한다.

## 자체 설계 검토

요청한 차단, 구체적인 오류, 정상 경로 유지, 실패/승인 보존과 로컬 검사까지 각각 위 작업에 연결된다. 비용 한도·의미 판단·프롬프트 변경·독립 재현 묶음 전환은 이번 범위가 아니다. 목표와 완료 조건을 수치화했고, 추가 사용자 확인이 필요한 미정 항목은 없다.

## 코드 검토에 따른 범위 표현 정정

초기 설계의 ‘읽을 수 있는 일반 파일만’은 과도한 보장 표현이었다. 실제 구현의 accessSync(R_OK)는 Windows의 접근 제어 목록(ACL) 전체를 확인하지 않으므로 존재·파일 형식·기본 접근성의 사전 확인으로 표현을 좁혔다. 이번 필수 목표인 누락 파일 실행 전 차단에는 영향이 없다. 권한 검증을 완성했다고 보고하지 않으며, ACL 차단 사례의 별도 실험은 이번에 하지 않았다. [Node.js 공식 문서](https://nodejs.org/download/release/v24.20.0/docs/api/fs.html#fsaccesspath-mode-callback)


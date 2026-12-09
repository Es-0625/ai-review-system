# 개정 0.9 구현·실험 계획

2026-11-11, Asia/Seoul. 사용자가 요청한 0.9 보완과 두 실제 재실행을 같은 작업에서 완료한다. 설계·계획·원인 추적·테스트 우선·독립 에이전트·완료 전 검증 절차를 적용한다. 현재 폴더는 Git 저장소가 아니므로 커밋 대신 이전 파일 해시·문서 사본·개정별 실행 폴더로 추적한다.

## 설계와 범위

프롬프트 0.9·출력 스키마 0.6으로 정의한다. 목적 문구는 `readiness.stages`의 공통 고정값을 출력 스키마 const와 지침이 함께 사용한다. 정확한 값은 validation_plan=`검증 계획 작성`, implementation_prompt=`서비스 구현 프롬프트 작성`이며 reason만 자유 설명이다.

coverage는 실제 수신 상태 execution_state, 수신 슬롯의 received_result_ref, 검증 상태 validation_state(valid/invalid/unverified), 채택 결과 result_ref를 구분한다. 실제 응답이 수신된 이번 두 사례는 execution_state=응답 수신이다. 유효 결과만 result_ref·review_status·criterion_status를 원본대로 채택한다. invalid/unverified는 result_ref와 review_status=null, criterion_status=미검토다. 보고서가 null이면 모든 결과는 unverified이며 유효/무효 목록은 모두 빈 배열이다. C4도 unverified를 형식 오류로 바꾸지 않으며 유효하지 않은 C4 assessment는 null이다. 입력 원문 직접 계산은 검증된 검토 결과의 채택과 구분한다.

대안으로 기존 execution_state에 검증 대기를 추가하는 방법은 수신과 검증을 다시 섞고, 설명에만 상태를 쓰는 방법은 자동 판정을 모호하게 한다. 별도 검증 필드와 수신/채택 참조를 사용하면 필드는 늘지만 각 의미와 검사를 일치시킬 수 있어 선택한다. 다른 분류·선택 이유·검색·시간·C4 직접/의존 조건은 유지한다.

응답 검사는 전달 payload만으로 형식·고정값·coverage·receipt·참조·수치·준비·C4·완료를 모두 확인한다. failed/unavailable 모드의 안전한 보류 응답도 참조 검사를 생략하지 않는다. 전체 실행 검사는 별도로 실제 원본 검토 유효성·검증 보고서의 재검사 대조·전달·해시·응답 검사까지 요구한다. 따라서 안전한 보류 응답 pass=true와 전체 실행 pass=false가 함께 가능하며 전달되지 않은 관리자 검사로 모델에게 C4 복사·전체 완료를 요구하지 않는다. 이 검사는 자연어 전체의 진실성이나 실행 주체의 전자서명을 보장하지 않는다.

실제 표본은 새 조정 취합 2개, failed/unavailable 각 1회다. 기존 0.8 A의 계획·여섯 검토 의미를 재사용하며 새 복사본의 schema/prompt 메타데이터만 0.9 규약에 맞춰 이관한다. 이는 0.9로 독립 검토 12개를 새로 생성한 것이 아니다. failed의 C4 assessment 삭제와 unavailable의 보고서 전달 null을 유지한다. 각 변경을 migration manifest에 기록한다. 정상 A/B는 개발 회귀 fixture로만 사용한다.

## 작업과 확인 기준

- [x] 이전 모든 실행 파일 해시, 주 문서 변경 전 사본을 저장한다. 원본은 읽기만 한다.
- [x] 새 폴더에 코드·개발 시험을 복사하고 버전만 이관한다. 새로운 고정 문자열·coverage·검사 분리 시험을 먼저 실행해 기능 부재 실패를 보존한다.
- [x] protocol-v09.json, build-run.py, format-checks.mjs, handoff-validation.mjs, response-checks.mjs, stage-validator.mjs를 같은 정의로 맞춘다. 원본 의미를 바꾸는 버전 문자열 일괄 치환은 하지 않는다.
- [x] 기존 개발 시험은 스키마/상태의 의도된 변경만 명시적으로 이관한다. 정상 A/B, 시간·품질·C4 조건, failed/unavailable 안전 보류, 잘못된 목적 문구·상태·참조·진행·준비·검사 확인값을 시험한다. JSON 파손 등 기존 중단 경계도 유지한다.
- [x] 준비된 두 입력의 변환 내역과 실제 검증 결과를 대조하고 프롬프트·계약·검증기·개발 시험·입력을 동결한다. 이후 수정하거나 실제 응답을 보완하지 않는다.
- [x] 대화 상속 없는 새 조정 에이전트 두 개에 각 입력 하나씩 전달한다. 재호출 0회·저장 원본 사후 보정 0회. 완료 즉시 출력 해시를 기록한다.
- [x] 전체 실행 검사와 안전한 보류 응답 검사를 따로 수집한다. 자연어의 범위 과장·무효/미검증 혼동도 별도 읽고 실패를 그대로 기록한다.
- [x] README·주 문서의 0.9 정의와 새 실험 절을 갱신한다. 코드 시험과 실제 모델 표본을 구분하고 이전 원본·동결 파일·새 출력·문서 링크를 검증한다.

## 실행 위치·명령

작업 폴더는 `<WORKSPACE>/ai-review-runs/2026-11-11-02`다. Python·Node.js가 필요하다. 실제 모델 호출 전에만 준비·동결 스크립트를 실행한다. 아래 검사는 모델을 재호출하지 않는다. 실험 후 재현은 폴더 복사본에서 수행한다.

```powershell
python -X utf8 run-development-checks.py
node case-failed/validate-run.mjs response
node case-failed/validate-run.mjs all
node case-unavailable/validate-run.mjs response
node case-unavailable/validate-run.mjs all
```

개발 시험은 정상·오류 판별 조건을 모두 만족하면 종료 코드 0이다. response는 해당 취합이 규약에 맞으면 0, all은 두 실패 전달 시험에서 전체 성공이 아니므로 1을 기대한다. 기대값과 실제 결과가 다르면 실패로 보존한다. 제3 완전 준비 사례·최종 구현 프롬프트·실제 서비스 구현은 범위 밖이다.

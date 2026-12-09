# 0.9 개발 시험과 이관 내역

실제 조정 취합과 구분하는 개발 기록이다. 이전 0.8 원본·시험·실패 기록은 수정하지 않는다.

## 기존 821개 시험

2026-11-10-02의 검증기 시험 821개를 새 폴더로 복사했다. 계약 파일 참조와 schema/prompt/validator 버전 문자열을 0.9·0.6으로 맞췄다. 숫자 임계값 0.8이나 계산 값 0.5는 바꾸지 않았다. 동결 시 assignment·분류·시간·검색·C4 정책 및 readiness.stages 값이 이전 계약과 같은지 직접 대조한다.

개발 fixture는 0.8 A/B의 기존 의미를 유지하고 버전·coverage의 새 필드를 채운 수작업 이관 자료다. 원본처럼 실제 새 모델 응답으로 세지 않는다. 기본 fixture를 생성하는 코드 및 오류 주입 기대값에서 다음 의도된 상태 변경만 반영했다.

| 시험 파일 | 의도된 변경 |
|---|---|
| format-checks.test.mjs | 정상 coverage에 valid·received_result_ref 추가, 미실행에 unverified·수신 참조 null. extensions의 지정 채택 참조를 검증 대상에 포함하는 새 기대값으로 변경 |
| handoff-validation.test.mjs | 무효 결과도 실행 상태는 응답 수신을 유지하고 validation_state=invalid로 표시. 잘못된 valid 상태를 거부하는 대조로 변경 |
| c4-stage.test.mjs | 무효 C4의 실행/검증 상태를 분리하고 null assessment·전체 실패 기대는 유지 |
| handoff-builder.test.mjs | 무효 원본/잘못된 assignment ID의 coverage를 새 검증 상태로 표현. 다른 유효 슬롯 오염 거부는 유지 |

첫 전체 실행의 28개 실패는 위 fixture가 아직 새 필수 필드를 갖추지 못했거나 과거 상태·extensions 기대값을 사용한 결과다. 당시 집계와 로그를 migration-development-failures.json·migration-regression-failures.txt에 보존했다. 기존 원본의 기준을 낮추어 통과시킨 것이 아니라, 0.9에서 명시적으로 바뀐 출력 표현과 검사 대상을 이관했다.

## 신규 대조 시험

- v09-response.test.mjs: 정상 A/B·failed·unavailable의 완전한 응답 검사, 목적 문구, 수신/검증/채택 일치, 허위 진행·준비·완료·receipt, 무효·미검증 결과/finding/check 참조, C4, 수치·시간, 변조 보고서, 확장 필드 우회와 허용 메타데이터.
- v09-stage.test.mjs: 안전한 보류 응답 pass와 전체 실행 fail의 공존, response 전용 검사에서 관리자 보고서/원본/설정 파일을 읽지 않음, 목적 문구 오류 거부, 정상 전체 성공의 두 검사 요구.

0.8 전달 시험의 별도 관측 도구 20개는 진단 전용 예외를 사용하므로 0.9 제품 검사로 복사하지 않았다. 기존 폴더에 그대로 보존했고, 0.9에서는 참조 검사를 포함한 정식 응답·전체 실행 검사의 신규 대조로 대체한다. 개발 시험 수와 실제 에이전트 출력 수는 합산하지 않는다.

## 실패부터 확인한 과정

- v09-response-red-confirmed.txt: 신규 42개 중 8개 실패. 기존 검사는 새 coverage를 받지 못하고 purpose const·분리 응답 API가 없음을 확인했다. 첫 초안의 잘못된 스키마 경로 접근은 수정하고 올바른 실패를 별도로 보존했다.
- v09-stage-red-confirmed.txt: 7개 모두 실패. 분리된 검사 결과가 없고 response 모드가 관리자 run-config를 읽는 문제가 확인됐다. 이전 red 로그의 일부는 복사한 검증 보고서 덮어쓰기 방지로 인한 fixture 준비 오류였으며 기능 실패 증거와 구분한다.
- 첫 응답 구현에서 extensions의 임의 basis_refs까지 검사해 기존 분류 설명을 거부했다. 이를 원인별로 확인하고 새 규약이 선언한 채택 참조만 확장 객체까지 검사하도록 범위를 맞췄다. 0.9가 모든 확장 메타데이터를 검증한다는 뜻은 아니다.
- v09-extension-red.txt: 확장 객체의 중첩 validation_receipt 이름과 문자열형 참조로 채택 검사를 우회하는 네 경우가 실패했다. 루트 receipt만 예외로 두고 지정 참조 배열의 타입을 검사해 보완했다.
- 개발용 코드 검토에서 inheritance의 현재 스키마 문구가 0.5로 남은 것을 발견했다. v09-version-text-red.txt의 한 건 실패로 재현한 후 0.6 공통 값으로 맞추고 실제 입력·보고서를 호출 전에 다시 생성했다.
- 같은 검토에서 계획의 배정 순서를 보고서 슬롯 순서로 가정한 회귀가 드러났다. v09-assignment-order-red.txt에 실패를 보존하고 관리 role_catalog 순서와 기준·역할·배정 ID를 연결하도록 고쳤다. 기존에 유효했던 배정 순서 변경을 새 오류로 만들지 않는다.
- 최종 개발 시험은 877/877이다. 기존 이관 821개와 신규 56개(응답 49·단계 7)이며 실제 모델 표본은 포함하지 않는다. 코드 검토 에이전트는 이 중 초기 응답 47개를 직접 확인했고, 최종 877개는 실행 관리자가 이후 수정본에서 실행했다.

현재 전체 시험 결과는 [개발 집계](development-validation.json)와 [전체 로그](../../PUBLICATION.md#omitted-evidence)에 있다. 동결 후에는 실험 원본과 검사 조건을 수정하지 않는다.

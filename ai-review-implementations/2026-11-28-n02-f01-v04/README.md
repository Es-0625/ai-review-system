# F01 C03 A안 — 로컬 구현 후보 0.4

2026-11-28 · Asia/Seoul. **요청한 로컬 구현·검사·독립 코드 검토 완료. 실제 모델 평가는 미실행.**

[기획 0.2](../../ai-review-planning/2026-11-28-c03-plan-v02/README.md)의 C03 A안을 별도 폴더에 적용했다. C03은 산출물·내용상 완료 조건·실제 근거를 함께 판단하고, C04의 미해결 목표 선택과 분리한다. U05=A 선택은 완료 상태다.

| 항목 | 실제 확인한 상태 |
|---|---|
| 후보 / 공통 규칙 / 프롬프트 | N02-F01-0.4 / F01-RULES-0.5 / F01-PROMPT-0.5 |
| 입출력 규약 | F01-CONTRACT-0.3 유지 |
| 수정 전 기준 검사 | 145/145 통과 |
| 수정 후 전체 로컬 검사 | 204/204 통과 |
| 최신 입력·상태·기대값 준비 검사 | 36/36 통과. 모델 출력 검사가 아님 |
| 가상 원문 대조 | 12종의 25개 Source 블록 일치 |
| 독립 명세 / 품질 검토 | 수정이 필요한 결함을 발견하지 못함. 선택 검사 각각 90/90, 64/64 통과 |
| 원본·실패 기록 보존 | 원본 2,029개 해시 불변, 로컬 검사 기록 10개와 소스 스냅샷 보존 |
| 실제 모델 평가·질문 전달·상태 채택·후속 실행 | 미실행 |
| 자연어 의미 정확성·동일 입력 3회 판단 일관성 | 미검증 |

## 반영한 내용

- [공통 규칙 0.5](../../PUBLICATION.md#omitted-evidence)의 C03 문구를 [대상 프롬프트](../../PUBLICATION.md#omitted-evidence)와 [의미 대조 지침](docs/semantic-review-rules.md)에 동일하게 연결했다.
- V06은 C03 met인데 산출물·완료 조건 배열이 비었거나 자기 판단에 open blocking을 연결한 모순을 거부한다. 다른 목표 선택만 미정인 정상 C03은 유지한다.
- 평가의 completion_results로 met/not_met/undetermined를 정확히 비교한다. 기존 must_not_met의 두 비충족 상태 허용은 유지한다.
- 전체 기대값 정의를 호출 전에 검사하고, 잘못된 마지막 자료도 앞선 모델 호출 없이 차단한다. 읽기 전용 준비 검사에서는 모든 최초 입력·상태·일정 결합도 확인한다.
- 현재 계획은 not_authorized/local_validation_only다. 실제 실행 승인이나 live 환경 자료를 만들지 않았다.

## 결과와 재개

- [검증 결과·실패 기록·남은 보완](docs/results-and-next.md)
- [요청 범위와 정책 선택](docs/policy-and-scope.md)
- [12종 가상 입력 준비](docs/fixture-preparation.md)
- [코드 적용 상세](docs/implementation-notes.md)
- [독립 명세 검토](docs/spec-review.md) · [독립 품질 검토](docs/quality-review.md)
- [최종 보존 검사](../../PUBLICATION.md#omitted-evidence) · [산출물 파일 목록](../../PUBLICATION.md#omitted-evidence)
- [재개 안내](docs/resume.md)

원본 v03, 이전 기획·평가와 실패 로그는 보존했다. 독립 검토의 선택 검사는 전체 204개 검사와 겹치므로 별개의 총 검사 수로 합산하지 않는다. 이번 폴더의 candidate 하위에 함께 복사된 과거 버전 설명·근거는 이력 자료이며 현재 완료 상태는 이 README와 새 결과 문서를 따른다. 전체 F01 완료나 실제 모델 판단 개선을 이 로컬 검사만으로 선언하지 않는다.

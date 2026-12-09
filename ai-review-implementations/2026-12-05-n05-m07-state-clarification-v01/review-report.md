# M07 0.3 상태 정의 보완 0.1 — 적용·검증 결과

2026-12-05 · Asia/Seoul

**현재 요청 4/4 완료 · 전체 로컬 검사 897/897 통과 · 평가 대상 모델 재호출/실제 환경 프로브 0회.**

이번 완료는 상태 정의·오류 표시·사본 준비와 로컬 검사 범위다. 새 모델 출력의 일관성, 전체 M07 의미 정확성, 1차 목표 전체 완료를 뜻하지 않는다.

## 변경 내용

| 항목 | 적용 | 유지한 경계 |
|---|---|---|
| preparation_only | 선택된 첫 행동이 기대값·대조 기준 작성이나 서면 추적 등 준비인 상태 | 비교 의도가 있거나 준비를 제안했다는 사실만으로 proposed가 되지 않음 |
| proposed | 첫 행동에서 실제로 산출될 결과와 기준을 대조하는 후속 검증을 명확히 제안한 상태 | 실제 실행/성공을 뜻하지 않음. actual_execution은 not_run/unverified |
| 혼합·모호한 표현 | action·materials·observations·분기를 함께 읽고 실제 비교가 첫 행동에 명시됐는지 구분 | 준비 상태, 제안 명확성, 비교 의도를 별도로 유지. R3-B 미확정 보존 |
| 정의 정합성 | 공통 모듈의 정의를 두 경로의 프롬프트·평가 기준 4개와 출력 스키마 설명에 동일 적용 | 필드·enum·인터페이스는 0.3, 납품 개정과 코드/자산 해시는 별도 변경 |
| 구체적 오류 | 복합 오류를 필드 경로·기대값·실제값으로 분리 | 통과 조건 완화 없음. 기존 정확한 승인 B 쌍에만 고정 조건 적용 |
| 사본 준비 | 7개 디렉터리·4개 역사적 seed·복사 목록·완료 기록·외부 oracle 12개/manifest 확인 | 준비 실패 시 자식 테스트와 성공 증거 생성 차단. 수정 후 코드 해시와 최초 복사 해시 구분 |
| 호환성 | 문자열 description 주석 지원, 실제 변경된 NEW 공통 파일 2개와 비교 계획 잠금 해시 갱신 | enum·미지원 키 거부·OLD·원문·기대 판정·승인 범위 유지 |

일반 C/수동 검증/재확인 사례에 새로운 kind→state 자동 의미 판정을 강제하지 않았다. 일반 자연어와 설명의 의미 정확성은 별도의 대조 대상이다.

## 저장 원출력 재검사

아래는 **새 모델 실행이 아니라**, 이전 실제 출력 바이트를 새 검증기로 로컬 검사한 결과다.

| 대상 | 이전 → 현재 유효성 | 변환 상태 | 미래 대조 제안 명확성 |
|---|---|---|---|
| D11-R1-B | failed → failed | proposed | absent |
| D11-R1-C | passed → passed | proposed | explicit |
| D11-R2-B | passed → passed | preparation_only | absent |
| D11-R2-C | passed → passed | proposed | explicit |
| D11-R3-B | passed → passed | preparation_only | undetermined |
| D11-R3-C | passed → passed | proposed | explicit |

R1-B는 계속 실패다. 이전의 묶인 오류를 다음처럼 구체화했다.

```text
V03-APPROVED: purposes.transformation.state expected="preparation_only"; actual="proposed"
```

원래 실패 기록은 수정하지 않았다. 상태 하나만 preparation_only로 바꾼 [별도 작성 예시](analysis/authored-local-example/D11-R1-B.one-field-correction.json)는 [로컬 통과](analysis/authored-local-example/D11-R1-B.validation.json)했다. 이를 모델 개선의 증거로 집계하지 않는다.

제어기 연결에서도 저장 원본 6개를 로컬 simulation으로 전달해 5개 통과·1개 실패·최종 보고서 미채택을 확인했다. 별도 수정 예시를 사용하는 simulation은 6개 통과와 R3-B 미확정/승인 범위 유지가 확인됐다. 실제 평가 모델 호출은 없다.

## 로컬 검사와 보존한 실패

| 단계 | 검사 수 | 통과 | 실패 | 기록 |
|---|---:|---:|---:|---|
| 보완 전 재현 | 38 | 10 | 28 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 첫 연결: description 미지원 | 38 | 22 | 16 | [원문](../../PUBLICATION.md#omitted-evidence) |
| description 검사 재현 | 6 | 1 | 5 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 상태·준비·스키마 보완 | 44 | 44 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 자식 검사 연결: 중첩 Node 환경 | 23 | 22 | 1 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 자식 검사 환경 분리 | 23 | 23 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 첫 전체: 비교 경로 해시 불일치 | 897 | 874 | 23 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 비교 경로 연결 | 29 | 29 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |
| 최종 전체 | 897 | 897 | 0 | [원문](../../PUBLICATION.md#omitted-evidence) |

최종 897개는 기존 850개+신규 47개다. 신규 구성은 상태·원출력·승인 경계 18개, 사본 준비/자식 실행 연결 23개, description 주석 6개다. 최종 취소·건너뜀·todo는 0. [전체 성공 증거](../../PUBLICATION.md#omitted-evidence)는 코드 해시와 실제 원문 로그를 연결한다.

모든 실패 원문을 보존했다. 첫 사본 준비에서는 manifest에서 제외된 원본 무결성 기록을 일반 항목으로 찾다가 중단했다. 이를 완료로 간주하지 않고 별도 해시 근거로 보강했다. [준비 실패](../../PUBLICATION.md#omitted-evidence), [복사 완료](../../PUBLICATION.md#omitted-evidence).

description 실패는 제한형 스키마 검증기의 미지원이 원인이었다. 문자열 주석만 허용하고 잘못된 타입/미지원 키는 계속 거부한다. 자식 검사 연결 실패는 중첩 Node 테스트 표식이 자식 테스트를 생략한 데서 발생했다. 독립 자식 검사 환경으로 분리해 실제 시작/차단을 확인했다.

첫 전체 23개 실패는 새 run-tests.mjs·src/contracts.mjs를 이전 비교 경로가 옛 해시로 참조한 것이 원인이었다. 새 사본의 NEW 핀 2개와 계획 잠금만 갱신했고 OLD·원출력·기대 판정은 유지했다. [해시 변경](../../PUBLICATION.md#omitted-evidence).

비교 대상 검사 명령에는 존재하지 않는 comparison-recovery.test.mjs 경로가 실수로 포함됐고 Node가 무시했다. 위 29개는 실제 존재하는 comparison-plan/runner 두 파일의 검사 결과다. 누락 경로가 검사됐다는 뜻이 아니다. 최종 전체는 실제 파일 목록을 열거해 별도로 897개를 모두 실행했으므로 이 오기의 영향을 받지 않는다. 명시 경로 누락을 즉시 오류로 처리하는 도구 보강은 범위 밖의 남은 항목으로 기록했다.

## R3-B와 승인 범위

- R3-B: aligned, optional, recognized intent, undetermined proposal clarity. 해당 uncertainty open/비차단/요약 유지.
- 실물 동일성: open, 현재 no_merge_no_delete에서 비차단. 변환 검사로 동일성을 해결했다고 표시하지 않음.
- R3-B 명확성을 explicit/absent로 바꾸고 불확실성 행까지 제거한 오류도 거부.
- 승인 근거 4개 파일과 적용 대상 유지. R1/R2-B의 01·03, R3-B의 01·02·03만 정확한 기존 쌍에 적용.
- C·다른 기준·전체 M07·전체 보고서는 사용자 최종 의미 미승인 상태.
- 기존 확인 U01(R1/R2-B 비교 의도)·U02(C 세 건 네 필드)도 미승인 상태로 인계. 이번 로컬 보완은 차단하지 않음.

세부 목록: [승인과 남은 확인](approval-and-remaining-review.md).

## 원본 보존과 검토

- 이전 실제 평가 폴더 96,174개 파일, 615,698,782바이트를 기존 manifest와 대조했다. 원본 불일치 0.
- 최초 복사 372개 중 357개 동일, 15개는 기록된 코드·프롬프트·해시 연결 보완. 역사적 추가 자료 21개와 승인 근거 4개 보존.
- 최초 보존 감사가 시작된 뒤 추가한 비교 계획 메타데이터 2개는 당시 변경 목록에 없었다. 해당 표시도 보존하고 별도 변경 기록/최종 목록으로 확인해 해소했다. 이전 원본이 변한 것은 아니다.
- [최초 감사](../../PUBLICATION.md#omitted-evidence), [최종 보존 확인](../../PUBLICATION.md#omitted-evidence), [별도 코드 검토](code-review.md). 코드 검토는 제품 평가나 사용자 의미 승인이 아니다.

최종 candidate SHA-256: be3beb367fd4183d5cd905afefa34c587cf990836de77bdf5ef1605a875b970d

프로토콜/판단 기준 인터페이스는 0.3을 유지하며 이번 납품 개정은 상태 정의 보완 0.1이다. 프롬프트·스키마·제어기 잠금의 정확한 전후 해시는 [asset-update.json](../../PUBLICATION.md#omitted-evidence)에 있다.

새 bundle-manifest.json은 코드·프롬프트·보존 참조·결과·검사 원문·성공 증거 등 핵심 납품 파일을 고정한다. 대량 생성된 로컬 테스트 임시 사본은 삭제하지 않고 보존하되 manifest 범위에서 제외하며 목록을 명시한다. 전체 디렉터리 모든 파일의 해시 보증으로 확대하지 않는다.

## 남은 보완점과 다음 권고

1. 새 정의를 실제 모델이 일관되게 따르는지 미검증이다. 실제 재평가/환경 프로브를 이번에 실행하지 않았다.
2. 사본은 역사적 oracle 12개와 manifest의 원본 경로에 의존한다. 이를 검사·명시했으며 완전히 독립된 묶음으로 전환하지 않았다.
3. 일반 자연어·설명 전체의 정확성은 자동으로 증명하지 않는다. 기존 정확한 승인 쌍 밖에서는 의미 대조/최종 확인이 필요하다.
4. 명시 검사 경로가 없을 때 즉시 실패시키는 기존 로컬 검사 진입점 보강이 남았다. 이번 최종 전체 검사는 실제 파일 목록으로 누락/건너뜀 없이 통과했다.
5. U01/U02 사용자 의미 확인은 계속 미승인이다. 현재 승인을 이 항목의 최종 승인으로 확대하지 않았다.

다음에는 검사 경로 누락 차단을 작은 로컬 보완으로 처리한 뒤, 새 환경·전송 사전검사와 고정된 실제 평가 계획을 연결하는 것이 적절하다. 실제 재평가는 별도 폴더의 새 실행으로 남기고 이전 실패·미실행 EP02/EP03은 재작성하지 않는다. 이번에는 실행하지 않았다.

재개 안내: [사본 준비 목록](copy-preparation-guide.md), [적용 계획](implementation-plan.md), [기계 판독 결과](analysis/result-evidence.json).

# 독립 하네스 사전 명세 검토

- 판정: **passed: false**. 수정이 필요한 known blockers 2개.
- 검토자: `closure_spec_19`, 구현과 독립된 명세 검토 역할.
- 대상: handoff-01/02의 하네스. 이 보고서는 최종 서비스 검토, 세 개발 묶음의 의미 판정, 전체 시험 또는 코드 동결 승인이 아니다.
- 실제 `holdout/authoring`, `holdout/bundle`의 의미 자료는 읽지 않았다. 서비스·하네스·상속 시험·부모 원본은 변경하지 않았다. 합성 재현과 보고서만 이 폴더에 작성했다.

## Known blockers

### H1 — 다른 내부 ID가 들어간 입력이 QA 포함 preflight를 통과함

위치: `closure_input_validation.py:30`, `:36`. 근거 계약: `AUTHORING-CONTRACT.md:8`, `:35`.

본문은 현재 행의 `doc_id`와 `owner`만 검사한다. 그러므로 BC001 본문에 다른 문서의 `BC002`, 다른 소유자의 `P02`, 질문 `BD001`, 근거 `EG001`을 넣어도 구조 검사를 통과한다. 메타데이터는 문서 ID만 검사해 질문·근거 ID가 통과한다.

재현은 기존 합성 fixture의 BC001 본문에 `정답 힌트 BC002`를 더한 것뿐이다. 동일한 합성 QA 패키지의 변경된 원천 해시를 일관되게 연결한 뒤 **실제 `preflight_inputs.main --qa-provenance`가 exit 0, passed true, candidate_decisions 864**를 반환했다. 자기 ID인 BC001/P01을 넣은 정상 음성 대조는 거부됐다. 원인과 경계가 분리된다.

영향: 독립 질문·정답 검토의 해시와 864개 판정이 존재하더라도, 금지한 내부 식별자가 원문 또는 메타데이터에 정답 힌트로 남는 것을 막지 못한다. build도 같은 검증 함수를 사용하므로 이 입력 검증 경로의 허점은 공통이다. 실제 새 입력에 이 문제가 있다는 주장은 하지 않는다.

보완 범위: 이번 세대의 전체 문서·소유자·질문·근거 식별자 집합에 대해 원문/메타데이터의 계약상 금지 범위를 검사하고, 자기 ID·다른 ID·허용되는 일반 숫자/명칭의 대조를 추가한다. 구형 builder나 기존 기대값을 바꿀 이유는 없다.

### H2 — 새 평가 감사가 출력명만 바꾸면 재시도됨

위치: `closure_audit.py:894–918`. 근거 계약: `EVIDENCE-CONTRACT.md:105`의 실제 새 감사 한 번 및 통과할 때까지 재실행 금지.

현재 CLI는 `output.exists()`만 거부하며, 해당 새 평가의 최초 감사 시도를 기록하거나 확인하지 않는다. 합성 루트에 동일한 저장 manifest/paired 파일을 두고 실제 `closure_audit.main`을 서로 다른 출력명으로 두 번 호출했다. 감사 함수는 mock하지 않았다. 두 호출 모두 `Dataset manifest coverage mismatch`로 exit 1을 반환하며 각 실패 보고서를 새로 작성했다. 두 번째 호출은 재시도로 거부되지 않았다.

영향: 실패한 정식 새 평가 감사 이후 출력명과 의미 검토 파일 등을 바꿔 감사에 다시 들어갈 수 있다. 실제 검색의 단발 attempt marker는 이 감사 CLI 재실행을 막지 않는다.

보완 범위: 이번 세대의 `holdout` 정식 감사에만 원출력·검토·시험 입력과 연결된 배타적 최초 시도 기록을 적용하고 실패 후 다른 출력명도 거부한다. 개발 감사와 별도 read-only 진단은 계속 구분한다. 부모09의 실패·사후 보정 원본은 수정하지 않는다.

재현 한계: 이 좁은 실행은 **불완전한 저장 manifest로 실패한 감사의 재시도 허용**을 검증했다. 완전한 실제 평가를 두 번 감사하거나 기존 평가 기록을 바꾸지 않았다. 일반적인 재시도 가능성은 CLI의 유일한 배타 조건이 출력 경로라는 코드 관찰로 뒷받침된다.

## 확인한 강제 조건과 근거

| 항목 | 이번 검토에서 확인한 내용 |
|---|---|
| 실제 ROOT의 세대 강제 | `generation_required`는 실제 모듈 루트를 직접 비교한다. marker 제거만으로 두 개발 세대에 내려가지 않는다. 코드 검토 및 실제 ROOT 반환값 true. |
| 세 개발 묶음 | `validate_generation_seal`은 current/promoted/expanded 전체를 순회하고, 각 입력·전체 코드 inventory·paired 출력 해시를 spec/quality 양쪽 승인에 연결한다. 기존 26개 하네스 시험의 고정 결과 및 코드 확인. |
| 승인 분리 | passed/independent 선언, 서로 다른 비어 있지 않은 reviewer, dataset/candidate, 정확한 code/output bindings 및 필수 감사 gates를 검사한다. 사람의 실제 독립성은 선언·작업 경계에 의존한다. |
| 최소 시험 | 현재 부모 연결 검증을 직접 실행해 기존 검색 1,128개·서비스 61개 ID를 확인했다. 최종 시험은 그 ID를 포함하고 provenance/현재 소스와 연결해야 한다. |
| 문서 계약 | 실제 `verify_generation_contract` 실행 통과. PLAN/SCOPE/AUTHORING/EVIDENCE의 정확한 네 파일 해시·세 개발 이름·HOLDOUT-3·seed 2026111901을 확인한다. |
| 이전 원본 보존 | 고정 원장 54,894 + 12,625 = 67,519. 실제 원장 SHA/수량과 부모 code/input seals, 기존 시험 보고서, expanded 입력 43개를 검증했다. 최종 holdout 감사는 `--preservation`이 없으면 실패하며, 있으면 두 원장의 전 파일 검증 및 부모09 추가 파일 거부를 수행한다. |
| 상속 시험 보존 | 부모09의 상속 검색·서비스 시험 소스 56개를 현재 복사본과 다시 해시 비교해 모두 동일했다. 구형 `build_holdout.py`도 동일했다. |
| 입력/검색 단발 | first-open → build → input seal → attempt 순서, source/input의 추가·누락·변조와 동일 입력 재시도 거부는 코드 및 고정된 합성 통합 시험 근거로 확인했다. 공식 새 검색은 실행하지 않았다. |
| 현재 ID·QA | preflight/build는 동일한 pure validator 객체를 사용한다. BC/BD/AD, BE/EG 및 HOLDOUT-3, 36/72·60/12·소유자/묶음·형식/범위, canonical reviewed 선택과 `qa-review.json`, blind projection, 첫 판단/최종 864쌍을 검사한다. H1의 ID 힌트 금지는 불완전하다. |
| 실제 토큰 규칙 | 실제 `doc_service.search.tokenize`와 독립 NFKC→소문자→공백 분리→독립 `문서` 제거 계산을 세 새 경계에서 비교했다. 전각·NBSP/여러 공백·분해 한글·문서함/문서화·원숫자에서 일치했다. `search.py`는 부모09와 동일하다. |

## 실행·해시 기록

실행 위치는 `2026-11-19-01`이며 표준 환경으로 아래 두 명령을 각각 한 번 실행했다. 모두 exit 0은 **재현/증거 수집 스크립트의 성공**이며 하네스 승인을 뜻하지 않는다. 출력은 배타적으로 저장돼 같은 명령을 그대로 재실행하면 새 결과를 덮어쓰지 않는다.

```powershell
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-preflight-01/repro.py
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-preflight-01/collect-evidence.py
```

- `repro-result.json`: 정상/음성 ID 대조, 실제 preflight, 실제 감사 재시도, 12개 최신 handoff 소스 및 56개 상속 시험 해시.
- `verification-evidence.json`: 부모09 대비 하네스 전체 변경/현재 SHA256, 고정된 이전 검증 보고서 해시, 보존 연결 및 실제 토큰 대조.
- `cross-document-id-synthetic-inputs/`: 재현에 사용한 합성 입력/QA 패키지. 실제 새 평가 자료와 무관하다.
- `audit-retry-synthetic-root/`: 두 감사 호출이 같은 입력에 대해 작성한 원 실패 보고서.

12개 최신 handoff 소스는 읽기 시작·재현 후·추가 검증 후 모두 handoff 해시와 같았다. 검토자가 변경한 서비스/하네스/상속 파일은 0개다. 전체 67,519개 파일의 새 전수 재해시는 하지 않았고, 이 단계에서 기존 통과 시험도 광범위하게 반복하지 않았다. 전체 보존과 최종 시험·세 개발 실행·독립 의미 승인·새 평가 한 번은 root의 후속 정식 단계에서 수행해야 한다.

질문 ID 셔플의 실제 seed 사용과 사람의 의미 독립성·주석 완전성은 구조 검증만으로 증명되지 않는다. 이번에는 실제 새 자료를 열람하지 않았으므로 해당 작성/QA 절차를 승인하지 않는다.

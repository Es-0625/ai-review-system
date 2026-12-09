# 독립 하네스 사후 검토 — handoff03

**passed: true, known_blockers: []** — 원래 H1/H2 수정 범위에 한정한다. 최종 전체 소스·서비스·세 개발 의미 검토·코드 동결 승인이 아니다. 서비스 stage15의 별도 실패 보고는 유효하며 서비스 수정 작업이 진행 중이다.

검토자는 `closure_spec_19`이다. 실제 새 평가 의미 자료를 열람하지 않았고 실제 새 감사 marker도 생성하지 않았다. 모든 재현은 이 폴더 아래 합성 루트에서 실행했다.

## 실제 사후 확인

- H1 원재현의 합성 source/QA 패키지를 그대로 복사했다. `closure_qa_check.validate`는 그 패키지의 QA 해시·판정 무결성을 여전히 통과시켰다. 그러나 실제 `preflight_inputs.main --qa-provenance`는 이제 내부 ID 힌트 때문에 **exit 1 / passed false**를 반환했다. 원 실패가 단순히 QA 해시가 틀려서 사라진 것이 아니다.
- 원래 8개 자기/다른 문서·소유자·질문·근거 ID 대조에 전각/소문자 BC002와 일반 명칭 ROAD12를 더해 11개를 독립 실행했다. 금지 ID 10개는 거부되고 ROAD12는 허용됐다.
- H2 원재현의 동일 저장 manifest/paired를 복사해 실제 감사 CLI를 호출했다. 첫 감사는 원래와 같은 저장 입력 오류로 exit 1을 반환하며 원 실패와 배타적 시도 기록을 남겼다. 다른 출력명의 두 번째 호출은 **FileExistsError**로 거부됐고 두 번째 감사 보고서는 생성되지 않았다. 첫 실패와 claim의 SHA256은 재시도 전후 동일했다.
- 원 `spec-preflight-01/repro-result.json`은 handoff03에 기록된 SHA256 `cbd274a804b44e378e3ddc4562293b210014b7646833411d627fe14af92dd109` 그대로 보존돼 있다.
- 변경 3개 파일은 현재·handoff03 해시가 모두 일치하고 code_files에 포함되며 사후 실행 전후 변하지 않았다. handoff03에 연결된 기존 44개 generation/52개 inherited 검증 보고서 등의 해시도 일치했다. 이 광범위한 시험은 다시 실행하지 않았다.

## 수정 코드 검토

`closure_input_validation.py`는 전체 document/owner/family/business/task/evidence ID 집합과 예약 형식을 NFKC·casefold 후 검사한다. 원문 본문과 검색되는 메타데이터를 검사하면서 구조적 주석 참조는 유지한다. 현재 행의 ID만 검사하던 H1 원인이 제거됐다.

`closure_audit.py`의 실제 holdout CLI는 저장 자료 해시 수집/감사 이전에 `closure-holdout-audit-attempt.json`을 배타적으로 생성한다. 실패도 시도를 소비하고, 다른 run/output 이름으로도 같은 marker를 통과할 수 없다. 개발 감사와 명시적 saved-only 분석은 정식 새 감사와 구분된다. 기존 부모09 원본은 변경하지 않는다.

| 변경 파일 | SHA256 |
|---|---|
| closure_input_validation.py | 22f252e1c8394134c3287e5379b5d1a44dbaa170005b8bebad7cd73b2b23c253 |
| closure_audit.py | 45ec852aa75d2930329ef75354a4bb1c6956de53afb4620b7c65683c1991aa87 |
| tests/test_generation_review_guards.py | 55f0f83d6423fd0d9aa804f31dbed7714b728f2b559e4af3b93814271c378a6f |

실행 위치는 `2026-11-19-01`이며 아래 명령을 한 번 실행해 exit 0과 직접 검증 조건의 통과를 확인했다. 기존 출력은 배타적이며 덮어쓰지 않는다.

```powershell
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-preflight-02/recheck.py
```

원자료는 `recheck-result.json`과 `synthetic-root/`에 있다. 실제 감사/검색·완전한 새 평가 재실행은 없었다. 전체 원본 67,519개 재해시, 최종 전체 시험과 세 개발 정식 실행 및 의미 승인도 이번 사후 검토에 포함하지 않았다.

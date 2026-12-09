# 첫 검토 작업 수 보완

## 결정

`audit_qa_provenance`가 `audit_gold_matrix`에 전달하는 임시 딕셔너리에 `reviewed_tasks`를 채운다. 저장된 값이 있으면 그대로 전달하고, 해당 키가 없으면 저장된 `task_reviews`의 행 수를 사용한다. 수정 전에는 이 키가 빠진 입력을 행렬 검증에 전달하면 `KeyError`가 발생했다.

## 소스 검증

| 항목 | 수정 전 | 수정 후 |
|---|---:|---:|
| 바이트 | 122292 | 122393 |
| 행 | 1570 | 1574 |
| 최상위 구문 | 94 | 94 |
| 최상위 함수 | 58 | 58 |

- 수정 전 SHA-256 `9fc34af4c883cbce1e92aab82995d7f9755126af1e37a19a794dca8cf47a3cc7`. 당시 소스는 `post-run-audit-prepared-code-01.py`와 바이트 단위로 일치했다.
- 수정 후 SHA-256 `5fbd3480a5cb4d82ce3bf82e5b7e625e8722c6ea681d39827e04ac664e7adb93`.
- 줄바꿈 바이트를 포함한 비교 결과 기존 1251행 하나가 아래 5행으로 바뀌었다.
- 추상 구문 트리(AST)에서 변경된 최상위 구문은 `audit_qa_provenance` 하나다. 추가된 `reviewed_tasks` 항목을 제외한 두 AST가 전체 모듈에서 일치했다. `audit_gold_matrix`와 `prepare`가 지정한 기존 핵심 함수 19개의 AST도 일치했다.
- 기존 테스트 소스 40개(`post-run-audit-selftest.py` 포함)의 파일명과 SHA-256을 결합한 다이제스트가 수정 전후 일치했다. 값은 `143150451501e71495e889416a60c6f21c8e27da1464fc75b9e8fdf4378d653d`이다.

```diff
--- post_run_audit.py (before)
+++ post_run_audit.py (after)
@@ -1249,5 +1249,9 @@
     # Only the first pass's own accepted IDs are reconciled here. Differences
     # from authored labels are not failures; final adjudication is checked later.
-    matrix = audit_gold_matrix(reviews, source_documents, {**first_pass, 'passed': first_pass.get('errors') == []})
+    matrix = audit_gold_matrix(reviews, source_documents, {
+        **first_pass,
+        'reviewed_tasks': first_pass.get('reviewed_tasks', len(reviews)),
+        'passed': first_pass.get('errors') == [],
+    })
     return {**matrix, 'blind_manifest_sha256': sha(directory / 'qa-blind-manifest.json'),
             'first_pass_sha256': sha(directory / 'qa-independent-decisions.json'), 'blind_sha256': blind_hash,
```

## 가상 데이터 검증

- 수정 전에는 작업 수를 생략한 4개 사례가 모두 `KeyError`를 재현했다. 틀린 작업 수를 명시한 사례는 기존 검증에서 거부됐다. [수정 전 로그](../../../PUBLICATION.md#omitted-evidence)
- 수정 후 테스트 5개가 통과했다. 72개 검토 행과 864개 판단 행을 대조했고 입력 파일 전체의 바이트와 첫 검토 SHA-256을 확인했다. 명시된 작업 수 오류, 행 누락, 행 중복, 채택 판단 불일치도 각각 거부했다. [수정 후 로그](../../../PUBLICATION.md#omitted-evidence)
- 새 테스트는 별도 실행했다. 기존 준비 과정의 테스트 목록은 고정되어 있고, 보호 파일 목록은 `tests/*.py`를 자동으로 포함한다.

**독립 명세 검토 03 — 실패**

기존 명세01의52개와 명세02의12개 입력·기대값은 그대로 재실행해 모두 통과했다. 하지만 **가정 연결절을 보고자 지정어로 허용하는 P1 잔여 결함1개**를 확인했다. 같은 원인의 반례를 확인한 뒤 추가 자연어 탐색은 중단했다. 새 holdout·작성자 내용은 열지 않았고, 검색 비교나 서비스·시험 수정도 하지 않았다.

**SPEC03-01: 가정 연결절이 실제 완료보고로 바뀜**

질문은 `푸른 표찰 배포를 완료한 자료`다.

| 본문 | 실제 observed_state / fit | 기대 |
| --- | --- | --- |
| 푸른 표찰 배포를 마쳤다고 가정하면 담당자가 보고했다. | uncertain / unknown | uncertain / unknown |
| 푸른 표찰 배포를 마쳤다고 가정하니까 담당자가 보고했다. | **done / supported** | uncertain / unknown |
| 푸른 표찰 배포를 마쳤다고 가정하니 담당자가 보고했다. | **done / supported** | uncertain / unknown |
| 푸른 표찰 배포를 마쳤다고 인수 담당자가 보고했다. | done / supported | done / supported |
| 푸른 표찰 배포를 마쳤다고 담당자가 보고한 사실은 없다. | uncertain / unknown | uncertain / unknown |

`service/doc_service/search_scope.py:57–92`에서 REPORT_ACTOR는 여전히 임의 지정어를 받아들인다. reporting_actor의 어미 차단 목록은 `면`을 거부하지만 `니/니까`로 연결된 `가정하니/가정하니까`를 명사로 허용한다. 이 문장에서 완료 사실은 가정의 내용이며, 담당자의 보고 동사가 실제 완료 내용을 직접 주장하는 구조로 확인되지 않는다. 따라서 완료 조건의 근거로 승격해서는 안 된다.

이는 명시된 가정 어간에서 연결 어미만 바뀌었을 때 같은 잔여 원인이 나타난 사례다. 한정된 어미 목록에 없다는 이유만으로 명사라고 확정하는 규칙의 문제이며, 모든 한국어를 해석하라는 범위 확장이 아니다. 정상 보고자와 보고 부정 대조군은 유지됐다. 원문·질문·requirements·evidence 전체는 `conditional-tail-probes.json`에 보존했다.

**검증과 소스 연결**

- 명세01 원본 스크립트의 사례를 수정 없이 실행: **52/52**. 결과는 `prior-52-rerun.json`.
- 명세02 원본12개 입력과 기대값을 수정 없이 실행: **12/12**. 결과는 `prior-12-rerun.json`.
- 구현자의 실제 최종 전체 시험: **647/647**, 실패·오류·건너뜀0. 원본은 `reports/impl-spec02-regression-02/`. 이번 검토자는 전체 시험을 재실행하지 않았다.
- 현재 discovery647개 = result의 성공 ID = stdout의 ok ID를 독립 대조했다. result/stdout SHA와 `impl-verification-04/full-suite-evidence.json`의 현재 서비스·시험 해시도 모두 일치한다.
- 검토 시작·종료의 정확한 protected_code_files **54개 해시 동일**, 스냅샷 이후 변경0. 명세02 이후 차이는 search_scope.py와 신규 test_target_report_modifiers.py뿐이다. 기존638개를 담은24개 시험 파일은 모두 동일하다.

전체 시험의 실제 원본 경로와 해시는 다음과 같다.

| 파일 | 원본 경로 / SHA-256 |
| --- | --- |
| result | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec02-regression-02/result.json` |
| result SHA | `9b164938395eda5de45c0fc6fa09c47455e2d4dddb9c2a3286c0d758b6c57226` |
| stdout | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec02-regression-02/stdout.txt` |
| stdout SHA | `9e0df6458b71555fc5f4fc2e7d7aa5c6525e0f77da6d021413f94b6dcf6613e3` |

상세 test ID와 소스 대조는 `full-suite-evidence.json`, 전체 보호 파일 원장은 `source-before.json`·`source-after.json`·`source-stability.json`에 있다. `review.json`은 `passed:false`, `known_blockers`1개와 정확한54개 해시를 담는다. 검토01·02 파일은 수정하지 않았다.

**저장된 root 실행의 범위**

root의 dev-02 저장 summary에서 본문/기존 메타데이터/개선 H1은32/34/44, H3은50/53/52이며 기존 두 검색의 원응답 동일성이 true임을 확인했다. 서비스 regression-02는61/61, 실패·오류0이고 change-boundaries-02도 통과했다. 이 결과들은 `root-saved-results.json`에 원본 경로·해시와 함께 기록했으며 검토자의 새 실행으로 표시하지 않았다.

기존 시험과 저장 개발 결과의 성공은 이번 가정 연결절 반례를 검사하지 못하므로 명세 통과를 대신하지 않는다. 지한 등 이름과 활용형이 겹쳐 uncertain으로 남는 문서화된 보수적 제한과, 가정 연결절을 done으로 확정하는 이번 오류도 구별한다. AD037의 오선택 제거와 정답 근거 미회수, AD040의 함수상 완료와 공식 범위·상태 unavailable 역시 별도 축으로 유지해야 한다.

이번 검토는 실패로 종료한다. 임의 단어를 명사라고 인정하는 원인을 수정한 뒤, 이전 실패 원본을 보존한 새 번호의 독립 검토가 필요하다.

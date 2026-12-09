**독립 명세 검토 05 — 정의된 범위 통과**

보고된 앞 위치 보고자의 우회, 기존 반례, 변경 경계와 실제 시험 원본 연결을 확인했다. 이 범위에서 남은 차단 사항은 없다. `review.json`은 **passed:true, known_blockers:[]**이며 정확한56개 protected_code_files 해시를 담는다. 일반 한국어 전체, 근거 회수 완성, 검색 정확도 향상에 대한 승인으로 해석하지 않는다. 품질 검토는 별도 후속 단계다.

**보고자 위치 우회 확인**

closed_report_prefix는 기존6개 역할과 가/이/은/는/의 표시를 찾고, 절 처음부터 역할까지 전체를 기존 reporting_actor에 대입한다. 가정한 담당자·자유 이름이 앞에 있어도 익명 tail로 우회하지 못한다. suffix의 닫힌 보고자 목록과 종결 문법은 그대로다. 중간 역할이나 복수 역할의 경계를 임의로 잘라내지 않고 미해결로 남긴다. 추가된 일반 명사 추정이나 이름 예외는 없다.

| 직접 재검사 | 결과 |
| --- | --- |
| 명세01 원본 입력·기대값 | 52/52 |
| 명세02 원본 입력·기대값 | 12/12 |
| 명세03 원본 입력·기대값 | 5/5 |
| 명세04 앞뒤 위치6개 | 6/6 |
| 새 위치 시험9개 method | 9/9, 실패·오류0 |
| prefix-route18개 기록의 함수 상태와 실제 관찰 | 18/18 |
| 중간 역할6개 현재 결과 | 저장된 after 근거와6/6 일치 |

75개 기존 probe의 원문과 기대값은 수정하지 않았다. 명세03·04 기대는 기존 보고서 표에서 가져왔고 원본 JSON 입력을 그대로 사용했다. 재실행 코드와 원출력은 `recheck_recorded.py`, `prior-spec01-rerun.json`부터 `prior-spec04-rerun.json`, `scoped-prefix-tests/`에 있다. 새로운 문법 범위를 탐색하거나 전체 시험을 추가 재실행하지 않았다.

**상태 판정과 실제 회수는 별개**

정상 인수 담당자의 앞 위치 보고는6개 prefix 경로에서 상태 함수가 True다. 그러나 실제 관찰은 직접·소유 접수형만 각각1개이고, 제목·별칭·생략 연속·인접4경로는 각각0개다. 기존 엄격한 대상 연결을 유지한 결과이며 이를6개 근거 회수 성공으로 세지 않았다. `prefix-route-recheck.json`은 함수 판단과 실제 evidence를 따로 저장한다.

`푸른 표찰 배포는 인수 담당자가 마쳤다고 보고했다` 같은 정상 중간 역할 보고도 현재는 uncertain이다. 저장된 수정 전 done과 직접 재확인한 수정 후 uncertain은 **지원·회수 비용**이다. 원문이 실제 불확실하다는 의미 정답이나 정확도 개선이 아니다. `medial-cost-recheck.json`에서 저장 before와 이번 실제 after를 구별했다. 이번 검토에서 before를 새 실행한 것으로 표시하지 않았다.

앞서 승인한 자유 보고자 지원 축소90사례의 비용도 유지된다. 명세04에서 독립 확인한 관찰90 유지·done90→0·supported72→0은 일반 정확도 개선이 아니며, 같은 입력의 경로·띄어쓰기 변형을 포함한90개 assertion이다. 이번에는 기존654개 시험의 기대값을 추가 변경하지 않았다. 표시된 역할·조사 밖 일반 보고자 해석은 이 보완의 보장 범위가 아니다.

**변경 경계와 최종 시험 근거**

- 검토 시작·종료의 정확한56개 보호 해시가 동일하다. 구현자의 최종 write-stop 기록·protected inventory·실제 전체 시험 소스 해시와도 모두 일치한다.
- 명세04 이후 변경은 search_scope.py와 새 test_target_report_actor_position.py뿐이다. 함수 AST의 차이는 새 closed_report_prefix와 asserted_state의 공통 호출 연결이다. 역할6개·일반 직무/장소12개는 확장하지 않았다.
- 기존654개를 담은26개 시험 파일은 보존된654 스냅샷과 바이트 동일하다. 스냅샷66개 파일의 해시도 모두 검증했다.
- 원래598개를 담은21개 시험 파일은 OLD와 AST를 독립 대조했다. 승인된 두 fixture 경로 이동 외 기대값 변경이 없다. 검색 점수·시간·완료 범위·대상 연결·평가기도 보존됐다.
- 구현자의 **실제663/663** 원본을 확인했다. 실패·오류·건너뜀0이며 현재 discovery663개 = result 성공 ID = stdout ok ID이고 중복 ID가 없다. 이번 검토자는 이 전체 실행을 재실행하지 않았다.

| 실제 전체 시험 파일 | 절대 경로 / SHA-256 |
| --- | --- |
| result | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec04-regression-01/result.json` |
| result SHA | `cf696f1fe56aba7f096845141a8525ebd65ed5314384a3b6df1a0eb0a9c94c7a` |
| stdout | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec04-regression-01/stdout.txt` |
| stdout SHA | `071840f52a4a1e86eb06645c3cc2cff0845ef939023e6ef3fa6b074a9acd24a2` |
| search_scope.py SHA | `be42473a067aa7d8afbc4930ab62302e835d5ea6676ad61de29e1394deab0b59` |

상세 연결은 `full-suite-evidence.json`, `boundary-audit.json`, `source-before.json`, `source-after.json`, `source-stability.json`에 있다. 검토 도구가 새 스냅샷 manifest의 경로 형식을 처음 잘못 가정한 오류는 실제 files/path 구조로 바로잡아66개 해시를 완료했고 `audit-note.json`에 남겼다. production·시험 실패로 집계하지 않았다.

**저장 개발 결과의 해석**

root의 최종 dev-04 저장 결과는 H1 32/34/44, H3 50/53/52로 이전과 같다. 기존 두 검색의 원응답 동일성은 true다. 사용 근거는 올바른 대상37·다른 대상0, 상태 matched25·mismatched0·unavailable12이며 정답 근거 회수는11/43, 근거 없음32다. service regression-04는61/61이고 변경 경계 검사도 통과했다. 원본 경로·해시는 `root-saved-results.json`에 있으며 검토자의 새 검색 실행으로 표시하지 않았다.

AD037의 잘못된 대상 근거 제외와 정답 근거 미회수, AD040의 함수상 done과 공식 범위·상태 unavailable은 여전히 구분해야 한다. 제한된 명세 통과를 이 한계의 해결이나 새 평가 성공으로 확장하지 않는다.

새 holdout·작성자 내용을 열지 않았고 production·시험·이전 검토 원본을 수정하지 않았다. 명세05 산출물 쓰기를 종료한다.

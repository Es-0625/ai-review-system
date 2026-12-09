**독립 명세 검토 04 — 실패**

닫힌 보고자 허용 목록과 승인된 자유 이름 지원 축소는 코드·규약·시험·비용 기록에 반영됐다. 하지만 보고자가 완료 인용 **앞**에 있으면 익명 보고 경로로 검사 전체를 우회하므로 P1 차단 사항1개를 남긴다. 이 검토는 시작 시점의654개 시험 버전과55개 보호 파일 해시에 적용된다. fail-fast 이후 보완 작업의 성공 여부를 주장하지 않는다.

**SPEC04-01: 앞에 명시된 보고자를 익명 보고로 처리**

질문: `푸른 표찰 배포를 완료한 자료`

| 본문 | 실제 observed_state / fit | 판정 |
| --- | --- | --- |
| 푸른 표찰 배포를 마쳤다고 가정한 담당자가 보고했다. | uncertain / unknown | 예상대로 거부 |
| 가정한 담당자가 푸른 표찰 배포를 마쳤다고 보고했다. | **done / supported** | 가정한 보고자가 검사 우회 |
| 푸른 표찰 배포를 마쳤다고 민서 담당자가 보고했다. | uncertain / unknown | 승인된 지원 축소대로 미해결 |
| 민서 담당자가 푸른 표찰 배포를 마쳤다고 보고했다. | **done / supported** | 같은 자유 이름의 지원 경계가 위치에 따라 달라짐 |
| 인수 담당자가 푸른 표찰 배포를 마쳤다고 보고했다. | done / supported | 정상 대조군 |
| 푸른 표찰 배포를 마쳤다고 인수 담당자가 보고했다. | done / supported | 정상 대조군 |

`service/doc_service/search_scope.py`의 asserted_state는 완료 인용 동사 뒤 tail만 closed_report_tail에 전달한다. 명시 보고자가 앞에 있으면 tail은 `보고했다`가 되어 고정 익명 종결 분기에서 true를 반환한다. 앞의 `가정한 담당자가`는 reporting_actor의 전체 일치 검사를 거치지 않는다. prefix의 REPORT_ADJUNCT도 이 관형 표현을 차단하지 않는다. 원문과 전체 requirements/evidence는 `actor-position-probes.json`에 있다.

새 어미나 이름을 폭넓게 인식하라는 요구가 아니다. 앞뒤의 명시 보고자 자리에 같은 닫힌 소비 또는 미해결 판단이 적용돼야 한다. 현재 목록과 뒤 위치의 fullmatch 자체는 적절히 제한돼 있지만 익명 분기가 앞 위치의 명시 보고자를 우회한다. 반례 확인 후 다른 문법 탐색은 중단했다.

**지원 축소는 승인된 비용으로 별도 확인**

역할6개와 일반 직무8개·장소4개는 개인·기관·문서별 정답 목록이 아니다. 자유 이름과 지정어 일부 문자열, 인용부호를 이름 증거로 삼는 일반 포획 정규식은 제거됐다. 규약5와 최신 IMPLEMENTATION.md는 자유 이름의 uncertain을 원문의 실제 불확실성 정답으로 보지 않으며, 독립 검사에서 오판·미검증 비용을 그대로 남기도록 명시한다. 이 결정은 승인된 지원 축소이므로 별도 blocker로 집계하지 않는다.

90개 지원 축소 사례를 **보존된647 코드와 검토한654 코드 양쪽에서 독립 함수 실행**했다. 저장된 cases-before-v2/cases-after의 모든 query/body·기대값·before/after evidence와 실제 재실행 결과가 일치한다.

| 비용 | 647 코드 | 654 코드 |
| --- | ---: | ---: |
| assertion 사례 | 90 | 90 |
| 실제 clause가 남은 관찰 | 90 | 90 |
| done 관찰 | 90 | 0 |
| 완료 조건 supported | 72 | 0 |

이는 관찰 문자열의 삭제가 아니라 완료 근거로 사용할 수 없게 된 손실이다. 같은 입력의 연결 경로·띄어쓰기 변형이 포함되므로90개 독립 문서나 일반 정확도 표본이 아니다. 이전 inquiry18개는 원래도 fit unknown이었다. 기대값 변경을 정확도 개선으로 기록하지 않았다.

변경은 이번에 새로 만든3개 시험 파일의4개 method에 해당한다. 명시 인명4사례, 경로별 인명12사례, 복합 업무명2사례, 띄어쓰기·경로별 자유 지정어72사례로 합계90이다. 지한의 기존 uncertain 기대는 유지됐고 이름·설명만 정리됐다. 검토자가 생성한 정확한 전후 diff는 `independent-expectation-diff.patch`, 파일·입력·해시 검증은 `support-reduction-audit.json`에 있다. 최초 매핑의 두 원문 기록 오류와 수정v2는 모두 보존돼 있으며, 이번 독립 재실행은 수정된 실제 원문90개를 사용했다.

**검증과 원본 연결**

- 원래598개를 담은21개 시험 파일은 OLD와 byte/AST를 대조했다. 허용된 두 fixture의 `dev/` → `recall-dev/` 이동 이외 기대값 변경은 없다.
- 수정 전61개 파일 스냅샷은 모든 저장 파일의 SHA를 manifest와 대조해 일치했다. 이 스냅샷의 서비스는647 코드이며 승인된 새 규약은 코드 수정 전에 이미 기록된 상태다.
- 구현자의 최종 전체 시험은 **654/654**, 실패·오류·건너뜀0이다. 검토자는 전체 시험을 재실행하지 않았다. 실제 discovery654개·result 성공 ID·stdout ok ID를 대조했다.
- 최종 전체 시험에 연결된 정확한55개 보호 해시와 검토 시작 해시가 일치한다. 종료 해시 확인 시점까지 변경0이었다. 원본 명세01·02·03은 수정하지 않았다.
- 구현자의 저장된 기존 probe52/52·12/12·5/5는 원본 경로·해시와 함께 별도로 기록했다. 이번 검토자의 새 실행은 위치 반례6개와 지원 축소 전후90개이며 저장 probe를 새 실행으로 표시하지 않았다.

전체 시험 원본:

| 파일 | 절대 경로 / SHA-256 |
| --- | --- |
| result | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec03-regression-01/result.json` |
| result SHA | `8d5d48af69f05570ec2edccf3c8207c22fe78199bdd3859136b5ca106110eb32` |
| stdout | `<WORKSPACE>/ai-review-runs/2026-11-14-01/reports/impl-spec03-regression-01/stdout.txt` |
| stdout SHA | `1920d594ae85dd47d8f078fa5134dac4c0efc526543e796f6a0d926dcbe5b3c7` |
| 검토한 search_scope.py SHA | `119b17f482ba4e1c4504de0d7776dff49bbb913998b88a1d0f09679ce9406489` |

상세647/654 함수 결과는 `support-recheck-before.json`·`support-recheck-after.json`,654 시험 연결은 `full-suite-evidence.json`, 정확한 전체55개 해시는 `review.json`·`source-before.json`·`source-after.json`에 있다. 새 holdout·작성자 내용은 열지 않았고, 검색 비교 및 production·시험 변경을 수행하지 않았다.

root의 dev-03·service regression-03·change-boundaries-03 저장 결과도 원본 해시로 연결했다. 검색 H1/H3은32/34/44 및50/53/52로 이전과 같고, 기존 두 검색 원응답 동일성은 true이며 서비스는61/61이다. 이 결과나654개 시험 통과는 이번 앞 위치 우회를 검사하지 못하므로 명세 통과를 대신하지 않는다. AD037의 잘못된 근거 제외와 올바른 근거 미회수, AD040의 함수상 done과 공식 unavailable은 별도 판단으로 유지해야 한다.

명세04는 실패로 종료하며, 앞뒤 보고자의 동일 소비를 보완한 뒤 새 번호의 검토가 필요하다.

**독립 명세 검토 01 — 실패**

NEW는 `2026-11-14-01`, OLD는 `2026-11-13-02`다. 새 평가·작성자 내용을 열지 않았고 검색 비교를 실행하지 않았다. 서비스·시험 파일도 변경하지 않았다. 이 검토 폴더에만 근거를 썼다. `run_comparison.protected_code_files()`의 정확한 52개 파일을 검토 전후 해시로 대조했으며 변경은 없었다. `review.json`의 `passed`는 **false**다.

**차단 사항**

1. **[P1] 가상의 보고자가 실제 완료 근거가 된다.** `service/doc_service/search_scope.py:57–77,185`. 질문 `푸른 표찰 배포 완료 여부`, 본문 `푸른 표찰 배포를 마쳤다고 존재하지 않는 담당자가 보고했다.`는 OLD uncertain → NEW done이다. `상상 속 담당자`와 보고 자체를 불확실하게 만드는 `아마`도 done이다. REPORT_ACTOR의 임의 단어 수식 허용과 한정된 문자열 차단 조합이 원인이다. 직접·제목·명시 약칭·같은 문장 연속·인접 수량 연결의 다섯 경로 및 보고 접수형에서 재현했다. 역할 머리가 있다는 사실만으로 불확실한 수식을 버려서는 안 된다.
2. **[P1] 정상 업무명의 일부가 완료보고를 uncertain으로 바꾼다.** `service/doc_service/search_scope.py:59,185`. `가정통신문 점검을 마쳤다고 보고했다.`는 OLD done → NEW uncertain이다. `가상계좌`, `미확인 차량`, `수량 추정 시스템`도 같은 문제다. 업무 대상의 단어와 보고의 가정·불확실성을 구별하지 않고 전체 절을 검색한다. 명시 약칭 경로에서도 재현되며, `가정통신문 배포를 마쳤다고 보고했다. 앞 세 묶음 배포를 완료했다.`는 OLD [done, done] → NEW [uncertain]으로 다음 주어 생략 근거까지 사라진다.
3. **[P2] 독립 요청이 보고 문맥 제거에 가려진다.** `service/doc_service/search_focus.py:78–87`. `푸른 보관함 이관의 승인 여부를 확인해줘, 그리고 보고를 받은 뒤 달빛 목록 편성의 승인 여부를 확인해줘.`는 두 요청인데 첫 요청을 background로 삭제하고 달빛만 선택한다. 새 independent_requests 검사는 BACKGROUND_PREFIXES 뒤에 있으므로 삭제된 요청을 셀 수 없다. OLD에도 있던 결함이지만 이번 계약의 독립 두 요청 보존 조건은 아직 충족하지 못한다. 두 상태 문의 전체를 따옴표로 감싼 경우에도 따옴표 내용을 통째로 지워 ambiguity가 보존되지 않는다. 단순 따옴표 업무명과 인용된 배경은 정상 대조군으로 함께 보존해야 한다.

직접 재현 입력, 기대값, 실제 requirements/evidence, OLD 비교는 `independent_probes.py`, `independent-new.json`, `independent-old.json`에 있다. 초기 탐색 원본도 `initial-probes.json`, `role-probes.json`에 보존했다. 독립 요청의 따옴표 사례는 보통 관찰이 비어 있었으므로, 그 사례 자체를 잘못된 완료 단정으로 과장하지 않았다. 첫 번째 보고 문맥 사례에서는 실제로 둘째 대상의 not_approved 관찰을 반환한다.

**실행한 검증과 이미 저장된 증거의 구별**

| 항목 | 확인 결과 |
| --- | --- |
| 검토자가 새로 실행한 독립 probe | 52개 중 NEW 32개 통과, 20개 실패. 같은 입력 OLD 37개 통과. OLD 대비 새 실패18개, 개선13개, 양쪽 실패2개. 발견용 묶음이며 일반 정확도 지표가 아니다. |
| 검토자가 새로 실행한 추가 시험 | `run_search_tests.py --pattern test_target_report*.py`: 25/25, 실패·오류0. 이 성공만으로 독립 반례를 덮지 않는다. 결과는 `scoped-tests/`다. |
| 구현자의 실제 전체 시험 원본 | `reports/impl-target-report-regression-02/`: 623/623, 실패·오류·건너뜀0. 검토자는 전체 시험을 재실행하지 않았다. |
| 전체 시험 증거 교차 확인 | 현재 623개 test ID = result successful_tests = stdout의 ok ID. 현재 서비스·추가 시험 SHA가 구현자의 source inventory와 일치. result 자체에 동결 manifest가 내장된 것은 아니며 이 한계를 기록했다. |
| 변경 경계 | 서비스는 search_focus.py/search_scope.py 두 파일만 변경. 기존21시험 파일은 바이트 동일 또는 허용된 두 fixture 경로 변경뿐. search.py/completion_scope.py/search_intent.py/evidence_links.py/metrics/evidence/scope evaluator 동일. |

전체 시험의 **절대 원본 경로**, result/stdout SHA-256, 모든 test ID와 소스 해시 확인은 `full-suite-evidence.json`과 `review.json`에 있다. `boundary-audit-02.json`은 독립 byte/AST 검사다. 첫 감사 스크립트가 경로 전체 대신 단독 `dev` 상수를 가정한 검토 도구 오류는 원본에 남겨 두고, 수정 검증 파일에서 두 파일의 `dev/` → `recall-dev/` 접두사 변경만 허용했다. production의 문제로 집계하지 않았다. 전후 보호 코드 원장은 `source-before.json`, `source-after.json`, `source-stability.json`이다.

**정상 대조군과 알려진 개발 사례**

참고 목적어를 완료·승인 주어로 잘못 쓰는 직접 경로는 새 규칙으로 제외된다. 실제 지배 대상이 질문 대상인 정상 근거는 유지된다. 선언되지 않은 이름을 만들어 연결하지 않았고, 참고 대상의 alias·연속·carry 거부 대조군도 유지했다. 정상 담당자·접수 보고는 done이며, 부분 보고의 done과 전체 완료 조건의 unknown/part_of도 분리된다. 일부 가정·부정·미래 꼬리는 uncertain으로 유지되지만 위 보고자 수식 경계를 포괄하지 못했다.

AD004/AC006/EV0021, AD040/AC024/EV0093, AD043/AC021/EV0083, AD054/AC030/EV0117, AD066/AC036/EV0142의 실제 보고는 함수 수준에서 done이다. AD040은 기존 회선 수량·단위 미지원 때문에 공식 상태 검사가 unavailable인 상태로 남는다. 함수 결과 개선을 공식 검증 성공으로 바꾸지 않는다. 실제 함수 출력을 `actual-development-functions.json`에 저장했다.

AD037은 물결선/N4-A를 질문 대상으로 선택하고 기존 탐방로 센서/N4-C 근거를 제외한다. AC020·AC023·AC024에서 선택된 관찰은 각각0개다. 이는 잘못된 근거 선택 제거이며 올바른 근거 회수의 완료가 아니다. 선언되지 않은 alias를 추가하지 않았다는 제한도 유지한다.

root가 저장한 dev-01과 OLD holdout-01 summary를 읽어 교차 확인했다. body/metadata/improved H1은 32/34/44, H3은 50/53/52로 동일하다. 사용한 올바른 대상 인용은37 그대로이며 잘못된 인용은3→0, 상태 matched21→25·mismatched4→0·unavailable15→12다. 정답 근거 회수11/43과 요청 범위 matched16/32는 그대로다. body/meta exact raw-response match는 새 summary에 true로 기록돼 있다. 검토자는 검색을 재실행하지 않았고 저장 summary를 대조했다. 원본 경로·해시는 `saved-dev-summary-check.json`에 있다.

현재 구현은 일부 실제 오류를 개선했지만 위 차단 사항 때문에 명세 통과나 최종 동결을 승인할 수 없다. 동일 구현자가 원인 단위로 수정하고 새 번호의 독립 검토를 받아야 한다. 이 검토01의 원본과 실패 결과는 보존한다.

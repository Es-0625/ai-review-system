# 독립 서비스 사후 검토 — stage19

**passed: false / known_blockers: [S4b]**.

이전 15개 원대조의 공개 유무는 15/15 기대와 일치했고, 기존 7개 실패는 모두 해결됐다. 정상 복수 요구 3개도 요청한 두 역할의 실제 인용을 모두 반환했다. 다만 완료 목적어 보완에 직접 관련된 추가 경계 4개 중 1개에서 다른 세부 작업의 완료를 상위 작업 완료로 공개했다. 따라서 최종 명세 승인을 할 수 없다.

검토자 `closure_spec_19`는 구현과 독립된 역할이며 서비스·기존 시험·정답·원본을 수정하지 않았다. 새 holdout 의미 자료는 열람하지 않았다. 이번은 stage19 사전 검토이며 최종 세 개발·전수 의미 검토/승인은 아니다.

## 해결 확인

이전 `spec-service-preflight-01/probe-results.json`의 15개 query/body/기대를 그대로 읽어 새로운 합성 DB에서 실제 `Service.dispatch` 검색으로 재실행했다. 질문이나 기대값을 수정하지 않았다.

- plain `알려 주세요`와 `및`에서도 담당자·재료 등의 누락을 거부했다.
- 정상 장소+담당자 두 질문은 `work_place`, `responsible_person`의 인용을 각각 반환했다.
- 정상 재료+바탕색 질문은 `material`, `background_color`의 인용을 각각 반환했다.
- 같은 문장 속 다른 업무의 완료, 부정된 완료 보고, 거짓 완료 주장, 논의 완료를 수행 완료로 쓰던 원 음성은 모두 보류했다.
- 추가 관련 대조에서 실제 완료 보고 접수는 공개하고 접수 부정은 보류했다. 명시된 부착 작업을 묻고 부착 완료가 기록된 정상 대조도 공개했다.

코드상으로도 연결어/종결형에 따른 요구 항목 소실을 줄이고, 복합 문장의 명시된 업무별 구간을 나누며, 완료 보고의 전체 꼬리와 완료 목적어를 확인하는 경로가 추가됐다. 이번 성공 대조는 해당 제한된 구문 경계의 해결 근거이며 전체 한국어 해석을 승인하는 의미가 아니다.

## S4b — 부착 완료를 교체 완료로 확대함

위치: `service/doc_service/source_facts.py:90–111`의 completion_exclusion, `:219–230`의 completion Fact, `:329–381`의 select_state. 핵심 조건은 `:100`의 모든 OPERATIONS 허용과 `:342`의 문장 안 요청 op 존재 검사다.

```text
원문: 가람 정원 안내판 교체의 안내판 부착을 마쳤다.

정상 질문: 가람 정원 안내판 교체의 안내판 부착이 끝났는지 확인해 주세요.
정상 결과: supported, operation/work_operation = 부착

문제 질문: 가람 정원 안내판 교체가 끝났는지 확인해 주세요.
실제 결과: supported, operation/work_operation = 교체, state = done
기대: 교체 자체의 완료를 입증하지 못하므로 공개 보류
```

같은 업무명 아래의 세부 작업이라도 **부착과 교체는 다른 동작**이다. 원문이 명시적으로 완료했다고 말하는 목적어는 `안내판 부착`이며, 교체의 다른 단계나 상위 교체 작업 전체가 끝났다고 말하지 않는다. 이 문장만으로 교체 완료를 추론하면 PLAN의 같은 대상·작업·사건 연결과 부분 사실의 확대 금지를 위반한다. 부착 사실 자체를 미확정으로 바꿀 필요는 없으며, 부착 완료를 묻는 정상 질문의 지원은 유지해야 한다.

실제 공개 인용은 원문 전체이며, `target_expression=가람 정원 안내판`, `operation=교체`, `work_operation=교체`, `claim_scope.extent=unspecified`, `disposition=actual_performance`를 반환했다. 인용의 문자열/offset이 정확해도 교체 완료라는 출력 의미는 원문이 입증하지 않는다.

원인:

1. completion_exclusion은 `논의` 같은 목적어는 제외하지만 명시된 다른 동작이 OPERATIONS 목록에 있으면 허용한다. 이 허용은 부착 자체를 묻는 정상 질문에 필요할 수 있다.
2. 그러나 완료 Fact는 그 occurrence가 완료한 세부 동작을 독립 필드로 고정하지 않고, select_state는 요청 업무명에서 얻은 `op`가 문장 어딘가에 있으면 허용한다.
3. 같은 문장에는 상위 명칭의 `교체`도 있으므로 요청에 따라 동일 Fact의 operation을 `부착` 또는 `교체`로 채워 공개한다. 원문의 완료 동작과 질문의 요구 동작을 대조하는 연결이 빠져 있다.

보완 범위: 원문에서 완료 목적어/동작을 먼저 보존하고, 공개할 동작과 일치하는지 대조한다. 다른 세부 동작이 존재한다는 이유로 원문 사실을 전부 지우거나, 모든 동작을 금지해 정상 부착 지원을 없애서는 안 된다. 명시된 부착 완료는 그대로 보존하되 상위 교체 완료의 근거로 승격하지 않는다.

## 원경로 귀속

원문과 두 질문을 그대로 사용해 별도 프로세스에서 부모09와 stage15 source snapshot의 순수 explain 함수를 각각 호출했다.

| 코드 | 부착 완료 질문 | 교체 완료 질문 |
|---|---|---|
| 부모09 | supported | insufficient_evidence |
| stage15 | supported | supported — 오류 |
| stage19 정상 API | supported | supported — 오류 |

따라서 **stage15의 새 경로에서 발생해 stage19까지 남은 회귀**다. stage19가 이번에 처음 만든 오류라고 기록하지 않는다. 부모·stage15 원본은 읽기만 했으며 해당 폴더에서 검색 실행이나 파일 변경을 하지 않았다.

## 고정 소스와 실제 실행

현재·stage19 snapshot·held 선언 4개 해시는 일치했고 이번 실제 검색 실행 전후에도 같았다.

| 파일 | SHA256 |
|---|---|
| service/doc_service/request_roles.py | bb21af358b5bb71c3418b163c79838133951972744880528873e0d54c8c42ece |
| service/doc_service/source_facts.py | 76d24a4279d3fc2c211cbd2b53ad6ec811308290e963ea810ee3ecfadacb1cef |
| service/doc_service/verified_search.py | 949b5c5ff220d0e93c1d83e0f6099a82132c0de92283950a6c89f7b4c0656614 |
| tests/test_request_facts.py | c55b24e60ed89ea31af8584de0027d86d79aa15695feb8c9cefc3392226d632f |

실행 위치 `2026-11-19-01`에서 아래 명령을 각각 한 번 실행했다. 산출물은 배타적으로 저장됐다. 스크립트 exit 0은 기록 성공이며 서비스 승인과 다르다.

```powershell
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-service-preflight-02/recheck.py
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-service-preflight-02/attribute.py parent09
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 reports/spec-service-preflight-02/attribute.py stage15
```

`recheck-result.json`은 정상 API 19회의 원 요청·응답·explain·질문 계획을 보존한다. `parent09-suboperation.json`, `stage15-suboperation.json`은 귀속 대조다. 합성 ready 문서를 전용 DB에 넣어 생산 인덱스와 dispatcher를 사용했고 PDF ingest는 반복하지 않았다.

root는 이 검토 중 최종 search 1,193/1,193 및 service 61/61의 실행 기록을 보존했다고 알렸으며, 본 보고서는 그 결과를 별도 의미 승인으로 간주하지 않는다. 정식 3개 개발 검색은 아직 시작되지 않았고 이 차단 문제를 해결할 때까지 보류됐다. 소스 수정 뒤에는 다음 번호의 전체 시험과 같은 코드에 연결한 3개 정식 실행·독립 의미 판정이 필요하다. 해당 공식 기록의 새 bindings를 지금 승인하지 않는다.

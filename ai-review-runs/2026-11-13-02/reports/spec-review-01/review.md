# 초기 독립 명세 검토 — 통과 아님

**spec_passed: false.** 기존 시험 571/571은 통과했지만 독립 반례에서 아래 5개 명세 차단 항목을 확인했다. 코드 수정 전 최초 검토 결과이며 이후 수정으로 덮어쓰지 않는다.

## B1 · P1 · 명시 alias가 참고 대상인 문장도 해당 업무 완료로 연결한다

위치: `service/doc_service/evidence_links.py:85` (초기 코드).

NEW done/source_declared_alias, OLD observations=[]

다른 업무인 달빛 목록의 완료는 은하 표찰 완료 관찰로 사용하지 않는다.

원인: prefix 어디에나 선언 alias가 존재하면 연결하며, alias의 문법적 역할이나 다른 주어가 남는지 확인하지 않는다.

재현 자료: `probe-results.json: alias_reference_other_subject, alias_relative_modifier_other_subject`

## B2 · P1 · 쉼표로 열거된 두 주어 중 질문과 맞는 하나를 선행 주어로 선택한다

위치: `service/doc_service/evidence_links.py:120` (초기 코드).

NEW done/adjacent_quantified_subject, OLD observations=[]

두 병렬 대상 중 어느 대상의 부분인지 미정이므로 은하 단독 완료로 연결하지 않는다.

원인: 병렬 명사 방어가 와/과/및만 확인하여 쉼표 열거를 허용한다.

재현 자료: `probe-results.json: adjacent_parallel_comma`

## B3 · P1 · 가정·반사실 꼬리가 붙은 완료 보고를 done으로 확정한다

위치: `service/doc_service/search_scope.py:138` (초기 코드).

NEW done, OLD uncertain

가정/반사실 보고는 완료 확정 관찰이 아니므로 uncertain이며 fit unknown이어야 한다.

원인: 새 보고식은 보고했다까지의 접두사만 맞추고 뒤의 가정/부정 꼬리를 허용한다.

재현 자료: `probe-results.json: reported_hypothetical, reported_counterfactual`

## B4 · P2 · 문맥 연결 인용이 이전 상태를 포함해 현재 범위 참조 검사를 오염한다

위치: `service/doc_service/search_intent.py:188` (초기 코드).

하류12 part 관찰의 clause가 이전 whole20 문장부터 현재 완료한 뒤까지 이어져 HE096만 매치하고 scope mismatched가 된다. 상류8 관찰은 HE096/97/98을 모두 포함한다.

관찰 clause는 해당 상태의 실제 서술 구간을 보존하며 선행 주어의 출처는 source_links/context_quote 등 별도 필드로 나타낸다.

원인: source[adjacent.source_start:current.clause_end]를 관찰 인용으로 교체한다. 검사기는 같은 단일 인용을 원문 참조와 부분문자열 대조한다.

재현 자료: `followup-results.json: AB041 audit_new.used_evidence[1]`

## B5 · P1 · 명시 부분 이름이 두 수량 사이에 있으면 전체 수량 및 숫자 안전 검사를 잃는다

위치: `service/doc_service/completion_scope.py:118` (초기 코드).

part,quantity4,totalnull; 조건 fit supported. 열 칸 중 하류 여덟 권도 unit mismatch를 무시하고 supported.

명시 전체보다 부분 수가 크거나 같은 묶음의 단위가 다르면 nonempty expression + unspecified/all-null 및 fit unknown. 유효한 열 묶음 중 하류 세 묶음은 명시 total10을 보존한다.

원인: total_match가 첫/앞/뒤/나머지/남은만 허용하고 인식한 named part를 허용하지 않아 total 및 모순 검사가 건너뛰어진다.

재현 자료: `numeric-results.json`

## 요구사항 대조

| 항목 | 판단 |
| --- | --- |
| R1 직전 자료를 dev로 보존하고 원본을 변경하지 않는다 | passed_with_limit |
| R2 원문 명명과 명확한 가까운 주어만 연결한다 | failed |
| R3 완료 보고는 읽되 예정·가정·부정·불확실성을 완료 확정으로 바꾸지 않는다 | failed |
| R4 전체/부분/수량/단위/부분 이름을 보존하고 불가능한 수치 관계는 미해결로 둔다 | failed |
| R5 관찰 상태·범위·조건 판정을 분리하고 인용 참조를 검증할 수 있다 | failed |
| R6 기존 549개 시험의 기대값을 완화하지 않는다 | passed |
| R7 점수·시간·기본검색·본문/메타데이터 동작을 유지한다 | passed |
| R8 정답·업무 ID·주석을 검색 서비스에 전달하지 않는다 | passed |
| R9 새 입력을 코드 동결 후 열고 3방식 각1회 실행하며 실패와 원본을 보존한다 | implementation_controls_present_execution_pending |

## 검증 범위

기존 549개 시험은 기대값을 완화하지 않았다. fixture의 dev→scope-dev 경로 이동만 확인했다. 새 근거 시험 20개와 하네스 2개를 포함해 571개가 실제 통과했다. 서비스 변경은 completion_scope/evidence_links/search_intent/search_scope 네 파일이며 점수·시간·default 관련 보호 코드는 동일하다.

허용된 dev/scope-dev 파일 89개의 해시가 bootstrap 이전 원장과 일치한다. OLD holdout 본문과 NEW holdout 내용은 열지 않았다. 이번 검토가 실제 새 평가 실행 또는 원본 전체 사후 감사를 완료했다는 뜻은 아니다.

AB016은 기존 query-kind 오류다. 수량 추출은 OLD/NEW 모두 열여덟 장을 18로 읽는다. 새 수정 범위에 질문 성격 전체 재설계를 추가할 근거로 사용하지 않는다.

파일 해시·요구사항별 근거·실행 결과는 review.json, boundaries.json, search-tests/result.json에 있다. 초기 코드의 고정된 소스는 ../dev-01/code-snapshot이다.

**쓰기 중단.** 후속 수정 검토는 별도 폴더에서 기록해야 한다.

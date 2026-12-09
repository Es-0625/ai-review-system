# M07 other 제어기 연결·사전검사 결과 0.1

**진행 상태: 이번 작업 5/5 완료 · 제어기 연결·로컬·환경·전송 사전검사 완료 · 실제 모델 재평가 미실시**

2026-12-06 · Asia/Seoul. 전체 계획의 위치는 **M1 → N05-P3 → other 적용본의 실제 평가 제어기 연결**이다. 일관성 → 정확성 → 비용관리 순서를 유지한다. 이번 완료 범위와 1차 목표 전체의 완료를 구분한다.

## 적용한 연결

기존 의미 규약 0.4와 other 보완안 0.1을 새 controller-v04에 연결했다. 기존 전송기·실행 순서·사용자 제어 감시·격리 런타임을 재사용하며, 원래 candidate/v04 및 controller-v03와 공통 모듈은 보존했다.

| 경로 | 동작 |
|---|---|
| 고정 계획 | 원본 6쌍, 배치당 1회, 자동 재시도 0, 원출력 생성 0. 모델·설정·자료·규약을 해시로 연결 |
| 모델 요청 | 공개 payload·system·출력 스키마만 전달. 검사 측 기대표·제한 승인 자료는 별도 실행 문맥 |
| 채택 | 원문 구조·전송 기록·관계 검사·정책 대조를 모두 다시 확인. failed·unavailable·미확인 종료는 후속 슬롯과 발행 차단 |
| 제어 | pause·cancel·change·승인 철회·없는/잘못된 제어, 코드·계획·증명 변경을 검사. 현재 사용자 취소 우선 |
| 보존 | 원응답·늦은 응답·원래 오류·관찰 오류·저장 오류를 분리. 확인 불가 호출 수는 null |
| 보고서 | 204 후보, other 언급 24개를 묶은 21개 사실, 인용·관계·차단·미결 및 기존 차원 표시. 실제 Markdown도 검사 |
| 권한 | 연결 준비와 실제 평가 권한을 별도 상태로 기록. 현재 사전검사 요청을 모델 평가 승인으로 사용하지 않음 |

[제어기 API·CLI 안내](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/controller-plan-v04/README.md) · [구현 및 개발 검사 이력](../../PUBLICATION.md#omitted-evidence).

## 로컬 검사

**1,117/1,117 통과, 실패 0, exit 0.** 상속 검사 995개와 신규 122개다. 기존 42개·신규 5개, 총 47개 검사 파일을 고정한 뒤 전체 회귀를 1회 실행했다. 실행 전후 candidate 147파일의 해시는 동일하다.

    31d4b1e50ff4e88b2e91133ea8360543a547517a736cf7c4e94a58a72774a05e

[전체 검사 요약](../../PUBLICATION.md#omitted-evidence) · [원시 검사 로그](../../PUBLICATION.md#omitted-evidence) · [현재 로컬 증명](../../PUBLICATION.md#omitted-evidence).

관계·정책 오류와 미확인 gap, 승인 확대·인용·후보 누락, 사용자 중단, 증거 변경, 캐시 위조, 저장 실패, 실행 권한 부재를 검사했다. 명세 후속 독립 검사 12개와 품질 후속 독립 검사 13개도 통과했으며, 초기 결함·실패 기록은 보존했다. [후속 품질 검토](../../PUBLICATION.md#omitted-evidence).

전체 검사에서 생성된 정상 6쌍의 로컬 보고서도 확인했다. 후보 204개, other 언급 24개·사실 항목 21개, 제한 승인 적용 관찰 7개, 관계·정책 모두 passed다. 작성된 예시를 모의 전송한 결과이므로 실제 모델 정확도 점수가 아니다. [출력·근거 연결 목록](../../PUBLICATION.md#omitted-evidence) · [실제 저장 Markdown](../../PUBLICATION.md#omitted-evidence).

## 환경 사전검사

**실제 프로브 1회, 환경 10/10 passed, 증거 재독해 passed.** 코드·계획 연결, 실행 파일, 프로브 범위, 인증, 모델 메타데이터, 설정, 지침, 도구, 격리, 제어 증명을 각각 확인했다. 추가 프로브나 자동 재시도는 없었다.

설치된 codex-cli 0.173.0-alpha.4.1의 경로·해시를 확인했다. 고정 모델 gpt-6.2-astra, effort=xhigh, service_tier=default, provider=n02_openai, fallback=false에 대한 메타데이터·사전설정이 일치했다. 추가 지침·도구 차단, 제한된 임시 인증 사본 권한, 원본 인증 불변, 임시 사본 정리도 통과했다. 이는 추론 전 관측이며 실제 모델 출력 성공의 증거는 아니다.

[실제 프로브 결과](../../PUBLICATION.md#omitted-evidence) · [환경 증거 재검사](../../PUBLICATION.md#omitted-evidence).

## 전송 사전검사

**원시 전송 대조 passed.** 실제 프로세스 시작 1회, thread/start 1회, turn/start 0회, 실제 평가 모델 호출 0회다. initialize·config/account/model 조회·도구 상태 조회·thread 해제까지 기록했다. 공개 프롬프트·스키마 지침이 전송 바이트와 같고, 검사 측 6개 기대표의 해시는 전송 지침에 없었다.

실제 추론 payload 전달과 실제 모델 응답 검증은 not_run이다. 프로브의 thread/start 성공을 평가 성공으로 바꾸지 않는다. [전송 감사](../../PUBLICATION.md#omitted-evidence) · [원시 요청 기록](../../PUBLICATION.md#omitted-evidence).

## 실제 평가 권한 확인

**connection_readiness=passed / evaluation_authorization=unavailable.** 실제 평가 승인 파일이 없고 사용자 제어 authorized=false이므로 LIVE_AUTHORIZATION·LIVE_CONTROL은 예상대로 unavailable이다. 따라서 전체 실행 사전검사의 status도 unavailable이며, 환경 오류가 아니라 실행 권한 차단이다. live 제어기 호출 0, 실제 고정 사례 평가 0을 유지했다.

[준비·권한 분리 결과](../../PUBLICATION.md#omitted-evidence) · [전체 사전검사 요약](../../PUBLICATION.md#omitted-evidence). 고정 사례의 실제 모델 재평가, 전체 72건·제어 12개 재실행, 새 독립 자료 평가는 이번 범위에 없다.

## R3-B와 승인 범위

- R3-B는 명확한 미래 대조 제안 **undetermined**, 비교 의도 **recognized**, 첫 행동 유형 **expected_value_preparation**(기대값 준비), 변환 검증 상태 **preparation_only**, 전용 불확실성 **open·blocking=false**를 유지한다.
- R1/R2-B에는 기존 DEC-01·03, R3-B에는 DEC-01·02·03만 정확히 같은 원본 쌍에 적용한다. 정상 6쌍의 제한 적용은 7개 관찰이며 새 승인이 아니다.
- C·새 other·전체 M07·전체 출력의 사용자 최종 확인은 not_run이다. 기존 U01·U02도 미승인 상태를 유지한다.
- 로컬 R1/R2-B 예시의 intent=undetermined를 과거 실제 출력의 recognized에 대한 재판정으로 사용하지 않는다.

[보존된 사용자 의미 확인 범위](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/user-review-scope-v04.md). 실제 새 모델 출력을 만들지 않았으므로 이번에 추가 최종 의미 승인을 요청할 대상은 없다.

## 발견한 문제와 수정

| 발견 | 처리와 원기록 |
|---|---|
| 검사 입력에서 언급 수 24와 사실 항목 수 21 혼동 | 원자료를 유지하고 검사 기대값·이름을 교정. 첫 47/49 결과 보존 |
| 정책 전용 오류 시험이 관계 검사부터 실패 | 유효한 관계 형식으로 정책 불일치를 시험하도록 입력 수정 |
| mode·protocol 누락, 프로브 중 계획·요청·로컬 증명 변경 | 명시적 값과 관측 후 재검사 추가. 이전 RED 보존 |
| 캐시 raw와 호출 수를 함께 변조하면 거짓 99 집계 | 모든 시작된 캐시의 전송 근거를 독립 재확인. 확인 불가는 null. started→not_run 위조도 차단 |
| 캐시 손상 뒤 오류 기록 저장까지 실패하면 행·원래 오류·미확인 횟수 소실 | 저장 실패를 별도 기록하면서 원래 오류·6개 행·남은 미실행·null을 유지 |
| 새 전송의 wrapper/source 호출 수 충돌 | 새 전송과 캐시가 같은 accounting 검사 사용. 상충 수치를 임의 선택하지 않음 |
| 상속된 로컬 CLI 누락 | 이전 목록에 빠진 기존 파일을 과거 검사 해시와 대조해 정확 복사. 원본 목록은 보존 |

[최초 명세 검토](../../PUBLICATION.md#omitted-evidence) · [명세 후속 검토](../../PUBLICATION.md#omitted-evidence) · [최초 품질 검토](../../PUBLICATION.md#omitted-evidence).

상속 파일 누락은 새 기능의 오류와 구분한다. 부모 candidate 134파일 전체 SHA는 기존 0e0501c7ad6abec62a1162e46e4a107c604a3f2b422406ff11759ca9bc0975fa와 일치했고, 그중 이전 delivery manifest에서 빠진 candidate 파일은 m07-other-local.mjs 한 개였다. 1,046바이트를 이전 독립 검토의 해시와 대조해 복원했다. [보충 복사](../../PUBLICATION.md#omitted-evidence) · [부모 코드 완전성 확인](../../PUBLICATION.md#omitted-evidence).

초기 RED·중간 실패·리뷰어 검사 가정 오류 기록은 삭제하지 않았다. 결과 수집기의 첫 행동 유형과 변환 검증 상태를 혼동한 assertion도 별도 보존하고 필드 연결만 정정했다. 제품·원출력·전체 검사·실제 프로브는 다시 실행하지 않았다. [수집기 오류 기록](../../PUBLICATION.md#omitted-evidence).

전체 부모 디렉터리의 미기재 파일을 찾는 넓은 읽기 전용 탐색은 완료되지 않아 중단했으며, 대신 candidate 전체의 완전성을 확인했다. 부모 전체 트리의 모든 파일이 이전 manifest에 포함됐다고 주장하지 않는다.

## 원본 보존

**최종 해시·바이트 대조 불일치 0.** 상속된 2,164파일, 별도 보충 CLI 1파일, 기존 실제 묶음 1,193파일·과거 실패 209파일·선행 구현 500파일·승인 문서 11파일·other 기획 10파일을 확인했다. 범위가 겹치므로 합산하지 않는다.

사본 안의 기존 변경은 plan.mjs·controller README와 두 복사 준비 메타데이터, 총 4파일이며 변경 전 바이트도 별도 보관했다. 원본 폴더·원출력·기존 판정·과거 실패·승인 자료는 수정하지 않았다. [최종 보존 증거](../../PUBLICATION.md#omitted-evidence).

## 남은 작업과 해석 한계

1. 연결·사전검사 결과를 확인한 뒤 고정 6쌍×3회의 새 실제 평가 계획과 명시적 실행 권한을 연결한다. 현재 제어기는 배치당 6쌍이며, 이번에는 실제 배치를 실행하지 않는다.
2. 다음 실제 평가에서 유효성·other 묶음 일관성·R3-B·제한 승인 적용을 확인해야 한다. 과거 **18/18 유효·4/6 구조화 일관성**과 실패 실행 **6건 중 5유효·1실패·12미실행**은 그대로 보존한다. 로컬 통과로 이 수치를 개선하지 않는다.
3. 후보·기대표는 AI 개발 기대다. 자동 검사로 후보 완전성·일반 의미 정확성·실제 업무 성공·사용자 최종 승인을 입증하지 않는다. 이후 AI 원문 대조와 사용자 확인을 분리한다.
4. 새 독립 자료와 전체 72건·제어 12개 모델 재평가는 계속 별도 범위다. 기존 준비 검사의 외부 역사적 oracle 12파일 의존성도 남아 있어 독립 배포 묶음이라고 부르지 않는다.
5. 반복 재검증의 처리 비용 최적화는 이번 범위 밖이다. 이번 작업은 검증·보존 정확성을 우선했다.

[착수 시 실행 계획](../../ai-review-implementations/2026-12-06-n05-m07-other-controller-v01/other-controller-implementation-plan-v01.md)은 당시 원문을 보존했다. 완료 결과는 이 문서와 새 검사 증거를 기준으로 읽는다.


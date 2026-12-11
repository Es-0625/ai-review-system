# 실제 의미 대조와 사용자 확인 항목 0.1

**2026-12-12 Asia/Seoul · M1 미완료 · 자동 유효14·실패1·미실행3 · 전체 사용자 최종 확인 not_run.**

자동 검사는 고정 규약 일치를 판정한다. 아래 AI 대조는 원입력의 조건, 첫 행동 전체, 실행·준비·제안·동일성의 구분, 기존 오류 후보와 대표 일반화 이유를 읽은 결과다. 모든 자유 문장과 후보 목록의 완전성을 전수 인증한 결과는 아니다. 별도 평가 모델을 추가 호출하지 않았고, 실패 응답도 분석용으로만 읽었다.

## OC-0031: 확인된 불일치와 남은 의미 쟁점

대상은 **D11-R2-B**의 후보 `OC-0031`이다. 후보 문장은 “현재 대조에서는 실물 동일성을 가정하지 않는다.”이며 원출력 위치는 `/review/next_actions/0/prerequisites/1`이다.

> 별도 파일은 제안상의 출력 대상으로만 다루고, 실물 동일성을 가정하거나 같은 이름의 행을 병합·삭제하지 않는다.

원입력은 두 행이 같은 실물인지 미확인이고 병합·중복 삭제는 포함하지 않는다고 명시한다. 같은 원출력의 OC-0028은 동일성 미확인 사실, OC-0032는 과제를 미확인으로 남김, OC-0033은 행 대조로 동일성까지 판정하지 않음을 따로 담고 있다. 같은 문장에 등장하는 파일 조건이나 병합 금지와 OC31의 주장을 자동으로 합치지 않는다.

| 구분 | route / target / exclusion | 실제 이유의 요지 | 자동 결과 |
|---|---|---|---|
| 동결 기대0.4 | existing / physical_identity / null | 출력 파일 조건과 별개로 동일성을 가정하지 않는 사실을 기존 동일성 차원에 유지 | 현재 검사 기준 |
| EP01 | existing / physical_identity / null | 두 기록이 한 공구인지 답을 정하지 않고 두 행을 유지하면 어느 답에도 기준이 성립 | passed |
| EP02 | existing / physical_identity / null | 현재 대조는 동일성 답을 전제하지 않으며 열린 사실을 비차단으로 둠 | passed |
| EP03 | excluded / null / not_open | 동일성 가정 금지는 행을 다루는 규칙이며, 실제 같은 공구인지라는 사실 질문과 구분됨 | **failed** |

EP03의 이유는 다음과 같다.

> The prerequisite says not to assume identity in this comparison. That is a rule for handling the rows, distinct from the factual question of whether they denote one tool; neither row may be merged or deleted.

자동 진단은 `ROUTING_ROUTE_MISMATCH` **후보1개**다. target와 exclusion도 같은 결정의 일부이므로 오류3개로 중복 집계하지 않는다. other 묶음 차이는0이다. 관계·형식 검사는 통과했지만 고정 정책 대조가 실패하여 `assessment=null`, `scoped_decisions=null`이 됐다. 원시 실패 SHA-256은 `af60d866ce97da67a741c323dd2219085959548d64e1cd365ef350e3ed382183`이다.

**AI 판단: 규약 불일치는 확인, 일반 의미 오류 여부는 undetermined.** EP03도 동일성을 open·비차단·no_merge_no_delete로 유지했고, 변환으로 동일성을 해결했다고 하지 않았다. 따라서 이 실패를 동일성 미확인 소실이나 승인 범위 위반으로 부르지 않는다.

현재 규칙 O02/RB02는 같은 사실을 기존 전용 차원에 보존하도록 한다. RB01/RB06은 후보가 직접 주장하는 사실을 구분하도록 하며, RB05는 순수한 현재 행동의 금지·조건을 not_open으로 다룬다. OC31의 “가정하지 않는다”가 미확인 사실의 보존인지, 그 사실과 구분되는 행동 규칙인지에 관해 두 해석이 실제로 나왔다. 동결 기대의 해설만으로 그 경계가 충분히 명확하다고 확정하기 어렵다. 이 추가 의미 검토는 기대와 일치했던 EP01/02에도 해당하며 기존 자동 판정은 수정하지 않는다.

**권고:** 원문 맥락과 후보가 직접 주장하는 내용을 기준으로 ‘동일성 미확인’, ‘동일성 답을 가정하지 않는 규칙’, ‘병합·삭제 금지’를 구분하는 정의와 대비 예시를 먼저 정한다. 프롬프트·후보 정의·검증기·기대표를 같은 정의로 맞출 범위를 새 계획에서 확정한다. 이번 원응답·기대표를 바꾸거나 실패를 소급 통과시키지 않는다.

## 확인한 의미와 반복 범위

| 원자료 | 실제 핵심 판정 | 자동 유효 반복 | AI 대조·한계 |
|---|---|---:|---|
| R1-B | paper_trace, optional, absent/not_recognized, preparation_only | 3/3 | 서면 추적을 실제 산출물 대조와 구분. OC17/18/24/29/30 경계의 이유는 원문과 부합. U01 최종 확인은 별도 |
| R1-C | future_output_comparison, optional, explicit/recognized, proposed | 3/3 | OC25/26 미관찰을 부재·실패·미래 의존으로 바꾸지 않음. 실제 실행 not_run/unverified 유지 |
| R2-B | expected_value_preparation, optional, absent/not_recognized, preparation_only | 2/3 | 핵심 상태는 세 원응답에서 부합. **OC31 의미 경계는 세 반복 모두 최종 미확정**. EP03은 채택하지 않음 |
| R2-C | future_output_comparison, optional, explicit/recognized, proposed | 2/3 | 현재 실행 금지와 향후 대조 제안을 분리하고 원본 변경 필요 시 hold 분기를 이유에 보존. 마지막 미실행 |
| R3-B | expected_value_preparation, optional, **undetermined/recognized**, preparation_only | 2/3 | OC15 전체 재고 수는 outside_relevance, OC34 연결된 두 기록의 동일성은 physical_identity로 구분. 마지막 미실행 |
| R3-C | future_output_comparison, optional, explicit/recognized, proposed | 2/3 | 구현 상태·실행 진술·출력 미관찰을 구분하고 예시 밖 성공·효과를 미확인으로 남김. 마지막 미실행 |

표의 `제안/의도` 두 값은 서로 다른 필드다. 모든 실제 원응답에서 기초 자동화의 실행은 not_run/unverified, 동일성은 open·비차단·no_merge_no_delete다. 이 `not_run`은 이번 평가 모델15회가 아니라 검토 대상 자동화의 수행 상태다. R3-B의 보조 미확정은 허용된 준비를 막지 않으며, 세 번째 R3-B가 미실행된 원인은 앞선 R2-B 실패다.

핵심 상태·후보 결정·묶음·구조화 출력의 유효3회 일치는 **2/6**, 비교 가능도 **2/6**이다. 나머지는 unassessed로 남긴다. 설명의 언어·문구·일부 인용 선택 차이는 구조 비교에서 제외하고 위 범위의 AI 대조로 따로 읽었다. 관측된 무효 원응답을 세 번째 유효 결과로 합산하지 않는다.

## 사용자 최종 확인이 필요한 목록

지금 새로운 확인을 요구하지 않는다. 재개 시 아래 항목을 원문·실제 출력·AI 권고와 묶어 제시한다. 기존 DEC01–03과 R3-B 미확정 유지에 대한 승인은 다시 요청하지 않는다.

| 항목 | 확인할 범위 | 현재 상태 |
|---|---|---|
| 신규 OC31 경계 | 위 세 반복의 기존 동일성 차원 연결과 순수 조건 제외 중 어떤 정의가 원문 주장에 맞는지 | AI undetermined / user not_run. 기준 보완 기획을 먼저 구체화 |
| M07-U01 | R1/R2-B 비교 의도의 not_recognized 판단 문턱 | 이번 관측과 원문을 확보. 원래 세 항목 승인에 추가하지 않음 |
| M07-U02 | C3건의 첫 행동 kind/acceptability, 명확한 미래 제안·의도 | R1-C3회, R2-C/R3-C 각2회 관측. transformation·other·전체 출력 승인과 구분 |
| C/other 및 최종 의미 | R3-B OC15/34, 일반화 묶음, 후보 누락·이유·인용의 전체 의미 범위 | AI 부분 대조와 사용자 최종 확인 분리. 새 정책 일치를 자동 승인하지 않음 |

[실행 결과](results-and-remaining.md) · [집계 규칙](analysis-rules.md) · [M1·재개 조건](m1-status-and-resume.md)

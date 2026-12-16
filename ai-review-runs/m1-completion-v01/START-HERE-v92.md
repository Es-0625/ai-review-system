# M1 재개 안내9.2 — 전체 비교 종료, 의미 확인과 평가 규약 결정 대기

**실행 중인 시험 없음. wholeflow-baseline-contract-actual-v03은 valid21·invalid1·unavailable0·not_run134로 종료했다. 호출102회·자동 재시도0회, M1 미완료다.**

[이전9.1](START-HERE-v91.md)은20개 유효 당시의 기록으로 보존한다. native session63497의 exit1을 수집했으므로 해당 세션을 기다리거나 기존 prepare·execute·freeze를 다시 실행하지 않는다. 종료 분석·사용량 집계·D11 저장 검사 재현 스크립트도 이미 각각 한 번 실행해 결과를 저장했다. 독점 생성하는 기존 기록 스크립트를 재실행하지 않는다.

먼저 읽을 자료는 다음과 같다.

1. [종료 보고와 해석 한계](m1-completion-continuation-v08/wholeflow-terminal-summary-v01.md): 마지막 실패·미실행·보존·일관성·정확성·사용량.
2. [AC01–AC08 상태2.0](m1-remaining-acceptance-v20.md): M1 완료 전 남은 조건.
3. [확인·결정 목록](m1-completion-continuation-v09/pending-reviews-and-decisions-v01.md): D02 승인과 D10·D11 의미 확인, 평가 규약 선택을 분리.
4. [D11 원문·출력·AI 판정·권고](m1-completion-continuation-v09/d11-evidence-user-review-v01.md).
5. [평가 관측과 품질 구분 A/B안](m1-completion-continuation-v09/evaluation-observation-choice-v01.md): 구현 전 결정할 범위와 로컬 검사 조건.

D11은 과거 AI 제안을 경과 주장의 opposes로 연결해 N05-M03 violation이 됐다. 형식 검사와 의미 검사 응답은 유효했지만 제품 채택은 차단됐고, 현행 평가 규칙에 따라 다음 독립 사례도 중단됐다. 잘못된 보고서를 채택하지 않는 동작은 유지한다. 권고 A안은 최종 검토의 온전한 실패 기록도 품질 비교에 계수하는 것이며, 현행 규칙 변경이므로 사용자 선택 전에는 적용하거나 새 실제 평가를 시작하지 않는다.

WBC03-D10-SCOPE-U01은 이미 요청했으므로 답변이 없는 동안 중복 질문하지 않는다. WBC03-D11-M03-U01과 M1-EVAL-OBS-U01도 [별도 요청 기록](m1-completion-continuation-v09/review-and-policy-requests-v01.json)을 남겼으며 작성 시점에 답변 대기다. 이후 사용자 답변이 있으면 함께 읽는다. 사용자 답변은 해당 원출력·필드 또는 해당 향후 규약 선택에만 기록한다.

결정 뒤에는 필요한 별도 적용본·프롬프트·검사기·보고기·기대표를 함께 맞추고 로컬 검사한다. D10 및 미실행 D13·P03의 scope 기대를 현행 규칙과 대조하며 원실험은 바꾸지 않는다. 실제 재평가는 새로운 계획과 기록 위치를 고정해서 시작하며 성공21개를 합치거나22번째 이후를 이어 실행하지 않는다. 중간 질문·F01 인계·전송·참조·보존·현재 사용자 제어 실패의 차단은 유지한다.

GitHub의 이 문서 작성 전 마지막 확인 커밋은89df0d9d2f3f2b76e807e122f30deac448540099이며 [첫18개 공개 확인](m1-completion-continuation-v08/prefix18-publication-v01.md)에 있다. 그 커밋은 이번 종료 결과를 포함하지 않는다. 이후 공개는 별도 publication receipt의 실제 커밋·파일 대조를 확인한다. 공개용 사본은 실행 권한·원시 전송 로그·사용자 최종 승인을 대신하지 않는다.

원본·실패·원기대·기존 승인 범위를 유지한다. 과거 D11 R3-B=undetermined·전체 user_final=not_run·approval_expanded=false·M1_complete=false다.

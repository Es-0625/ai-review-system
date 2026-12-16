# D07-U04 적용과 평가 입력 보완의 로컬 결과 0.1

**진행: 정책 0.3 로컬66/66·드라이버0.4 로컬36/36과 독립 명세·품질 검토를 통과했다. 이 기록은 실제 평가 시작 전 기술 준비 결과다.**

이번 사용자 확인은 D07-R3-candidate의 미래 비교 세 필드만 not_applicable이라는 범위다. [지정 승인](../d07-u04-confirmation-v01/README.md)과 [사전 계획](plan.md)을 유지했다. 승인값을 모델 입력에 넣지 않고 검사 측에서 9개 위치×3회=27개를 대조하도록 연결했다.

| 적용본·근거 | 결과 | 별도 해석 |
|---|---|---|
| 정책0.2·드라이버0.3 | 로컬63/63·36/36 | 독립 명세 검토에서 내부 실행 경로의 식별 정보 노출을 발견해 그대로 실제 평가에 사용하지 않음 |
| 정책0.3 initial-red | 신규 회귀의 실패 근거 보존 | 구현 전 기대 동작의 필요를 확인한 로컬 실패 |
| 정책0.3 proof-001 | 64/66, 실패2 | strictParse가 바이트를 받는데 문자열을 전달해 정상 history도 그대로 남은 원인 |
| 정책0.3 proof-002 | 66/66, 정상 종료0 | 올바른 바이트 변환 한 줄로 수정. 원문·출처·내용 보존과 알려진 메타데이터 제외 검사 |
| 드라이버0.4 proof-001 | 36/36, 정상 종료0 | 성공 가상 경로27/27, U04 오류 가상 경로24/27. 양쪽 모두 예정된18슬롯 관측 완료 |

최종 두 증명은 실패·취소·건너뜀·TODO 0이다. 가상 경로의 일치는 실제 모델의 의미 판단 일관성을 입증하지 않는다. 실제 평가를 통과한 것으로 집계하지 않는다.

명세 재검토는 실제 여섯 준비 입력과 원본을 대조해 upstream 실행 descriptor/subject hashes·accepted_request 실행 ID 제외, 원문·source_id_map 계보·첫 행동·상태·이유·요청 조건·revision 보존을 확인했다. baseline history는 strict-valid BaselineTurn envelope에 한정해 지정 실행 메타데이터만 제외한다. 비정형 문장·다른 JSON·중복 키는 그대로 보존한다. 완전한 비교군 익명화는 주장하지 않는다.

정책의 의미 정의는 직전0.2에서 버전 표시만 바뀌었다. 이번 입력 보완이 D07-U04·S08·D07-U03·D11 R3-B의 의미 경계를 바꾼 것은 아니다. 상세 경위는 [입력 보완 기록](metadata-view-correction-v01.md)에 있다.

실패 당시 evaluator는 수정 전 즉시 보관한 사본이 아니다. 한 줄 변경을 역변환한 뒤 실패 proof에 기록된 SHA-256 `8a11ba341506058c72ec9b00de5ed04eda0156f49f5fe5ee3850afd6ba864509`와 바이트가 정확히 일치함을 확인해 별도 보관했다. `failure-snapshots/proof-001/snapshot-manifest.json`·`restoration-receipt.json`에 사후 복원 경위를 명시했다. 원래 실패 plan/stdout/stderr/summary는 수정하지 않았다.

독립 명세 검토에서 정책 owned30·의존52, 드라이버 owned15·의존106, 이전6,554개 파일 보존과 현재 증명 해시를 확인했다. 이런 파일 수는 중복되는 집합이므로 합산하지 않는다. 실행기의 정책 proof 참조는 통과한 정책 `local-checks/proof-002`에 고정하며 이전63/36 증명은 새 적용본에서 거부한다.

최종 handoff는 기준 폴더 `ai-review-implementations/m1-integration-v01/records/m1-v01` 아래에 있다.

- `d07-meaning-policy-v03/handoff.json`: `22cdb12b71f6dbafa722c7d4d448e1193b3f02d2a273bbfe063212372ba8b65f`
- `d07-meaning-driver-v04/handoff.json`: `770ec1ae323a7419cec7d12a0535e3cc8911233ce7c2c42a4d9764d114bd6603`
- 정책66 proof SHA: `da1b4043b1649027b04181515ecf4dcef9e93225c2b9c8a5e83bac2a673db2d0`
- 실행기36 proof SHA: `e81199bd2a79de52a6af4a695aea058803e3e5d95a21a5375de5085a75091c62`

별도 품질 검토는 현재 범위의 Critical·Important·Minor 지적 없이 실행 준비 가능으로 판단했다. 실제 저장 입력·원시 TAP·성공27/27과 U04 음성24/27, 소스·인계·증명 해시를 읽기 전용으로 확인했다. 실행 직전에는 요청을 재구성해 고정 바이트와 비교하고, collectRun에서는 저장 원시 응답·영수증 해시 및 원본 쌍의 의미·지정 필드 검증을 다시 확인한다. collect가 요청 생성기를 다시 호출한다고 표시하지 않는다.

새 환경·전송 사전검사 뒤 드라이버0.4의 새 `runs/actual18-001`에서 고정18회를 한 번 진행한다. 그 결과가 사전 기준을 충족하는지 실제 원출력과 대조한 뒤 전체156의 준비·실행으로 이어간다. 전체 연결의 로컬 준비는 고정 의미18과 병행할 수 있지만 전체156 실제 시작은 그 의미 결과의 채택과 별도 실행 조건 확인 이후다.

`D11 R3-B=undetermined`, 전체 `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`를 유지한다. 이는 기술 검사·AI 코드 검토 결과이며 새로운 사용자 최종 의미 승인이 아니다.

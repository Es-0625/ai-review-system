# 정책0.5 전체 개발 비교 연결 범위

**새 사용자 확인으로 과거 시험을 통과 처리하지 않는다. 별도 사후 한정 판정의 개발용 채택 검사가 통과한 뒤에만 전체 연결·실행으로 간다.**

## 그대로 유지하는 입력과 평가 범위

- 고정26종 D01–D18·P01–P04·X01–X04, 후보·기준선, 각3회,156대화의 기존 순서.
- P01–P04의 기존 입력 동등성 확인4쌍. 새 출력이나 새 사례 승인으로 확대하지 않음.
- R01 반복52묶음, R02 표현 관계24개, R03 조건 관계24개, 후보·기준선78쌍의 기존 보고 단위.
- 요청·답변 원장·F01·기준선 생성 지침·원본 보호·검사 실패/미검증 차단·제어·기록 방식.
- 기준선에도 같은 자료·원문 보호·근거 구분·확인 질문 기회 제공. 질문·실제 호출 수를 억지로 동일하게 만들지 않음.
- record_only, 자동재시도0. 무효·확인불가·참조 변경·사용자 중단 시 뒤 계획 위치는 미실행으로 남김.

## 새 버전 연결

정책0.4에서 검토된14개 제품 파일을 새 버전에 연결한다. 의미 평가 제공자·기준선 규약·기준선 대화·후보 대화·제어기·환경·보고기·N05 의미 검증/흐름의 import 및 명시 버전을 정책0.5로 맞춘다. 원문 생성용 지침·입력·구조·제어 알고리즘을 이번 작업으로 임의 변경하지 않는다.

| 기존 제품 위치 | 새 제품 위치 |
|---|---|
| wholeflow-n05-meaning-proposal-v03 | wholeflow-n05-meaning-proposal-v04 |
| wholeflow-baseline-meaning-proposal-v06 | wholeflow-baseline-meaning-proposal-v07 |
| wholeflow-baseline-workflow-proposal-v09 | wholeflow-baseline-workflow-proposal-v10 |
| wholeflow-conversation-proposal-v06 | wholeflow-conversation-proposal-v07 |
| wholeflow-controller-proposal-v12 | wholeflow-controller-proposal-v13 |
| wholeflow-environment-proposal-v10 | wholeflow-environment-proposal-v11 |
| wholeflow-report-proposal-v07 | wholeflow-report-proposal-v08 |
| wholeflow-n05-policy-runtime-proposal-v02 | wholeflow-n05-policy-runtime-proposal-v03 |

새 `prepare-policy05-wholeflow-v01.mjs`와 `execute-policy05-wholeflow-v01.mjs`는 같은 사후 한정 판정 채택 검사를 호출한다. 실행 직전에도 원실험·새 한정확인·정책·실행 및 전체 연결 근거가 바뀌지 않았는지 확인해야 한다. 확인 자료와 정답 기대표는 검사 측 자료이며 모델 요청에 전달하지 않는다.

실행 폴더는 새 `wholeflow-policy05-actual-v01`이다. 다른 실행 폴더를 재사용하거나 실패 뒤 같은 폴더를 지우지 않는다. 준비는156건 완료나 모델 실행이 아니고, 가상 의존성에서 시험한 execute 검사도 실제 대화 실행이 아니다.

## 기술 검사의 완료 조건

기존55개 통합·11개 의미 경계·3개 전송 연결·10개 실행 종료 시나리오를 새 버전에서 검사한다. 채택 API 변경에 필요한 경계도 구분하여 사전에 이름·수·순서를 고정한다. 각 최종 고정 suite는 한 번 수행하고 실패·수정이 생기면 원기록과 이유를 보존한다. 새 소스 사본은 검사 전에 만들고 원시TAP·실제 Node 종료·소스/의존성 해시로 검사 범위를 증명한다.

원래의 eight-role proof는 역할8개를 유지한다. 같은55개 검사를 여러 역할에 연결해 중복 통과 수로 합산하지 않는다. 변하지 않은 accounting12·dispatch10·factory6과 원래 formal09·F01/C13 근거는 원경로·해시·바이트가 그대로인지 재대조하며 새 실행으로 세지 않는다. 실제 도달하는 import·명시 자료 읽기·동적 F01 규칙을 포함해 실행 의존성을 추적한다. 검사 fixture·기대표·원시 로그를 모델 실행 자료에 섞지 않는다.

새 실행 종료 검사에는 보고서 생성 실패, 저장/반환 결과 불일치, 비어 있는 Markdown, 누락·중복·뒤바뀐156개 식별자, 유효성·호출 수·표시 범위 불일치가 성공을 막는 조건을 유지한다. 사용자 사후 확인은 이 검사들을 우회하지 않는다.

명세·품질 검토와 조정 세션의 증거 대조가 통과해야 실제 준비로 간다. 실제 실행에서는 환경·전송 사전검사 통과 뒤 모델을 호출한다. 사전검사 실패를 감추거나 다른 실행 경로를 조용히 바꾸지 않는다.

## 결과 판정

실제 계획 위치의 유효·무효·확인불가·미실행, 구조/전송 검사, AI 의미 대조, 사용자 한정 확인을 별도로 보고한다. 기준선의 중요한 수정 필요 항목은 위반 행 수와 같지 않으므로 원인을 묶어 대조한다. 표본 통과를 일반 정확성이나 실제 효용으로 확대하지 않는다.

D11 R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. M1 완료는 이후 분리 자료 및 AC01–AC08 최종 대조를 포함한 별도 판단이다.

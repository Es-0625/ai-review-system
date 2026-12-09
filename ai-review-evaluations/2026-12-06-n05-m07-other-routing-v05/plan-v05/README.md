# M07 other 라우팅 적용본 0.5

승인된 [보완안 0.2](../../../PUBLICATION.md#omitted-evidence)의 프롬프트·검증기·개발 기대표를 새 파일에 구현했다. 허용 범위는 작성한 시험 답안과 주입한 로컬 전송을 이용한 검사다. 실제 모델 평가·환경/전송 프로브·설치·새 사용자 대화는 수행하지 않는다.

| 연결 | 버전 |
|---|---|
| 판단 규약·의미 출력·로컬 기록·controller | 0.5 |
| other 정책·개발 기대표·도출 감사 자료 | 0.2 |
| 원문 기반 중립 catalog | 보존된 0.1 |
| 과거 한정 사용자 승인 | 원래 0.3 근거 그대로 |

공개 요청은 원입력·원출력·중립 catalog·공개 정책/프롬프트·출력 스키마만 포함한다. private 기대표, 감사 이유, ID별 정답, 승인 binding, 진단은 공개 전송에 들어가지 않는다.

원문과 catalog 204개의 ID·순서·문구·인용·해시는 그대로다. 새 기대표는 target 변경 1개와 route 변경 11개, 유지 192개다. other 24개 언급·21개 묶음은 그대로다. 각 private expected는 정책 해시와 closed artifact descriptor로 감사 자료에 연결되고, 감사 after는 기대표와, before는 보존된 이전 기대표와 대조된다. 감사 자료의 reviewed는 AI 자료 검토 표시이며 사용자 승인이나 자동 의미 증명이 아니다.

입력 예시 또는 기대값이 실제 결과가 아니라는 후보는 actual_execution, 선택한 준비 활동·기준의 역할은 transformation, 그 밖의 사실을 진술하지 않는 현재 허용 범위·자료·목적지·완료 조건은 not_open으로 구분한다. 제외한 후보도 보고서에서 원문·인용·이유를 계속 표시하며 조건은 유효하다. 전용 의미 차원과 독립 일반화·의존 사실을 흡수하지 않는다.

검사는 자산/버전/해시 → 구조/인용/ID/관계 → 고정 기대 벡터 순서로 진행한다. 의미 정확성과 사용자 최종 판단은 별도다. failed와 unavailable은 모두 채택·보고 준비·다음 슬롯을 막으며, 이미 확인한 failed를 후속 자료 부족으로 낮추지 않는다.

로컬 실행 위치는 이 묶음의 루트다. 아래 답안은 모델 응답이 아닌 새 작성 fixture다.

```powershell
node candidate/scripts/m07-routing-v05-local.mjs --source D11-R1-B --answer plan-v05/samples/D11-R1-B.meaning.json --directory records/routing-v05/manual-local
node candidate/scripts/m07-routing-v05-controller.mjs --inspect controller-plan-v05/local-simulation.example.json
node candidate/scripts/m07-routing-v05-controller.mjs --simulate controller-plan-v05/local-simulation.example.json
```

실행 전 준비 검사, 각 슬롯, raw 보존 뒤 재검사, 최종 전달/게시 검사에서 발생한 private 진단은 검증 JSON·controller 결과·실패 JSON/Markdown에 전달된다. 초기 자산 접근 실패도 저장된 검증 기록에 남긴다. 파일 읽기 실패는 unavailable, 해시·형식·기대 분류 불일치는 failed이며, 앞서 확인한 failed와 원래 오류·raw를 후속 unavailable로 지우지 않는다. 같은 진단의 전달 복사본은 하나로 합치되 서로 다른 진단은 유지한다.

각 출력 경로는 새로운 검사에 사용한다. 실패 raw·검증·진단 기록은 덮어쓰지 않으며 재시도·자동 수정은 없다. 고정 controller는 한 번의 로컬 simulation에서 6개 슬롯을 시도하되 첫 failed/unavailable에서 나머지를 not_run으로 남긴다. 실모델 호출 수는 0이고 모의 호출 수는 별도다.

전체 검사 실행은 기존 기록 runner를 사용한다. 이름을 지정한 파일이 없으면 시작 전에 차단한다. 전체 결과와 보존 검사는 루트의 최종 결과 문서에서 확인한다. 여기의 테스트 계획은 실행 성공 증거를 대신하지 않는다.

```powershell
node candidate/scripts/run-tests.mjs routing-v05-final
```

이 변경은 U01 의도 문턱, C의 U02 최종 의미, 전송 전 지연, 후보 자동 추출, 실제 모델 정확도·일관성을 해결했다고 주장하지 않는다. 과거 실제 평가 1·유효 0·실패 1·미실행 17과 R3-B 실제 실행 0은 그대로다.

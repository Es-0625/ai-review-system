# 준비 연결 독립 검토 기록 0.1

## 최초 적용본에서 확인한 누락

첫 적용본 `wholeflow-routing-boundary-preparation-v01`은 로컬 38/38개 검사가 통과했고, 299개 소스와 8개 역할의 검증 기록이 연결됐다. 독립 규약 검토에서는 별도의 경로 검사 누락 1건을 확인했다. 따라서 이 적용본의 로컬 통과를 전체 연결 완료로 채택하지 않았다.

`activation.mjs`의 `inspectExecutableCoordinates`는 준비 계획·소스·검증 근거·권한을 확인하지만, 실행 인수의 저장 폴더를 새 패키지의 고정 경로와 대조하지 않았다. 이후 실행기는 그 경로를 그대로 사용한다. 정상적인 향후 활성화 뒤 저장 폴더만 과거 시험 아래의 새 하위 폴더로 바뀌면, 기존 권한 검사를 유지하면서 그곳에 새 기록을 만들 수 있다. 기존 폴더 자체의 재개는 배타적 생성이 막으므로, 이미 있던 실행 폴더를 덮어쓰거나 재개했다고 판단하지 않는다.

이번 작업에서는 실제 활성화·모델 평가를 실행하지 않았고, 이 경로에 기록을 만드는 재현도 하지 않았다. 검토는 소스의 전달 경로와 검사 조건을 대조한 결과다. 최초 적용본의 54개 파일과 실패·통과 기록은 별도 보존 목록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/initial-preparation-preservation-v01.json`)에 고정했다.

## 보완 범위

별도 `wholeflow-routing-boundary-preparation-v02`에서 실행·환경·제어 파일 경로와 허용 루트·기본 검사 자료의 고정 경로를 검사한다. 올바른 경로 묶음 1개와 경로를 각각 바꾼 오류 7개를 오프라인 검사에 추가한다. 원래 구현·첫 적용본·실패 기록은 변경하지 않는다.

최종 재검토와 검증 결과는 아래에 기록한다. 이번 코드 검토는 에이전트의 실제 의미 정확성이나 사용자 최종 승인에 해당하지 않는다.

## 두 번째 적용본 규약 재검토

규약 검토자는 보완본을 다시 읽고 통과로 판단했다. 고정 경로 검사가 출처·권한 읽기 전에 호출되며, 정상 경로와 7개 변경 조건을 독립적인 읽기 전용 대조에서도 확인했다. 현재 299개 소스, 8개 역할의 검증 근거, 신규46개 검사와 비활성156건 준비 자료의 연결도 재확인했다.

담당 구현자의 보고와 별도로 주 작업자도 현재 파일을 읽어 46개 검사 결과·소스·준비 자료 연결 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/preparation-readback-v02.json`)을 재검증했다. 최초 준비본54개 파일은 추가·삭제·변경 없이 보존됐음을 별도 대조 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/initial-preparation-preservation-check-v01.json`)로 확인했다. 검토 과정의 별도 함수 대조를 신규 Node 검사46개 수에 더하지 않았다.

## 품질 검토에서 확인한 추가 누락

품질 검토에서는 보완본의 고정 실행 프로그램 선택 파일과 실제 사용할 `args.runtimeSelection` 사이의 직접 대조가 없음을 확인했다. 선택 파일의 지문만 확인하고 실행 인수의 실행 파일·버전·지문과 비교하지 않아, 정상적인 향후 활성화 이후 선택 인수만 바뀌면 다른 프로그램을 선택할 수 있었다. 하위 실행기의 검사는 전달된 선택값 자체와 실행 파일을 비교하므로 원래 고정 선택 파일과의 관계를 대신 확인하지 못한다.

이 때문에 경로 검사를 통과한46개 결과만으로 최종 준비 완료를 선언하지 않았다. 두 번째 적용본의 전체 파일은 보존 목록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/second-preparation-preservation-v01.json`)에 고정하고, 세 번째 별도 적용본에서 원래 선택 파일의 정확한 참조와 정규화한 선택값을 비교하도록 보완한다. 실제 실행 프로그램의 버전 확인·환경 검사·인증 조회는 하지 않으며 JSON 원문과 값을 대조하는 오프라인 검사로 확인한다.

품질 검토자는 당시299개 소스·8개 역할 증명·26종156일정을 읽기 전용으로 재확인했고,187개 JS 파일의 상대 import·Worker 참조692건이 소스 목록 안에 있음을 확인했다. 이 확인은46개 전체 검사의 새 실행이나 실제 활성화 통과가 아니다.

## 세 번째 적용본의 수정과 로컬 확인

`wholeflow-routing-boundary-preparation-v03`는 고정 소스 목록에서 원래 실행 프로그램 선택 파일의 참조를 찾고, 그 파일에서 읽은 실행 경로·버전·지문을 실제 선택값과 대조한다. 호출자가 넘긴 참조를 기대값으로 삼지 않는다. 실행 좌표에서는 권한을 읽기 전에 비교하며, 향후 활성화에서도 고정 원본만 검증 대상으로 전달하고 반환값을 저장 전에 다시 비교한다.

소스 JSON을 읽는 오프라인 검사만 추가했다. 보완 전37개 중28개 통과·9개 실패를 원출력과 수정 전 소스 사본으로 보존했고, 보완 후37개 및 준비 흐름18개가 통과했다. 주 작업자는 현재55개 결과·소스·준비 자료 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/preparation-readback-v03.json`)를 별도로 확인했다. 앞선 두 번째 적용본58개 파일도 추가·삭제·변경 없이 보존 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/second-preparation-preservation-check-v01.json`)했다. 실행 프로그램의 `--version` 호출, 인증·환경·모델 평가는 이번 검사에 포함하지 않았다.

## 최종 판정

세 번째 적용본에 대한 독립 AI 규약 검토와 코드 품질 재검토가 모두 준비 통합 범위에서 통과했다. 남은 Critical·Important·Minor 지적은 없었다. 두 검토자는 고정 선택값과 변경 조건의 거부 순서, 현재 소스·증명·비활성 준비 자료를 읽기 전용으로 확인했다. 저장된55개 검사 원본을 다시 검사한 것이며, 검토자가55개 전체를 새로 실행한 것은 아니다.

판정은 **준비 통합에 한정한 READY**다. 실제 활성화·실행 파일 버전 확인·현재 환경·전송·인증·모델 평가는 미실행이며, 의미 정확성·사용자 최종 승인·M1 완료로 확대하지 않는다. 검토 상태 기록 (local reference: `ai-review-runs/m1-completion-v01/m1-completion-continuation-v16/review-result-v01.json`)에 이 범위를 명시했다.

Public archive note: links to omitted private proof data and duplicate historical code are shown as local references. The local original remains unchanged; this copy is not execution authority.

# M07 판단 0.3 로컬 적용본

`candidate/v03`와 이 폴더는 기존 0.2 실행 경로와 별도다. 판단 기준은 `N05-M07-JUDGMENT-0.3`, 의미 출력은 `N05-M07-MEANING-0.3`이다. 실제 모델 호출, 환경·인증 관측, 설치, 외부 전송은 수행하지 않는다.

연결은 **실제 프롬프트·스키마 바이트 읽기 → 원문/보존 출력 해시 확인 → 작성된 가상 의미 답변 보존 → 기존 출력 구조 검사와 새 관계 검사 → 검사 증거 재확인 → 기록·보고서** 순서다. 문서나 검사기만 추가하고 사용 경로를 연결하지 않은 상태가 아니다. 다만 생성·의미 모델에 요청을 보내는 기존 live controller에는 연결하지 않았다.

## 실행

작업 위치는 이 적용본 루트다. Node.js 외의 설치는 필요 없다. 아래 명령은 미리 작성된 가상 답변을 읽는 로컬 검사이며 모델 평가가 아니다.

```powershell
Set-Location '<WORKSPACE>/ai-review-implementations/2026-12-04-n05-m07-judgment-v03'
node candidate/v03/cli.mjs --input reference/d11/D11-R3-B/input.json --output reference/d11/D11-R3-B/output.json --answer plan-v03/samples/D11-R3-B.meaning.json --directory records/v03-cli-demo
```

반환 JSON의 `status`가 `passed`인지 확인하고 `report_markdown.record_ref`를 읽는다. R3-B의 첫 준비 행동은 `aligned`, 비교 의도는 `recognized`, 명확한 미래 제안은 `undetermined`가 함께 남아야 한다. `user_final`과 `m07_user_final`은 `not_run`이다.

알려진 원문·출력 해시 쌍에는 현재 승인 근거가 자동 적용된다. 플래그 생략이나 `approvalBinding:null`로 이를 해제할 수 없다. `--apply-scoped-approval`는 명시적으로 같은 적용을 요청하는 선택 플래그이며 필수는 아니다. C·새 대상처럼 승인된 해시 쌍이 없으면 제한 승인 메타데이터는 `null`이다. 승인 바인딩을 명시적으로 전달했는데 대상·근거·결정 범위가 다르면 실패한다.

CLI는 `--input`, `--output`, `--answer`, `--directory`, `--apply-scoped-approval`만 받는다. `--live`를 포함한 다른 옵션은 거부한다. 출력 폴더는 이 적용본의 `records` 안에 있어야 한다. 실패 답변의 원바이트와 실패 이유를 보존하고 자동 재시도하지 않는다. 같은 출력 폴더에 다시 실행하면 새 번호의 기록을 추가한다. 기존 실패 기록을 대체하거나 성공으로 고치지 않는다.

## 호출 가능한 인터페이스

```javascript
import {runLocalV03, inspectHandoff} from './candidate/v03/workflow.mjs';
import {pathDescriptor} from './candidate/v03/contracts.mjs';

const result = runLocalV03({
  inputRef: pathDescriptor('reference/d11/D11-R3-B/input.json'),
  outputRef: pathDescriptor('reference/d11/D11-R3-B/output.json'),
  answerFile: 'plan-v03/samples/D11-R3-B.meaning.json',
  directory: 'records/my-v03-local-run',
});
const checked = inspectHandoff({
  requestRef: result.request,
  rawRef: result.raw_response,
  validationRef: result.validation,
});
```

`validateAssessment`는 별도의 구조·관계 진단 함수다. 실제 해시 자료를 다시 읽고 전달 객체와 비교하지만, 그 함수 하나의 `passed`는 완전한 출력 구조·보고서 인계나 승인 적용 완료를 뜻하지 않는다. 채택 가능한 로컬 결과는 `runLocalV03`와 독립 재검사인 `inspectHandoff`를 통과해야 한다. 두 경로 모두 현재 승인된 원문·출력 쌍의 제약을 강제한다. `validationEnabled:false`는 검사 불가 경계를 재현하며 정상 기록·보고서를 만들지 않는다.

저장 장애로 실패 기록까지 저장할 수 없으면 `runLocalV03`는 원래 `status`와 `errors`, 이미 저장된 raw/request/validation 참조를 유지해 반환한다. `failure`는 null이고 `failure_persistence_error`에 `status:unavailable`과 2차 저장 오류 문구가 남는다. 이 필드는 2차 오류가 없으면 null이다. 원래 잘못된 답변의 failed는 unavailable로 바꾸지 않으며 정상 기록·보고서를 발급하거나 저장을 재시도하지 않는다.

선언된 상태와 미확정 목록도 양방향으로 일치해야 한다. 예를 들어 필수 방법을 optional로 선언하면서 그 필수성에 `blocking:true` 미확정을 남기면 실패한다. 반대로 R3-B처럼 명확한 미래 제안이 undetermined이고 그 미확정이 비차단인 조합은 보존한다. 확정·비적용 상태에 남은 모순된 미확정 행을 자동으로 지우거나 무시하지 않는다.

## 검사와 자료

```powershell
node candidate/scripts/run-tests.mjs v03-targeted candidate/test/m07-v03.test.mjs
node candidate/scripts/run-tests.mjs v03-all
```

두 명령은 stdout·stderr·종료 코드·명령·코드 스냅샷·검사 수를 `records/test-runs`에 보존한다. 전체 명령에는 기존 692개와 새 검사가 모두 포함된다. 기존 환경 검사 하나는 오래된 Codex 실행 파일 경로의 ENOENT 때문에 기준 실행부터 실패했다. 이 문제는 `records/baseline-environment-diagnosis.json`에 분리되어 있으며 이 적용에서 경로·검사·runtime guard를 완화하지 않았다.

저장 실패 반환 보완 후 최신 결과는 새 검사 **92/92 통과**, 전체 **784개 중 783개 통과와 같은 기존 실패 1개**다. `records/implementation-local-verification-storage-fix.json`과 `records/v03-demo-storage-fix/000001-demo-results.json`에서 최신 연결을 확인할 수 있다. 이전 검사·verification·demo는 모두 역사 기록으로 보존했다. 소비되는 의미 프롬프트와 rubric은 다섯 미확정 차원의 양방향 조건을 검증기와 동일하게 명시한다.

- `prompts/`: 생성 안내, 검토 안내, 의미 비교 프롬프트, rubric, 닫힌 출력 스키마. 요청 기록은 실제 읽은 문구와 스키마 객체, 바이트 해시를 함께 보존한다.
- `oracles/D11.expected.json`: 필수 첫 방법을 강제하지 않는 새 개발 기대. 이것 자체가 사용자 승인은 아니다.
- `cases/D11.f01-fixture.json`: 원형 unknown·기존 파일 해시를 연결한 새 F01 fixture. 원문 input은 보존하고 N001의 해소 방법과 영향만 새 output에서 분리했다. 보존된 N05 출력에 이 새 F01을 재결합하지 않는다.
- `samples/`: 로컬 검사용으로 작성한 가상 형식·관계 연결용 의미 답변 6개. 실제 모델 재평가가 아니며 C의 해석도 사용자 승인되지 않았다.
- `regression-boundaries.json`: D03/04/05/06/07/08/09/12의 이전 개발 기대에 연결된 경계 설명. 검사는 이에 대응하는 작성된 가상 맥락을 사용한다. 원본 12개 사례의 새 의미 평가를 수행했다는 뜻이 아니다.

검사는 버전·해시·실제 인용 위치와 문구·선언된 항목 간 관계를 검증한다. 일반 자연어에서 무엇이 필수인지, 인용이 뜻을 지지하는지, 행동이 유용한지는 별도 의미 검토가 필요하다. 고정 B의 승인된 쟁점만 해시로 연결된 외부 승인 근거를 통해 강제한다. 원판정·36개 OLD/NEW 슬롯·기존 점수의 뜻은 바꾸지 않는다.

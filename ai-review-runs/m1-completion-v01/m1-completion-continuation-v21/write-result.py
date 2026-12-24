from pathlib import Path
import json
H=Path(__file__).resolve().parent
r=json.loads((H/'local-results-v01.json').read_text(encoding='utf-8'));v=json.loads((H/'verification-summary-v01.json').read_text(encoding='utf-8'))
assert v['status']=='passed' and r['accepted_test_executions']==30 and v['changed_original_sources']==0
notes={
 'red-profile-v01':'이전 스키마 거부와 시험 자료 키 오류를 함께 관측',
 'red-profile-v02':'자료 키를 바로잡은 뒤 이전 스키마의 새 버전 거부 재현',
 'green-profile-v01':'새 출력 스키마와 의미 대조 입력 연결',
 'red-fullflow-v01':'전체 접수 기록의 추가 수신·제어 근거 때문에 정상 접수 거부',
 'red-admission-v01':'추가 검사의 증거 폴더 생성 누락; 기능 실패와 구분',
 'red-admission-v02':'폴더 준비 수정 후 전체 접수 기록 거부를 좁혀 재현',
 'green-admission-fullflow-v01':'접수 8개 통과·정상 대화 6건 처리 후 Markdown 이스케이프 검사 표현 오류',
 'bindings-v01':'기준선 두 역할 지문·156건 계획·공유 단계 지침 보존',
 'controls-v01':'품질 실패의 독립 진행, 실패 연속 횟수, 중간 오류와 현재 제어 차단',
 'final-contract-report-v01':'저장된 정상 6건 재대조, 규약·접수·결합·보고서 변조 검사'
}
order=list(notes);checks={x['run']:x for x in r['checks']}
table='\n'.join(f"| {name} | {checks[name]['passed']}/{checks[name]['tests']} | {notes[name]} |" for name in order)
text=f'''# 전체 평가 제어기·N05 보고서 경로 연결 결과

**M1 미완료 · 이번 연결·로컬 검사 완료 · 최종 수용 검사 30/30 통과 · 실제 모델 재평가 0회**

[연결 규약](INTERFACE-v01.md) · [관측 결과](local-results-v01.json) · [원본·검사 보존 확인](verification-summary-v01.json)

## 완료한 작업

별도 `wholeflow-stage-evaluation-v01`에 F01 0.4·인계 0.2를 전체 평가 제어기와 N05 생성·의미 대조·제품 보고서·전체 비교 보고서 경로에 연결했다. 후보 경로는 새 스키마와 단계 정책을 사용한다. 기준선은 기존 제품 함수로 위임하며 생성·의미 프롬프트와 스키마 지문은 이전과 동일하다.

`requirement_stage`를 포함한 인계 과제 원형을 N05 입력, 의미 대조 자료, 제품 보고서에 보존한다. 같은 단계 지침을 생성과 의미 대조에 적용했다. 저장된 자료를 다시 읽는 관측·전체 보고서 검사도 새 입력을 재구성하도록 맞췄다.

개별 수신과 전체 실행의 접수 기록 형식 차이도 해결했다. 전체 실행이 추가한 수신 자료·현재 제어 기록을 단순히 무시하지 않고, 정확한 순서·대상·모드·통과 행까지 확인한다. 근거 누락·변조·다른 대상·중단된 제어·임의 통과 기록은 계속 거부한다.

## 실제 로컬 관측

| 검사 범위 | 관측 결과 | 해석의 한계 |
|---|---|---|
| 정상 전체 흐름 | 후보 3·기준선 3건 모두 유효, N05 제품 보고서와 전체 보고서 저장·재검사 | 합성 응답의 연결 검사이며 실제 모델 정확성 증거가 아님 |
| 최종 품질 실패 | 후보 위반 3·기준선 미확정 3건을 보존하며 독립 평가 진행, 제품 보고서 채택 차단 | 위반/미확정은 시험에서 지정한 값 |
| 실패 → 질문 보류 → 실패 | 관측 불가 3건 보존, 연속 실패 2회에서 남은 3건 보류 | 재호출·모델 변경·실제 용량 시험 없음 |
| 중간 오류·현재 제어 | 중간 의미 오류·N05 형식 오류·중단·취소·권한 철회·소스 변경 뒤 다음 대화 차단 | 실제 사용자 대화나 전송 시험 아님 |
| 사전 결합 | 이전 F01 프로필·다른 스키마·다른 N05 경로·승인 확대 차단 | 실제 실행 권한 발급 아님 |
| 저장 보고서 | 근거 누락·품질 상태 조작·M1 승인 확대 거부 | 의미 정확성은 별도 확인 대상 |

30개 수용 검사는 `controls-v01`의 12개와 `final-contract-report-v01`의 18개다. 뒤의 18개에는 앞서 생성된 정상 6건을 읽어 확인한 검사도 포함된다. 정상 대화를 성공할 때까지 재생성하지 않았다. 이 30개를 실제 모델 평가 30건으로 세지 않는다.

실제 제품 모듈·검사 Worker·전송 영수증·저장 원바이트를 사용하되 응답 전송만 로컬 합성 함수로 주입했다. 외부 모델 호출은 0회다. 호출 수를 알 수 없는 필드가 생기면 0으로 바꾸지 않으며, 내부 응답 함수의 호출 일지와 실패를 포함한 제어기 관측 수치도 구분해 저장했다.

## 실패를 포함한 검사 이력

| 실행 | 통과/전체 | 내용 |
|---|---:|---|
{table}

`green-admission-fullflow-v01`의 마지막 실패는 보고서에 없는 필드가 아니라 Markdown의 `requirement\\_stage`를 원문 문자열 `requirement_stage`로 찾은 검사 오류였다. 여섯 대화와 전체 보고서 검사는 이미 끝난 상태였다. 실패 기록을 그대로 두고 검사 표현을 수정한 별도 재대조에서 세 후보 보고서의 단계 정보와 사용자 미확인 상태를 확인했다. 제품 렌더 코드는 이 이유로 바꾸지 않았다.

각 실행의 명령·당시 소스·stdout·stderr·종료 코드·합성 원시 증거는 `local-checks/`에 보존했다. 준비·자료 키·폴더 생성·표시 검사 오류를 제품 의미 정확성의 실패나 성공으로 섞지 않는다. 새 검사의 통과가 이전 실패 기록을 대체하지 않는다.

## 보존과 M1 상태

작업 전에 고정한 기존 원본 {v['preserved_sources_checked']}개는 변경 0개다. 새 운영 의존 파일 {v['production_dependency_files_checked']}개의 지문과 {v['test_runs_preserved']}개 실행의 소스 사본을 확인했다. 수용 검사 당시 운영 소스와 현재 파일도 일치한다. 대규모 원시 기록 전체를 새로 전수 해시한 것은 아니며, 이전 원본·실패 기록을 수정하거나 삭제하지 않았다.

기존 실제 시험은 **25/156건 시도, 유효 24·무효 1·관측 불가 0·미실행 131** 그대로다. 이번 합성 검사와 보고서 재대조는 이 수치에 합산하지 않는다. D13의 한정 확인을 C03 충족 승인이나 다른 출력의 의미 승인으로 확대하지 않았다.

R3_B=undetermined · 전체 user_final=not_run · approval_expanded=false · M1_complete=false.

## 준비한 자료와 남은 작업

기존 26종 자료·각 후보/기준선 3회·156건 순서와 의미 기대를 그대로 둔 새 준비 계획을 저장했다. 새 스키마·소스·N05 경로만 연결했으며 `preparation_only=true`, `execution_authority=false`, 준비 기록의 `executable=false`다. 시간·비용 한도는 추가하지 않았다.

다음 권고는 **새 적용본에 맞는 실제 실행 좌표·권한·제어 파일과 사전검사 경로를 별도 실행 폴더에 연결하는 준비**다. 이어 환경·전송 사전검사 통과 후 명시된 범위의 실제 평가를 수행한다. 이번에는 실제 환경/전송 사전검사와 모델 평가를 하지 않았다. 닫힌 25/156건 시험의 재개나 실패 슬롯 재호출을 뜻하지 않는다.

실제 모델에서 남은 핵심 확인은 현재/후속 조건 분류, C03 연결, 생성·의미 대조 간 일관성, 잘못된 최종 보고서 차단과 독립 진행이다. 새 의미 확인이 필요하면 해당 원문·출력·필드만 사용자 검토 목록으로 제시한다. 로컬 통과를 의미 정확성이나 M1 전체 완료로 확대하지 않는다.
'''
start='''# M1 재개 안내 120

**M1 미완료 · 전체 제어기·N05 보고서 새 연결 로컬 완료 · 수용 검사 30/30 · 실제 재평가 0회**

- [이번 결과와 남은 작업](m1-completion-continuation-v21/RESULT.md)
- [새 연결 규약](m1-completion-continuation-v21/INTERFACE-v01.md)
- [실제 관측 수치](m1-completion-continuation-v21/local-results-v01.json)
- [원본·검증 보존 결과](m1-completion-continuation-v21/verification-summary-v01.json)
- [직전 재개 기록](START-HERE-v119.md)

새 후보 경로는 F01 0.4·인계 0.2부터 N05 생성·의미 대조·제품 보고서·전체 비교 보고서까지 연결했다. 기준선의 기존 코드·프롬프트·스키마와 156건의 자료·순서·의미 기대는 유지했다. 정상 합성 6건과 품질 실패 6건, 중간 오류·현재 제어·실패 연속 횟수·저장 보고서 검사를 수행했다. 준비/접수/표시 검사 실패와 원시 기록도 보존했다.

새 `prepared-plan.json`은 준비용이고 실제 실행 권한은 없다. 다음에는 이 적용본의 실제 실행 좌표·권한·현재 제어와 사전검사 경로를 별도 실행 폴더에 연결한다. 환경·전송 사전검사와 실제 모델 평가는 이번에 하지 않았다. 기존 닫힌 시험을 재개하거나 성공할 때까지 재호출하지 않는다.

기존 유효 24·무효 1·관측 불가 0·미실행 131 유지. R3_B=undetermined, 전체 user_final=not_run, approval_expanded=false, M1_complete=false. 한정 의미 확인을 다른 결과나 전체 완료 승인으로 확대하지 않는다.
'''
for path,value in [(H/'RESULT.md',text),(H.parent/'START-HERE-v120.md',start)]:
 with path.open('x',encoding='utf-8',newline='\n') as f:f.write(value)
print(json.dumps({'documents_written':2,'accepted_tests':30,'actual_model_calls':0}))

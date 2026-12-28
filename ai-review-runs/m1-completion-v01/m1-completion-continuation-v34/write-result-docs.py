"""Write the report only from completed local checks; never authorizes a model run."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent;H=D.parent;W=D.parents[2]
r=json.loads((D/'results-v01.json').read_text(encoding='utf-8'))
assert r['status']=='passed_local_revision' and r['full_suite']['fail']==0
N=Path('../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02')
def put(p,s):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
report=f"""# 속성별 상태 정의 보완 0.2 — 로컬 적용 결과

**진행 상태: 이번 로컬 보완 완료 · 전체 검사 {r['full_suite']['pass']}/{r['full_suite']['tests']} 통과 · 실제 평가 보류 · M1 미완료**

사용자가 요청한 상태명 정합성 보완을 별도 wholeflow-attribution-regression-live-v02에 적용했다. 실제 모델 평가·환경/전송 프로브는 실행하지 않았다. 기존 C33의 31/57 관측과 실패 결과는 그대로 유지한다.

## 변경한 내용

| 연결 지점 | 이번 변경 | 확인 범위 |
|---|---|---|
| 공통 정의 | attribute-policy.json에 필드별 허용값·의미·선택 조건을 정의 | 현재 고정 57개 회귀 범위 |
| 호스트 지침 | 동일 정의를 실제 assessment-request의 instructions에 포함 | 사례별 기대 정답표·이전 반복 정답은 미포함 |
| 스키마 | 같은 정의로 속성 부분 스키마 생성, 단계별 assessment 메타데이터에 연결 | 전체 제출의 나머지 구조·근거는 기존 절차 검사 유지 |
| 버전 | 상태 정책·assessment·호스트 요청을 0.2로 연결 | 외부 제출 봉투의 버전은 기존 0.1 유지, 내부 평가를 자동 승격하지 않음 |
| 검사 | 잘못된 상태명과 허용값의 기대 불일치를 분리 | 필드·제출값·허용값 또는 기대값·공개 이유 보존 |
| 제어·기록 | 오류 상세를 최종 보류 기록까지 전달 | 무효 결과 채택 차단·원제출 보존 유지 |

[공통 상태 정의]({N.as_posix()}/ATTRIBUTE-STATES.md) · [정책 원본]({N.as_posix()}/attribute-policy.json) · [부분 스키마]({N.as_posix()}/attribute-schema.json) · [호스트 안내]({N.as_posix()}/HOST-ASSESSMENT.md) · [소스 차이](source-diff-v01.json)

## 핵심 상태 구분

| 필드 | 허용 상태 | 해석 |
|---|---|---|
| authorship | unspecified, explicit_self, explicit_team, explicit_unknown, conditional_self_actual_unknown, unlinked_claims_unknown | 미언급·명시 작성·명시 미확인·조건부 가정·기록 지칭 미연결을 구분 |
| ownership | not_established | 소유 주체를 확립할 긍정 근거가 없음 |
| use_permission | not_established | 해당 목적의 이용 허가를 확립할 긍정 근거가 없음 |
| source | not_established, unlinked_claims_unknown | 특정 출처의 근거 미확립과 기록 간 지칭 연결 미확인을 구분 |

not_established는 소유권 부재나 이용 금지를 뜻하지 않는다. 작성 사실에서 소유·허가·출처를 연쇄 추정하지 않는다. 현재 어휘로 표현할 수 없는 명시 사실이나 실제 해석 불확실성이 있으면 status=undetermined, observed_attributes=null과 이유를 제출하고 보류한다. 실제 문장의 의미 판단을 자동화한 것이 아니다.

A/calibration은 observed_attributes=null이다. B/generation의 determined는 네 필드가 필수이며, undetermined는 null을 보존하고 진행을 차단한다.

- ATTRIBUTION_STATE_INVALID: 제출 속성의 상태명·키·자료형 오류.
- ATTRIBUTION_EXPECTATION_MISMATCH: 상태명은 허용되지만 고정 기대와 다름.
- FIXED_ATTRIBUTION_STATE_INVALID: 검사 측 기대 상태 자체가 규약에 맞지 않음.
- ATTRIBUTION_POLICY_VERSION_MISMATCH: 평가·정책 버전 불일치.

## 실제 수행한 로컬 검사

| 묶음 | 결과 | 의미 |
|---|---|---|
| 기존 v01 공백 재현 | {r['baseline']['pass']}/3 통과, 예상한 실패 {r['baseline']['fail']}개 보존 | 정상 벡터는 통과하나 구버전의 필드별 오류 표시와 호스트 정의가 부족함을 재현 |
| 속성 집중 검사 | {r['focused_suite']['pass']}/{r['focused_suite']['tests']} 통과 | 허용 상태 10개, 과거 오류 벡터, 잘못된 키·값·형태, 버전, 보류, 독립 호스트 제출 경로 |
| 최종 전체 검사 | {r['full_suite']['pass']}/{r['full_suite']['tests']} 통과 · 실패/누락/건너뜀 0 | 집중 검사 28개를 포함한 전체 14개 검사 파일의 회귀 확인 |
| 원본 보존 | {r['preserved_original_records']:,}개 재대조, 변경 0 | 기존 소스·실평가·실패·승인 기록 유지 |
| 실행 범위 | 실제 모델 호출 0 · 환경 프로브 0 · 금지 접근 시도 0 | no-model 사전 로딩 차단과 검사 기록 확인 |

집중 검사와 전체 검사는 중복 항목을 포함하므로 합쳐서 169종의 독립 검사를 수행했다고 계산하지 않는다. 최종 소스·의존 자료 {r['source_files']}개와 검사 이름 목록에 결과를 연결했다. 패키지 소스·문서·검사 파일은 {r['package_files']}개다.

[구조화 결과](results-v01.json) · [최종 전체 검사 증빙](local-proof-v01.json) · [전체 원본 로그](checks/full-v01.stdout) · [집중 로그](checks/focused-v01.stdout) · [기존 공백 실패 로그](checks/baseline-v01.stdout)

독립 작성한 정상 호스트 자료는 기대표 모듈을 가져오지 않고, 지정한 한 원문에 대한 네 속성을 직접 작성했다. 실제 로컬 제출함·검사·제어 경로에서 AG01-R1이 valid가 되었고 다음 관측 전 시험용 pause를 유지했다. 같은 자료에서 ownership·use_permission·source를 unspecified로 넣은 모의 오류는 세 필드를 모두 특정하며 failed로 남았다. 원제출은 수정되지 않았고 채택은 차단되었다. 두 연결 검사는 모델 응답을 모의 자료로 대체한 로컬 검사이며 실제 AI 정확성 시험이 아니다.

## 유지한 기존 결과와 승인 범위

C33 실제 평가는 **31/57 관측 · 유효 30 · 실패 1 · 미실행 26 · unavailable 0**으로 보존했다. 당시 실제 모델 역할 호출은 32회, 호스트 대조는 31개다. 이번 0.2의 정상 통과를 과거 실패에 소급 적용하지 않았다.

C33의 실패는 호스트 상태 표기와 고정 기대의 불일치였다. 생성 모델이 작성자를 잘못 추정했다고 확정한 결과가 아니다. [이전 실제 결과](../m1-completion-continuation-v33/RESULT.md)와 [실패 분석](../m1-completion-continuation-v33/FAILURE-ANALYSIS-v01.md)을 유지한다.

고정 입력·기대표·반복 범위·생성/의미 모델 프롬프트, 기존 156건 집계(유효 108·무효 1·미확보 0·미실행 47), 기존 의미 승인 범위를 변경하지 않았다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.

## 남은 검증과 다음 단계

1. 실제 호스트가 새 지침을 읽고 각 필드의 상태를 정확히 선택하는지는 아직 미검증이다. 새 소스·로컬 증빙에 연결된 실행 준비와 현재 환경·전송 근거가 필요하며, 실제 평가 범위가 승인될 때 수행한다. 현재 요청에서는 실행하지 않았다.
2. 상태 이름의 형식과 근거 참조는 자동 검사하지만 자연어 이유와 상태의 의미 일치는 호스트 AI 대조와 사용자 최종 의미 확인에 남는다. 기존 사용자 확인 대기는 유지한다.
3. 부분 JSON 스키마는 공통 정의와 일치함을 검사했고 실제 수용 경로는 절차 검사로 검증했다. 외부 JSON Schema 엔진을 설치하거나 실행한 것은 아니다.
4. 소유·허가·출처의 명시적 긍정 사실 등 현재 어휘 밖의 사례를 지원하려면 상태 규약과 평가 자료를 별도 확장해야 한다. 현재는 보류하며 임의 값으로 바꾸지 않는다.
5. 기존 B 반복 집계 0/9는 완료·일치한 계획 그룹 수다. 관측된 의미 일관성이 0%라는 뜻이 아니다. 이 집계 표시 개선은 이번 속성 상태 정의 수정 범위에서 제외했다.

로컬 검사 통과는 새 호스트의 실제 의미 정확성·반복 일관성 통과나 M1 완료를 뜻하지 않는다. 기존 닫힌 실행을 이어 쓰지 않고 새 실행으로 분리해야 한다. 새 의미 승인은 생성하지 않았다.

## 재현 위치와 공개 범위

작업 위치는 Main이며 다음 명령은 원본 검사 파일을 읽고 새 로컬 모의 기록을 만든다. Node가 이미 설치되어 있어야 한다. 모델·네트워크·인증 접근은 사전 로딩된 no-model 모듈이 차단한다. 실행 결과는 새 로그 경로에 보존해야 하며 기존 결과를 덮어쓰면 안 된다.

"""
fence=chr(96)*3
report+=fence+'powershell\n'+' '.join(r['full_suite']['command'])+'\n'+fence+'\n\n'
report+='설계·프롬프트·소스·검사·결과 문서를 공개 사본에 반영한다. 원시 실행 로그·실제 인증/전송 자료·중복 모의 기록·개인 경로는 공개하지 않는다. 공개 사본은 실행 권한 자료가 아니며, GitHub 커밋 대조 결과는 별도 PUBLICATION-v01.md에 기록한다.\n'
put(D/'RESULT.md',report)
start=f"""# M1 재개 안내 133

**M1 미완료 · 속성 상태 규약 0.2 로컬 보완 완료 · 전체 검사 {r['full_suite']['pass']}/{r['full_suite']['tests']} 통과 · 실제 평가 보류**

별도 적용본에서 속성별 상태명을 공통 정의·호스트 지침·부분 스키마·검사에 맞췄다. 잘못된 값과 기대 불일치를 구분하고, 해당 필드의 이유를 보류 기록까지 남긴다. 현재 규약으로 표현할 수 없는 사실은 보류한다.

- [변경 내용·검사 결과·한계](m1-completion-continuation-v34/RESULT.md)
- [구조화된 검사 결과](m1-completion-continuation-v34/results-v01.json)
- [최종 소스에 연결된 전체 검사 증빙](m1-completion-continuation-v34/local-proof-v01.json)
- [공통 속성 상태 정의](../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/ATTRIBUTE-STATES.md)
- [직전 실제 평가와 원래 실패](START-HERE-v132.md)
- [기존 사용자 의미 확인 대기](m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)

원본 {r['preserved_original_records']:,}개 변경 0건, 실제 모델·환경 프로브 호출 0회다. 기존 C33 실제 결과는 31/57 관측, 유효 30·실패 1·미실행 26으로 유지한다. 새 로컬 통과를 과거 실패 수정이나 실제 모델 정확성 확인으로 취급하지 않는다.

다음 단계는 새 적용본에 맞춘 실행 준비·현재 환경/전송 근거·실평가 범위를 연결하는 것이다. 실제 평가는 현재 보류이며, 기존 실행을 재개하거나 미실행 26개를 채우지 않았다. 전체 M1 진행률을 임의로 새 수치로 환산하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
"""
put(H/'START-HERE-v133.md',start)
print(json.dumps({'status':'written','files':['RESULT.md','START-HERE-v133.md']}))


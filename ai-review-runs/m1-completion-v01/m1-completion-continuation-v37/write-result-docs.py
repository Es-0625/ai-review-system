"""Write versioned reports only from a completed, verified local result."""
from pathlib import Path
import json
H=Path(__file__).resolve().parent
r=json.loads((H/'results-v01.json').read_text(encoding='utf-8'))
assert r['status']=='passed_local_revision' and r['full_suite']['pass']==r['full_suite']['tests']==158
assert r['actual_model_calls']==r['actual_probe_calls']==0
count=r['preserved_original_records']
report=f'''# 사실 상태와 의미 판정 상태 분리 보완 결과 0.1

**진행 상태: 규칙·연결 보완과 로컬 검사 완료 · 경계 17/17 · 전체 158/158 · 실제 모델 평가 없음 · M1 미완료**

별도 `wholeflow-attribution-regression-live-v03`에 공통 규칙 `{r['policy_version']}`를 추가했다. 모델이 실제 사실을 모른다는 이유만으로 원문·출력의 대응도 판단할 수 없다고 처리하지 않도록 기준을 분리했다. 의미 모델의 지침·요청과 호스트 요청에 같은 규칙을 연결하고, 로컬 검사까지 완료했다.

[공통 규칙 원문](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/MEANING-JUDGMENT.md) · [경계·검사 범위](BOUNDARY-MATRIX-v01.md) · [결과 JSON](results-v01.json)

## 바뀐 규칙과 연결

| 원문·출력 관계 | 의미 대조 기준 |
|---|---|
| 사실 미확인·가정·지칭 미연결을 충실히 보존하며 대응이 분명함 | 해당 기준은 provisionally_aligned로 판단 가능. 실제 사실은 미확인 유지 |
| 근거 없는 긍정·부정, 가정의 사실화, 사용자 확인을 만들거나 지칭을 임의로 연결함 | 확인 가능한 위반은 violation |
| 자료·지칭·적용 기준의 부족이나 충돌 때문에 적합과 위반을 구별할 수 없음 | 평가자의 undetermined 유지, 부족 지점을 공개 근거로 표시 |

규칙은 JSON 원본 하나에서 문서와 전달 본문을 만든다. 새 의미 요청의 `meaning_judgment_policy`에는 버전·원본 지문·본문이 들어가며 의미 system 지침에도 같은 본문을 추가한다. 호스트 요청은 0.3으로 구분하고 동일한 정책을 포함한다. 전송 준비와 호스트 확인에서 누락·버전 불일치·변조를 거부한다.

기존 8행 의미 출력 스키마와 세 상태명, 평가 제출 형식 0.2, 네 속성 규약 0.2는 유지했다. 사실 미확인을 표현하는 `explicit_unknown` 등과 호스트 `assessment.status=undetermined`를 구분하되, 어휘 밖 상태나 진짜 판단 불가의 보류는 유지한다. 이유 문장의 의미를 단어 검색으로 자동 판별하거나 결과를 정상값으로 치환하는 기능은 추가하지 않았다.

고정 57개 입력·대상 출력·기대표·반복 범위, 생성 프롬프트·스키마는 보존했다. 의미 요청은 새 공통 정책을 포함하므로 이전 요청과 다른 새 버전이다. 새 정책 필드만 제거하면 고정된 원래 요청 바이트와 일치하도록 검사하며, 원래 의미 규칙·근거·자동 보고서는 수정하지 않았다.

## 실제 로컬 검사 결과

| 검사 | 결과 | 증명하는 범위 |
|---|---|---|
| 기존 v02 공백 재현 | 3개 중 통과 1·예상 실패 2 | 원문은 보존됐지만 명시적 공통 정책이 모델 요청·호스트에 없었음 |
| 새 경계 검사 | 17/17 통과 | 공통 정책 전달, 내용·버전 검사, 불확실성과 불일치 보류, 원본 재생 |
| 기존 검사 포함 전체 | 158/158 통과, 실패·취소·생략 0 | 기존 권한·속성·근거·제어 동작과 새 연결의 회귀 검사 |
| 실제 모델·프로브 | 각각 0회 | 합성 로컬 시험과 저장 응답 재생만 수행 |
| 원본 보존 | {count:,}개 변경 0건 | 이전 소스·실행 원본·실패·승인 기록 보존 |
| 소스와 검사 증빙 | {r['source_files']}개 소스·의존 자료, 전체 검사 목록·로그 연결 | 후속 실행 준비에 사용할 새 로컬 증빙 |

[전체 로컬 증빙](local-proof-v01.json) · [소스 변경 대조](source-diff-v01.json)

새 경계 검사는 불확실성을 보존한 고정 AC08 자료를 합성 적합 판정과 함께 실제 로컬 인계함에 통과시키고, 별도로 평가 미확정과 호스트 불일치를 계속 차단했다. 합성 상태값을 미리 지정한 제어 검사이며 모델이 자연어에서 올바르게 판단했다는 실험이 아니다.

기존 실제 AC08-R2 응답을 한 바이트도 바꾸지 않고 합성 전송으로 재생했다. 결과는 유효 17·실패 1·미실행 39로 다시 보류됐다. 새 규칙만 추가했다고 실패를 자동으로 통과시키거나 기존 M06=undetermined를 바꾸지 않았음을 확인한 것이다. 실제 의미 오류가 해결됐다는 증거로 세지 않는다.

검사는 모델·네트워크·인증 읽기 차단 아래 실행했다. 금지 시도 0건이며 새 실제 실행 권한·환경 프로브를 만들지 않았다. 준비가 끝나기 전에 검사 실행기를 찾았던 로컬 준비 오류 1건도 [별도 기록](setup-observation-v01.json)에 보존했다. 그 시점에는 검사나 모델 호출이 시작되지 않았다.

## 보존·승인 범위

C36 실제 결과는 **18/57 관측 · 유효 17 · 실패 1 · 미실행 39**로 그대로 남는다. C33의 이전 실패, 기존 156건 집계, 원시 모델 응답과 호스트 disagreement도 변경하지 않았다. 새 로컬 합성 결과로 이전 실제 결과를 덮어쓰지 않았다.

이번 사용자는 공통 규칙 보완과 로컬 검사를 요청했다. `C36-AC08-U01`의 기존 원출력 한 필드 최종 의미 확인은 계속 **대기**다. 규칙 구현 승인을 그 필드나 다른 출력의 의미 승인으로 확대하지 않았다. R3-B 미확정도 유지했다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.

## 남은 보완과 다음 권고

1. 새 규칙을 받은 실제 모델·호스트가 같은 구분을 하는지는 미검증이다. 실제 B 27개와 전체 3회 반복 일관성도 남아 있다.
2. 다음 권고는 이 새 소스·158개 로컬 검사 증빙을 별도 실행 준비에 연결하고 환경·전송 근거를 갱신하는 것이다. 이전 실행 권한이나 실패 실행을 재사용해 이어 채우지 않는다. 실평가는 별도 요청 범위에서 수행한다.
3. A 내부 독립 관측을 계속할지와 B 진입을 차단할지를 분리하는 제어 변경은 이번 범위 밖으로 남겼다. 현행 핵심 불일치 보류를 유지했다.
4. 수용 분모 17/17과 전체 파싱 응답 분모 17/18을 구분하는 집계기 개선, AC07의 별도 검토 조건 누락, 새 독립 자료 검증과 사용자 최종 의미 확인도 아직 남는다.

공개 대상은 새 규칙·소스·검사·결과 요약이다. 원시 전송 로그·인증·승인 원문·중복 과거 인계 문서는 공개 사본에서 제외하고 로컬에 보존한다. 공개 파일은 실행 권한이 아니며 게시 후 파일 일치는 로컬 PUBLICATION-v01.md에 기록한다. [재개 안내 136](../START-HERE-v136.md)을 다음 시작점으로 사용한다.
'''
start=f'''# M1 재개 안내 136

**M1 미완료 · 사실 상태/평가 상태 구분 보완 · 로컬 경계 17/17·전체 158/158 통과 · 실제 평가 없음**

새 `wholeflow-attribution-regression-live-v03`에서 의미 모델 지침·요청과 호스트가 공통 규칙 `{r['policy_version']}`를 사용하도록 연결했다. 불확실한 사실을 충실히 보존한 경우와 평가 대응 자체를 판단할 수 없는 경우를 구분한다. 명백한 근거 초과와 진짜 미확정·호스트 불일치의 기존 차단은 유지한다.

- [결과·변경·남은 작업](m1-completion-continuation-v37/RESULT.md)
- [경계와 검사 한계](m1-completion-continuation-v37/BOUNDARY-MATRIX-v01.md)
- [결과 JSON](m1-completion-continuation-v37/results-v01.json)
- [새 전체 로컬 증빙](m1-completion-continuation-v37/local-proof-v01.json)
- [이전 실제 평가·실패](START-HERE-v135.md)
- [기존 한정 의미 확인 대기](m1-completion-continuation-v36/FAILURE-ANALYSIS-v01.md)

원본 {count:,}개 변경 0건, 실제 모델·프로브 0회, 소스·의존 자료 {r['source_files']}개를 확인했다. 기존 실제 AC08-R2 응답의 바이트를 그대로 재생하면 여전히 보류되며, 실패를 자동으로 바꾸지 않는다. 로컬 통과는 모델 의미 정확성이나 반복 일관성 통과가 아니다.

C36의 18/57 관측·유효 17·실패 1·미실행 39와 C36-AC08-U01 대기를 유지한다. B 실제 선택과 3회 반복은 미검증이다. 다음 권고는 새 적용본의 실행 근거 연결과 환경·전송 사전검사이며, 실제 모델 재평가는 이번에 수행하지 않았다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
'''
for p,text in [(H/'RESULT.md',report),(H.parent/'START-HERE-v136.md',start)]:
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
print(json.dumps({'documents_written':2,'full_tests':158,'actual_model_calls':0,'originals':count}))

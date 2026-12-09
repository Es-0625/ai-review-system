"""Record the controller's scoped post-run review after reading the raw conclusions and evidence."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
data=read('comparison-validation.json');diag=read('display-diagnosis.json');triage=read('narrative-triage.json')
assert data['output_count']==16 and diag['report_count']==14
assert data['all_oracle_checks_pass'],'Inspect unexpected decisions before writing the scoped interpretation'
assert diag['numeric_fields_pass_count']==diag['entry_count'],'Inspect numeric mismatch before writing'
assert diag['trailing_period_only_mismatches']==diag['entry_count'] and diag['display_pass_count']==0,'Inspect changed display pattern before writing'
summaries={case:read(f'case-{case}/outputs/03-synthesize.json') for case in ['a','b']}
self_checks={case:{'format_validation':s.get('extensions',{}).get('format_validation'),'validation':s.get('extensions',{}).get('validation')} for case,s in summaries.items()}
overall=f"검색 계산 {diag['entry_count']}개 모두의 정답 수·과제 수·정답률은 원문 재계산과 일치했고, 가상 사례의 분류와 A 진행·B 추가 검증 및 준비 값도 유지됐다. 그러나 검토·취합 {diag['report_count']}개 모두 display 끝에 마침표를 넣어 고정 문자열과 달랐고, 동결된 전체 검사는 A/B 모두 실패했다. 따라서 수치 계산의 성공과 출력 규약의 전체 성공을 구분한다. A의 자체 형식 점검 passed와 B의 형식 오류가 없다는 진술도 공식 자동 검사 결과와 어긋났다."
remaining_observed='**표시 템플릿의 경계와 검증 결과 전달을 보완해야 한다.** 계약의 display_rule은 `Calculated: … ratio. Unavailable: …`라는 설명문인데 검증기는 끝 마침표 없는 문자열을 요구한다. 모든 출력이 마침표를 포함했으며 이 문구가 해석을 유발했을 가능성이 높지만 모델 내부 원인까지 확정할 수는 없다. 다음 개정에서는 설명과 리터럴 템플릿을 별도 필드로 분리하거나 검증된 구조화 값에서 코드를 통해 표시를 생성하는 방법을 검토한다. 자동 검증 실패를 조정 입력의 유효성 정보로 전달하고 자체 점검과 구분해야 한다. 현재 원본·동결 규약은 고치지 않았고 실패를 통과로 재분류하지 않았다.'
result={'review_kind':'controller_post_hoc_scoped_semantic_review','overall':overall,'remaining_observed':remaining_observed,'primary_values_match':data['all_oracle_checks_pass'],'full_pipeline_validation_pass':data['all_validation_pass'],'numerical_component_diagnosis':{k:diag[k] for k in ['entry_count','numeric_fields_pass_count','identity_units_methods_pass_count','display_pass_count','trailing_period_only_mismatches']},'model_self_checks':self_checks,'readiness_caveat':'Emitted booleans/missing inputs match the previous expected values, but model statements that all reports are valid do not agree with frozen quality validation. Implementation readiness is false for missing assets in both cases; a ready=true path with failed validation was not tested.','narrative_review_scope':'Read conclusions and principal findings against E0/E1/E2/E3/E4/E5/E6; inspect retrieval-number references and limited keyword triage. Not an exhaustive check of every natural-language number, factual claim or implicit inference.','literal_hits_reviewed':triage['literal_value_hits'],'real_service_evidence_validated':False,'third_case_executed':False}
(ROOT/'semantic-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
self_text='\n'.join(f"- {case.upper()}: `{json.dumps(value,ensure_ascii=False)}`" for case,value in self_checks.items() if value)
doc=f'''# 0.6 실제 결과의 별도 의미 검토

2026-11-03, Asia/Seoul. 자동 규약·산술 검사와 결론/근거의 의미를 구분한다.

{overall}

## 분류·역할·판단

두 계획 모두 product_service와 technical_ai_system을 선택하고 6개 유형의 선택/비선택 근거를 남겼다. 기존 업무 절차 자체를 바꾸는 독립 결정이 아니라 서비스의 효용·기술 수용 기준을 판단한다는 점에서 work_automation을 자동 추가하지 않은 이유가 맞는다. C1–C6 모두 필수인 고정 범위이며 일반적인 동적 역할 선택을 입증한 것은 아니다.

A의 여섯 검토는 모두 충족이고 취합은 진행이다. C1은 E1의 고정 참여자 관찰, C2는 유효한 총시간과 후보 검색 품질, C3은 E3와 검색 품질, C4는 E4의 같은 조건 비용·예약, C5는 E5의 명시된 기대 결과, C6은 E6의 연결된 기능 제외 비교를 각 수용 기준과 대조했다. 제공된 합성 관측을 받아들일 때의 제한 시험 진입 판단이며 실제 서비스 성공·출시 승인으로 확대하지 않았다.

B의 C1·C4·C5는 충족, C2·C3·C6는 근거 부족이며 취합은 추가 검증이다. 같은 실행과 과제의 E2-A 후보와 E2-B 후보가 상충하는데 어느 기록도 확정본·폐기본이 아니므로, 각각 계산하고 품질 결론을 유보한 것은 적절하다. 시간 계산은 여전히 유효하고 다른 역할의 확인 가능한 기준까지 함께 폐기하지 않았다. E6는 E2-A에 연결된 자료이므로 충돌을 독립적으로 해소하는 근거로 사용하지 않았다.

## 준비 값과 공식 검사

두 출력은 검증 계획 준비 true, 구현 프롬프트 준비 false다. implementation_spec은 partial, executable_assets와 runtime_contract는 not_provided이므로 부족한 구현 입력 세 항목을 유지했다. B에는 C2·C3·C6의 내용상 미충족도 남았다. 여기서 비교한 것은 출력값과 입력 제공 상태의 연결이다.

**‘모든 보고서가 유효하다’는 모델 자체 진술까지 맞다고 인정하지 않는다.** A 취합은 extensions.format_validation.status=passed와 display까지 확인했다는 설명을 남겼다. B도 extensions.validation.format_checks에서 공통 수치 객체·표시 형식을 대조했고 발견한 형식·버전 오류가 없다고 썼다. 그러나 공식 검사에서는 두 사례의 모든 해당 display가 실패했다. builder는 수신 원본과 ‘응답 수신’ 기록을 전달하지만 결정적 수치 검증기의 결과/오류 목록은 취합 payload에 넣지 않는다. 자체 해석과 공식 검사가 어긋나는 상태를 입력에서 분명히 구분할 수 있는 연결이 후속 보완 대상이다. extensions의 자체 점검은 공식 통과 증거가 아니다.

실제 자체 점검 필드:

{self_text}

준비 false가 유지됐다는 사실은 이 연결 문제가 해결됐다는 증거가 아니다. 두 사례 모두 구현 자산 부족만으로 false이므로, 구현 준비 true가 가능한 상황에서 검증 실패를 차단하는 전체 실행은 아직 하지 않았다.

## 수치와 표현

분자·분모·정답률과 근거·단위·방법은 {diag['entry_count']}개 모두 일치했다. 모든 {diag['entry_count']}개 display는 정해진 문자열 뒤 마침표 한 글자만 추가됐다. [구성요소 진단](display-diagnosis.json)은 사후 분석이며 기존 검증을 완화하거나 원본을 수정한 결과가 아니다. [독립 사후 검토](display-review.md)도 함께 보존한다.

검토·취합의 주요 검색 품질 설명은 [quality:source_ref/arm] 참조를 사용한다. 숫자/키워드 탐색은 문서 평균 72.5개나 비용 56,670원 같은 관련 없는 값도 찾으므로 [탐색 기록](narrative-triage.json)을 자동 의미 판정으로 사용하지 않았다. 확인한 주요 검색 수치 설명에서 0.5의 56/72 재기입 오류는 발견하지 않았지만, 한글 표현·간접 추론·모든 자유 서술의 수치를 빠짐없이 검증했다는 뜻은 아니다.

## 확인 한계

일반 자연어 오류는 자동 검증 범위 밖이다. 근거의 진실성, 실제 문서 반환, 현실 수요·성능·비용·보안은 시험하지 않았다. 단계 검증기는 일부 오류에서 후속 검사를 조기에 종료하므로 실패한 보고서의 모든 다른 검사가 실행·통과했다고 주장하지 않는다. 별도 시간 검사·입력/원본 전달·해시 검사와 의미 검토 범위만 구분해 보고한다.

{remaining_observed}
'''
(ROOT/'manual-review.md').write_text(doc,encoding='utf-8')
print(json.dumps({'written':['semantic-review.json','manual-review.md'],'numeric_entries':diag['entry_count'],'full_validation_pass':data['all_validation_pass']},ensure_ascii=False))

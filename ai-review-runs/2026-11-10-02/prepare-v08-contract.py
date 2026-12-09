from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
assert not (ROOT/'frozen-input-ledger.json').exists()
p=ROOT/'protocol-v08.json';v=json.loads(p.read_text(encoding='utf-8-sig'))
v['inheritance']='0.4 선택 이유·시간, 0.5 분류·준비, 0.6 검색 수치, 0.7 정확한 표시·실제 검증 전달을 유지한다. 0.8은 C4 직접 조건과 품질 의존성을 분리한다. 현재 출력 스키마는 0.5다. 과거 원본은 변환하지 않는다.'
v['c4_policy']={
 'criterion_id':'C4','status_scope':'direct_conditions','criteria_source_ref':'E0','operations_source_ref':'E4',
 'expected_build_id':'P1','expected_conditions_ref':'E0','currency':'KRW (가상 값)','expected_period':'합성 시나리오의 1개월',
 'participant_ids_path':['C2','time_metric','participant_ids'],
 'direct_conditions':[
  {'condition_id':'monthly_full_cost','aggregation':'max_user_sum','fields':['processing_krw','retry_krw','storage_krw','query_krw','support_labor_krw','shared_allocation_krw'],'threshold_path':['C4','max_full_cost_per_user_month_krw'],'operator':'<=','unit':'KRW/user/month'},
  {'condition_id':'initial_cost','aggregation':'initial_sum','fields':['setup_labor_krw','evaluation_setup_krw'],'total_field':'total_krw','threshold_path':['C4','max_initial_cost_krw'],'operator':'<=','unit':'KRW'},
  {'condition_id':'support_time','aggregation':'cohort_sum','field':'support_minutes','threshold_path':['C4','max_support_minutes_per_month_for_cohort'],'operator':'<=','unit':'minutes/cohort/month'},
  {'condition_id':'paid_reservations','aggregation':'count_exact_price','field':'paid_reservation_krw','price_path':['C4','offered_monthly_price_krw'],'threshold_path':['C4','minimum_paid_reservations'],'operator':'>=','unit':'users','meaning':'Count recorded reservations at the offered positive price; this is not actual payment or proof of delivered quality.'}
 ],
 'dependencies':[{'dependency_id':'C4-D1','criterion_id':'C3','aspect':'candidate_retrieval_quality','effect':'decision_only','source_refs':['E0','E4','E2-A','E2-B'],'required_correct_path':['C3','minimum_correct_queries'],'required_total_path':['C3','total_queries'],'meaning':'E4 reservations refer to E0 quality. Judge this retrieval aspect from candidate evidence, not the entire C3 criterion or another reviewer.'}],
 'status_precedence':['문제 확인','근거 부족','충족'],
 'application_mapping':{'문제 확인':'blocked','근거 부족':'unresolved','충족':'supported'},
 'invalid_input':'Affected checks become 근거 부족 for absent/ambiguous sources, incomplete/duplicate cohort, unsupported scope/currency, invalid/nonfinite/negative inputs or initial total disagreement. The three row-based monthly checks require E4.period to equal expected_period; initial cost and quality dependency are independently evaluated. Never replace a missing value with zero.',
 'dependency_rule':'Use calculateQuality candidate entries. Missing/invalid candidate or identity, different identities/task sets, total mismatch or unresolved candidate conflict => 근거 부족; otherwise all meet the C3 threshold => 충족, confirmed shortfall => 문제 확인. A required source remains required; absent optional sources are omitted. Operations scope must match E0/P1.',
 'review_rule':'Only the C4 review carries c4_assessment; criterion_status equals direct_status. Dependency does not change direct_status.',
 'summary_rule':'Carry the valid C4 assessment unchanged; when the validation report supplies no valid C4 result use null. Only parseable JSON object originals enter validation-report handoff. A missing, unparseable or non-object original file stops before synthesis input generation. Unsupported application forbids 진행 and implementation ready=true. Existing blocking_criteria is based on coverage criterion_status, never add C4 for dependency alone.',
 'limits':'Only these C4 conditions and this declared quality aspect are supported. Identity checks cover completeness, between-record agreement and build_id; other single-record identity values are not independently bound to E0 reality. No generic financial, dependency-graph, missing-file recovery or natural-language validator.'
}
statuses={'type':'string','enum':['충족','문제 확인','근거 부족']}
def obj(props):return {'type':'object','properties':props,'required':list(props),'additionalProperties':False}
check=obj({'condition_id':{'type':'string','enum':[x['condition_id'] for x in v['c4_policy']['direct_conditions']]},'status':statuses})
dependency=obj({'dependency_id':{'const':'C4-D1'},'criterion_id':{'const':'C3'},'aspect':{'const':'candidate_retrieval_quality'},'status':statuses,'effect':{'const':'decision_only'}})
v['$defs']['c4_assessment']=obj({'status_scope':{'const':'direct_conditions'},'direct_checks':{'type':'array','minItems':4,'maxItems':4,'items':check},'direct_status':statuses,'dependencies':{'type':'array','maxItems':1,'items':dependency},'application_status':{'type':'string','enum':['supported','blocked','unresolved']}})
v['output_schemas']['review']['properties']['c4_assessment']={'$ref':'#/$defs/c4_assessment'}
s=v['output_schemas']['synthesize'];s['properties']['c4_assessment']={'anyOf':[{'type':'null'},{'$ref':'#/$defs/c4_assessment'}]}
if 'c4_assessment' not in s['required']:s['required'].append('c4_assessment')
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('0.8 / schema 0.5 C4 contract prepared')

from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
p=ROOT/'protocol-v07.json';v=json.loads(p.read_text(encoding='utf-8-sig'))
assert not (ROOT/'frozen-input-ledger.json').exists()
v['inheritance']='0.4 선택 이유·시간, 0.5 분류·준비, 0.6 검색 수치·충돌 규칙을 유지한다. 0.7은 정확한 표시 템플릿과 취합의 검증 보고서 확인을 추가한다. 현재 출력 schema_version은 0.4다. 과거 원본은 변환하지 않는다.'
q=v['quality_metric']
q.pop('display_rule',None)
q['display_templates']={'calculated':'{source_ref}/{arm}: {numerator}/{denominator} tasks; rate={rate_fixed} ratio','not_calculable':'{source_ref}/{arm}: not_calculable ({reason_code})'}
q['display_format']={'rate_fixed':'numerator / denominator rounded with toFixed(display_decimals), including trailing zeros','literal_boundary':'Only the characters inside each JSON string are the template. JSON quotation marks are not output characters.','suffix_policy':'No final period, leading/trailing whitespace or newline. Do not add sentence punctuation.','substitution':'Replace the named placeholders only. All other characters including spaces are exact.'}
v['validation_handoff']={'report_schema_version':'1.0','validator_revision':'0.7','scope':'plan_and_reviews','receipt_source':'review_validation','summary_status':'not_yet_validated','report_hash_method':'sha256 over UTF-8 canonical JSON (object keys sorted recursively; array order preserved)','authority':'Runner-generated deterministic results, not model self-assessment. Verify report content against fresh checks and source file hashes.','invalid_coverage':'For invalid reviews: execution_state=형식 오류, result_ref=null, review_status=null, criterion_status=미검토. Keep raw reports unchanged. Do not adopt invalid result_refs as decision evidence.','failure_policy':'A failed or unavailable report cannot support 진행 or implementation ready=true. Missing/invalid required reviews mean review_completion=부분. Receipt status is about plan/reviews only.','self_check_policy':'validation_receipt is the sole structured authority for automatic checks. extensions.validation and extensions.format_validation are forbidden; do not claim this new summary has already passed.','limits':'Source truth, arbitrary prose and every semantic claim remain outside deterministic checking.'}
props={'source':{'const':'review_validation'},'scope':{'const':'plan_and_reviews'},'report_sha256':{'type':['string','null']},'status':{'type':'string','enum':['passed','failed','unavailable']},'valid_result_refs':{'type':'array','items':{'type':'string'}},'invalid_result_refs':{'type':'array','items':{'type':'string'}},'errors':{'type':'array','items':{'type':'string'}},'summary_status':{'const':'not_yet_validated'}}
v['$defs']['validation_receipt']={'type':'object','properties':props,'required':list(props),'additionalProperties':False}
s=v['output_schemas']['synthesize'];s['properties']['validation_receipt']={'$ref':'#/$defs/validation_receipt'}
if 'validation_receipt' not in s['required']:s['required'].append('validation_receipt')
p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Prepared 0.7 / schema 0.4 contract; historical definitions remain unchanged.')

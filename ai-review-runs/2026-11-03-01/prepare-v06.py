"""Create the new revision without changing prior evidence or experimental outputs."""
from pathlib import Path
import copy, hashlib, json
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'2026-11-02-06'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if (ROOT/'frozen-input-ledger.json').exists(): raise SystemExit('Frozen; preparation is forbidden')
if not (ROOT/'prior-run-ledger.json').exists():
 files=[p for d in ROOT.parent.iterdir() if d.is_dir() and d!=ROOT for p in d.rglob('*') if p.is_file()]
 save(ROOT/'prior-run-ledger.json',{'files':[{'path':p.relative_to(ROOT.parent).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)]})
if not (ROOT/'main-document-before.txt').exists(): (ROOT/'main-document-before.txt').write_bytes((ROOT.parent.parent/'ai-review-system-design.md').read_bytes())
p=read(OLD/'protocol-v05.json');p['prompt_revision']='0.6';p['output_schema_version']='0.3'
p['inheritance']='0.4의 선택 이유·시간 계산과 0.5의 분류·준비·근거 참조 규칙을 유지한다. 0.6은 검색 수치 필수 필드를 추가하므로 현재 출력 schema_version은 0.3이다. 과거 원본은 변환하지 않는다.'
def obj(properties,required=None): return {'type':'object','properties':properties,'required':list(properties) if required is None else required,'additionalProperties':False}
def const(x): return {'type':'string','const':x}
text={'type':'string','minLength':1,'nonempty':True}
reason_codes=['missing_source','ambiguous_source','missing_task_ids','invalid_task_ids','empty_task_ids','duplicate_task_ids','missing_mask','invalid_mask','mask_length_mismatch']
p['quality_metric']={
 'metric_id':'retrieval_accuracy_v1','population_ref':'task_ids','method':'count_ones_over_all_tasks',
 'numerator_unit':'task','denominator_unit':'task','rate_unit':'ratio','numeric_absolute_tolerance':1e-9,'display_decimals':6,
 'source_specs':[{'source_ref':'E2-A','required':True,'arms':[{'arm':a,'mask_path':['success_masks',a]} for a in ['current','rule','candidate']]},{'source_ref':'E2-B','required':False,'arms':[{'arm':'candidate','mask_path':['candidate_success_mask']}]}],
 'reason_codes':reason_codes,
 'identity_keys':['trial_id','build_id','dataset_id','query_set_id','gold_id','recorded_output_id','cohort_id','quality_rule'],
 'conflict_comparison':'same_record_different_task_outcomes',
 'required_for_phases':['review','synthesize'],
 'source_order':'source_specs order, then arms order; include optional source only if present',
 'calculation_rule':'All unique task_ids; one binary outcome per task; count ones / task count. No exclusions or weighting.',
 'unavailable_rule':'Use status=not_calculable, all three values null, matching reason_code and nonempty reason; source problems are input_issues, not invented zeros.',
 'display_rule':'Calculated: {source_ref}/{arm}: {numerator}/{denominator} tasks; rate={source-derived rate rounded to 6 decimals} ratio. Unavailable: {source_ref}/{arm}: not_calculable ({reason_code}).',
 'narrative_rule':'Use [quality:source_ref/arm] outside quality_calculations; do not repeat retrieval counts/rates in prose. Markers are validated, arbitrary unmarked natural language is not.',
 'conflict_rule':'Same complete identity and same unique task set, different per-task outcomes for the same arm => preserve both calculations and unresolved conflict. Do not select a source as true.',
 'conflict_order':'Enumerate pairs of quality_calculations by ascending first index, then ascending second index (i < j); retain only conflicts. Each source_refs array follows that pair order, hence source_specs order, never reversed.',
 'scope_limit':'Arithmetic on supplied masks only, not truth of labels, arbitrary prose numbers, actual service quality, or conflict resolution.'
}
p['$defs']['quality_calculation']=obj({
 **{k:const(p['quality_metric'][k]) for k in ['metric_id','population_ref','method','numerator_unit','denominator_unit','rate_unit']},
 'source_ref':text,'arm':{'type':'string','enum':['current','rule','candidate']},
 'status':{'type':'string','enum':['calculated','not_calculable']},
 'numerator':{'type':['integer','null'],'minimum':0},'denominator':{'type':['integer','null'],'minimum':1},'rate':{'type':['number','null'],'minimum':0},
 'reason_code':{'type':['string','null'],'enum':[None]+reason_codes},'reason':{'type':['string','null'],'nonempty':True},'display':text
})
p['$defs']['quality_conflict']=obj({'source_refs':{'type':'array','items':text,'minItems':2,'maxItems':2,'uniqueItems':True},'arm':{'type':'string','enum':['current','rule','candidate']},'comparison':const(p['quality_metric']['conflict_comparison']),'status':const('unresolved')})
for phase,schema in p['output_schemas'].items():
 schema['properties']['schema_version']['const']='0.3';schema['properties']['prompt_revision']['const']='0.6'
 if phase in ['review','synthesize']:
  for field,definition in [('quality_calculations','quality_calculation'),('quality_conflicts','quality_conflict')]:
   schema['properties'][field]={'type':'array','items':{'$ref':'#/$defs/'+definition},'minItems':0};schema['required'].append(field)
save(ROOT/'protocol-v06.json',p)
for name in ['format-checks.mjs','protocol-checks.mjs','comparison-text.mjs','comparison-text.test.mjs','format-checks.test.mjs','protocol-checks.test.mjs']:
 s=(OLD/name).read_text(encoding='utf-8-sig').replace('protocol-v05.json','protocol-v06.json')
 if name=='format-checks.test.mjs':
  s=s.replace("schema_version: '0.2', prompt_revision: '0.5'","schema_version: '0.3', prompt_revision: '0.6'")
  s=s.replace("limitations: ['가상 개발 fixture']", "quality_calculations: [], quality_conflicts: [], limitations: ['가상 개발 fixture']")
 if name=='protocol-checks.test.mjs': s=s.replace('./round-1/case-a/run-config.json','./case-a/run-config.json')
 (ROOT/name).write_text(s,encoding='utf-8')
preserved=['assignment','time_metric','time_calculation','classification','readiness','output_policy']
assert all(p[k]==read(OLD/'protocol-v05.json')[k] for k in preserved)
save(ROOT/'preparation-validation.json',{'preserved_contract_keys':preserved,'all_equal':True,'prior_files':len(read(ROOT/'prior-run-ledger.json')['files'])})
print(json.dumps({'prepared':str(ROOT),'prior_files':len(read(ROOT/'prior-run-ledger.json')['files'])}))

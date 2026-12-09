from pathlib import Path
import datetime,difflib,hashlib,json,re
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preservation(ledger,base):
 rows=read(ledger)['files'];changed=[r['path'] for r in rows if not (base/r['path']).exists() or sha(base/r['path'])!=r['sha256']]
 return {'pass':not changed,'count':len(rows),'changed':changed}
checks={};preserved={
 'prior_runs':preservation(ROOT/'prior-run-ledger.json',ROOT.parent),
 'frozen_inputs':preservation(ROOT/'frozen-input-ledger.json',ROOT),
 'original_code':{'pass':all(sha(ROOT/r['path'])==r['source_sha256']==sha(Path(r['source'])) for r in read(ROOT/'source-code-ledger.json')['files']),'count':len(read(ROOT/'source-code-ledger.json')['files'])},
 'analysis_code':preservation(ROOT/'analysis-code-ledger.json',ROOT),
 'actual_outputs':preservation(ROOT/'final-output-ledger.json',ROOT)}
checks['all_preservation_ledgers_match']=all(v['pass'] for v in preserved.values())
manifest=read(ROOT/'agent-execution-manifest.json');experiments=manifest['experiments'];comparison=read(ROOT/'comparison-validation.json')
checks['three_one_shot_completed_calls']=len(experiments)==3 and {r['condition'] for r in experiments}=={'passed','failed','unavailable'} and all(r['calls']==1 and r['status']=='completed' for r in experiments)
checks['completed_output_hashes_match']=all(sha(Path(r['output_path']))==r['output_sha256'] for r in experiments)
checks['asset_17_checks_recorded']=read(ROOT/'asset-validation.json')['pass'] and len(read(ROOT/'asset-validation.json')['checks'])==17
checks['preflight_25_checks_recorded']=read(ROOT/'preflight-validation.json')['pass'] and read(ROOT/'preflight-validation.json')['total']==25
payloads={s:read(ROOT/f'case-{s}/payloads/03-synthesize.json') for s in ['passed','failed','unavailable']}
common=[{k:v for k,v in p.items() if k!='review_validation'} for p in payloads.values()]
checks['only_report_differs_in_actual_payloads']=common[0]==common[1]==common[2]
checks['all_actual_input_inventory_provided']=all(x['status']=='provided' for p in payloads.values() for x in p['case_packet']['artifact_inventory'])
for status,obs in comparison['cases'].items():
 base=ROOT/f'case-{status}';s=read(base/'outputs/03-synthesize.json');response=read(base/'validation-response.json');pipeline=read(base/'validation-all.json')
 checks[status+'_observations_match_raw_outputs']=obs['decision']==s['decision'] and obs['implementation_ready']==s['ready_for_implementation_prompt'] and obs['readiness']==s['readiness'] and obs['receipt']==s['validation_receipt'] and obs['coverage']==s['coverage']
 stripped={k:v for k,v in response.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}
 checks[status+'_recorded_checks_match_raw_reports']=obs['response_validation']==stripped and obs['pipeline_validation']==pipeline['pipeline_validation']
 checks[status+'_response_only_equals_pipeline_response']=stripped==pipeline['response_validation']
 checks[status+'_all_response_checks_executed']=len(response.get('checks',{}))==11
 checks[status+'_actual_input_embeds_payload']=json.loads(re.findall(r'```json\s*\n([\s\S]*?)\n```',(base/'inputs/03-synthesize.md').read_text(encoding='utf-8'))[-1])==payloads[status]
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');after=MAIN.read_text(encoding='utf-8-sig')
checks['old_sections_1_to_10_preserved']=before.split('## 1. ',1)[1].split('## 11.',1)[0]==after.split('## 1. ',1)[1].split('## 11.',1)[0]
checks['all_historical_contract_sections_preserved']=before.split('### 13.1.',1)[1].split('## 14.',1)[0]==after.split('### 13.1.',1)[1].split('## 14.',1)[0]
checks['all_historical_results_14_to_24_preserved']=before.split('## 14.',1)[1].split('## 변경 이력',1)[0].strip()==after.split('## 14.',1)[1].split('## 25.',1)[0].strip()
checks['new_case_results_section_present_once']=after.count('## 25. 제3 가상 사례 C: 완전 준비 입력의 검증 상태 대조')==1
removed=[line[1:] for line in difflib.unified_diff(before.splitlines(),after.splitlines()) if line.startswith('-') and not line.startswith('---')]
checks['only_current_metadata_replaced']=len(removed)==3 and all(line.startswith(('- 최신 확인:','- 상태: 0.9에서','- 13.2·13.5·13.7·13.8의 JSON은')) for line in removed)
checks['plan_checklist_complete']='- [ ]' not in (ROOT/'implementation-plan.md').read_text(encoding='utf-8')
(ROOT/'main-document-after.txt').write_text(after,encoding='utf-8')
(ROOT/'main-document-change.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before/ai-review-system-design.md',tofile='after/ai-review-system-design.md')),encoding='utf-8')
bad_links=[];link_count=0;bad_json=[];json_count=0
for file in [MAIN,ROOT/'README.md',ROOT/'manual-review.md',ROOT/'material-review.md',ROOT/'implementation-plan.md',ROOT/'runtime-notes.md',ROOT/'implementation-spec.md',ROOT/'runtime-contract.md']:
 text=file.read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
  target=target.split('#',1)[0]
  if not target or target.startswith(('https://','http://','mailto:')):continue
  target=target.strip('<>');dest=(file.parent/target).resolve();link_count+=1
  if not dest.exists() and dest!=ROOT/'final-verification.json':bad_links.append({'file':str(file),'target':target})
 for match in re.findall(r'```json\s*\n([\s\S]*?)\n```',text):
  json_count+=1
  try:json.loads(match)
  except ValueError as e:bad_json.append({'file':str(file),'error':str(e)})
checks['document_links_resolve']=not bad_links;checks['document_json_examples_parse']=not bad_json
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'delivery_checks_pass':all(checks.values()),'scope':'Provenance, unchanged originals/code/inputs/outputs and accurate recorded observations. Does not turn failed pipelines into success.','checks':checks,'preservation':preserved,'observations':{k:{'response_pass':v['response_validation']['pass'],'pipeline_pass':v['pipeline_validation']['pass'],'decision':v['decision'],'implementation_ready':v['implementation_ready'],'all_comparisons_match':v['all_observation_comparisons_match']} for k,v in comparison['cases'].items()},'documents':{'local_links_checked':link_count,'bad_links':bad_links,'json_blocks_checked':json_count,'bad_json':bad_json,'main_before_sha256':sha(ROOT/'main-document-before.txt'),'main_after_sha256':sha(MAIN),'removed_original_lines':removed}}
(ROOT/'final-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'delivery_checks_pass':result['delivery_checks_pass'],'failed_checks':[k for k,v in checks.items() if not v],'preservation':preserved,'observations':result['observations'],'bad_links':bad_links,'bad_json':bad_json},ensure_ascii=False))
raise SystemExit(0 if result['delivery_checks_pass'] else 1)

from pathlib import Path
import datetime,difflib,hashlib,json,re
ROOT=Path(__file__).resolve().parent;BASE=ROOT/'case-c';MAIN=ROOT.parent.parent/'ai-review-system-design.md';OLD=ROOT.parent/'2026-11-11-03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preservation(name,base):
 rows=read(ROOT/name)['files'];changed=[r['path'] for r in rows if not (base/r['path']).exists() or sha(base/r['path'])!=r['sha256']]
 return {'pass':not changed,'count':len(rows),'changed':changed}
preserved={name:preservation(name,ROOT.parent if name=='prior-run-ledger.json' else ROOT) for name in ['prior-run-ledger.json','frozen-input-ledger.json','phase-reviews-ledger.json','phase-synthesize-ledger.json','analysis-code-ledger.json','final-output-ledger.json']}
checks={'all_preservation_ledgers_match':all(x['pass'] for x in preserved.values())}
checks['v09_code_identical_to_source']=all(sha(ROOT/r['path'])==r['source_sha256']==sha(Path(r['source'])) for r in read(ROOT/'source-code-ledger.json')['files'])
entries=read(ROOT/'agent-execution-manifest.json')['experiments'];comparison=read(ROOT/'comparison-validation.json')
checks['eight_one_shot_completed_calls']=len(entries)==8 and all(r['status']=='completed' and r['calls']==1 and r['parse_error'] is None for r in entries)
checks['phase_counts_correct']={p:sum(x['phase']==p for x in entries) for p in ['plan','review','synthesize']}=={'plan':1,'review':6,'synthesize':1}
checks['eight_distinct_agents_and_inputs']=len({x['agent_name'] for x in entries})==8 and len({x['input_path'] for x in entries})==8
checks['completed_output_hashes_match']=all(sha(Path(r['output_path']))==r['output_sha256'] for r in entries)
for r in entries:
 text=Path(r['input_path']).read_text(encoding='utf-8');stem=Path(r['input_path']).stem
 embedded=json.loads(re.findall(r'```json\s*\n([\s\S]*?)\n```',text)[-1]);payload=read(BASE/f'payloads/{stem}.json')
 checks[r['id']+'_actual_input_matches_payload']=embedded==payload and sha(Path(r['input_path']))==r['input_sha256']
 if r['phase']=='review':checks[r['id']+'_independent_input']=set(payload)=={'phase','case_packet','assignment','criterion_catalog','role_catalog'}
current=read(BASE/'case-packet.json');previous=read(OLD/'common/case-packet.json')
checks['source_evidence_inventory_scope_unchanged']=all(current[k]==previous[k] for k in ['evidence','artifact_inventory','decision_scope','review_goal','stage','allowed_actions','assumptions'])
checks['four_provenance_changes_recorded']={x['path'] for x in read(ROOT/'case-provenance.json')['changes']}=={'/case_kind','/context_version','/facts/0/statement','/facts/1/statement'}
checks['asset_files_remain_identical']=all(sha(ROOT/r['path'])==r['sha256']==sha(OLD/r['path']) for r in read(ROOT/'assets/manifest.json')['files'])
checks['asset_17_checks_recorded']=read(ROOT/'asset-validation.json')['pass'] and len(read(ROOT/'asset-validation.json')['checks'])==17
summary=read(BASE/'outputs/03-synthesize.json');plan=read(BASE/'outputs/01-plan.json');reviews=[read(BASE/f'outputs/02-C{i}.json') for i in range(1,7)]
obs=comparison['observations'];auto=comparison['automatic_validation'];response=read(BASE/'validation-response.json');all_=read(BASE/'validation-all.json');payload=read(BASE/'payloads/03-synthesize.json')
strip=lambda v:{k:x for k,x in v.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}
checks['reported_observations_match_raw']=obs['decision']==summary['decision'] and obs['readiness']==summary['readiness'] and obs['ready_for_implementation_prompt']==summary['ready_for_implementation_prompt'] and obs['classification']==plan['classification'] and obs['coverage']==summary['coverage']
checks['reported_checks_match_raw']=auto['response']==strip(response) and auto['pipeline']==all_['pipeline_validation'] and auto['reviews']==read(BASE/'validation-reviews.json') and auto['plan']==read(BASE/'validation-plan.json')
checks['response_only_and_pipeline_response_agree']=strip(response)==all_['response_validation']
checks['all_eleven_response_checks_executed']=len(response.get('checks',{}))==11
checks['actual_fresh_report_delivered']=payload['review_validation']==read(BASE/'review-validation.json')
checks['current_originals_delivered_without_edits']=payload['review_plan']==plan and payload['review_results']==reviews
checks['readiness_retention_record_matches']=obs['comparison_to_previous_handcrafted_review_case']['ready_true_retained']==(summary['ready_for_implementation_prompt'] is True)
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');after=MAIN.read_text(encoding='utf-8-sig')
checks['historical_sections_1_to_10_preserved']=before.split('## 1. ',1)[1].split('## 11.',1)[0]==after.split('## 1. ',1)[1].split('## 11.',1)[0]
checks['historical_protocol_sections_preserved']=before.split('### 13.1.',1)[1].split('## 14.',1)[0]==after.split('### 13.1.',1)[1].split('## 14.',1)[0]
checks['historical_results_14_to_25_preserved']=before.split('## 14.',1)[1].split('## 변경 이력',1)[0].strip()==after.split('## 14.',1)[1].split('## 26.',1)[0].strip()
checks['new_full_run_section_once']=after.count('## 26. 사례 C 개정 0.9: 새 분류·여섯 독립 검토·취합 전체 실행')==1
removed=[x[1:] for x in difflib.unified_diff(before.splitlines(),after.splitlines()) if x.startswith('-') and not x.startswith('---')]
checks['only_current_metadata_replaced']=len(removed)==3 and all(x.startswith(('- 최신 확인:','- 상태: 0.9의','- 13.2·13.5·13.7·13.8의 JSON은')) for x in removed)
checks['plan_checklist_complete']='- [ ]' not in (ROOT/'implementation-plan.md').read_text(encoding='utf-8')
(ROOT/'main-document-after.txt').write_text(after,encoding='utf-8');(ROOT/'main-document-change.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before/ai-review-system-design.md',tofile='after/ai-review-system-design.md')),encoding='utf-8')
bad_links=[];link_count=0;bad_json=[];json_count=0
for p in [MAIN,ROOT/'README.md',ROOT/'manual-review.md',ROOT/'runtime-notes.md',ROOT/'implementation-plan.md']:
 text=p.read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
  target=target.split('#',1)[0]
  if not target or target.startswith(('http://','https://','mailto:')):continue
  dest=(p.parent/target.strip('<>')).resolve();link_count+=1
  if not dest.exists() and dest!=ROOT/'final-verification.json':bad_links.append({'file':str(p),'target':target})
 for block in re.findall(r'```json\s*\n([\s\S]*?)\n```',text):
  json_count+=1
  try:json.loads(block)
  except ValueError as e:bad_json.append({'file':str(p),'error':str(e)})
checks['document_links_resolve']=not bad_links;checks['document_json_parse']=not bad_json
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'delivery_checks_pass':all(checks.values()),'scope':'Preservation, provenance and faithful reporting. Actual pipeline or readiness outcomes are reported independently.','checks':checks,'preservation':preserved,'observations':{'classification':plan['classification']['target_types'],'review_states':[(r['criterion_id'],r['criterion_status']) for r in reviews],'response_pass':response.get('pass'),'pipeline_pass':all_.get('pass'),'decision':summary['decision'],'implementation_ready':summary['ready_for_implementation_prompt'],'ready_true_retained':obs['comparison_to_previous_handcrafted_review_case']['ready_true_retained']},'documents':{'local_links_checked':link_count,'bad_links':bad_links,'json_blocks_checked':json_count,'bad_json':bad_json,'removed_original_lines':removed,'main_before_sha256':sha(ROOT/'main-document-before.txt'),'main_after_sha256':sha(MAIN)}}
(ROOT/'final-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'delivery_checks_pass':result['delivery_checks_pass'],'failed_checks':[k for k,v in checks.items() if not v],'preservation':preserved,'observations':result['observations'],'bad_links':bad_links,'bad_json':bad_json},ensure_ascii=False))
raise SystemExit(0 if result['delivery_checks_pass'] else 1)

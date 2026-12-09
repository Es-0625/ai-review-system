from pathlib import Path
import datetime,difflib,hashlib,importlib.util,json,re
ROOT=Path(__file__).resolve().parent;BASE=ROOT/'case-c';OLD=ROOT.parent/'2026-11-11-04';MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def preservation(name):
    base=ROOT.parent if name=='prior-run-ledger.json' else ROOT;rows=read(ROOT/name)['files'];changed=[r['path'] for r in rows if not (base/r['path']).exists() or sha(base/r['path'])!=r['sha256']]
    return {'pass':not changed,'count':len(rows),'changed':changed}
preserved={name:preservation(name) for name in ['prior-run-ledger.json','frozen-input-ledger.json','phase-reviews-ledger.json','phase-synthesize-ledger.json','analysis-code-ledger.json','final-output-ledger.json']}
checks={'all_preservation_ledgers_match':all(x['pass'] for x in preserved.values())}
checks['unchanged_v09_code_12']=len(read(ROOT/'source-code-ledger.json')['files'])==12 and all(sha(ROOT/r['path'])==r['source_sha256']==sha(Path(r['source'])) for r in read(ROOT/'source-code-ledger.json')['files'])
entries=read(ROOT/'agent-execution-manifest.json')['experiments'];comparison=read(ROOT/'comparison-validation.json')
checks['eight_one_shot_completed_calls']=len(entries)==8 and all(r['status']=='completed' and r['calls']==1 and r['parse_error'] is None for r in entries)
checks['phase_counts_correct']={p:sum(x['phase']==p for x in entries) for p in ['plan','review','synthesize']}=={'plan':1,'review':6,'synthesize':1}
checks['eight_distinct_agents_and_inputs']=len({x['agent_name'] for x in entries})==8 and len({x['input_path'] for x in entries})==8
checks['completed_output_hashes_match']=all(sha(Path(r['output_path']))==r['output_sha256'] for r in entries)
for r in entries:
    text=Path(r['input_path']).read_text(encoding='utf-8');stem=Path(r['input_path']).stem
    embedded=json.loads(re.findall(r'```json\s*\n([\s\S]*?)\n```',text)[-1]);payload=read(BASE/f'payloads/{stem}.json')
    checks[r['id']+'_input_matches_payload']=embedded==payload and sha(Path(r['input_path']))==r['input_sha256']
    if r['phase']=='review':checks[r['id']+'_independent_input']=set(payload)=={'phase','case_packet','assignment','criterion_catalog','role_catalog'}
current=read(BASE/'case-packet.json');previous=read(OLD/'case-c/case-packet.json');prov=read(ROOT/'case-provenance.json')
checks['version_three_and_scope_inventory_unchanged']=current['context_version']==3 and all(current[k]==previous[k] for k in ['artifact_inventory','decision_scope','review_goal','stage','allowed_actions','assumptions'])
old_e={x['id']:x for x in previous['evidence']};new_e={x['id']:x for x in current['evidence']}
checks['numeric_and_acceptance_evidence_preserved']=all(new_e[k]==old_e[k] for k in ['E0','E1','E2-A','E3','E4','E6'])
checks['e5_non_s12_preserved']=all(a==b for a,b in zip(old_e['E5']['records']['tests'],new_e['E5']['records']['tests']) if a['id']!='S12')
spec=importlib.util.spec_from_file_location('exp',ROOT/'experiment.py');x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x)
checks['recorded_case_diff_exact']=x.jsondiff(previous,current)==prov['changes']
checks['only_s12_existing_asset_changed']=[r['path'] for r in read(OLD/'assets/manifest.json')['files'] if sha(ROOT/r['path'])!=r['sha256']]==['assets/access_recovery_scenarios.json']
checks['manifest_matches_files']=all(sha(ROOT/r['path'])==r['sha256'] for r in read(ROOT/'assets/manifest.json')['files'])
checks['materialized_s12_links_match']=new_e['E7']['records']==read(ROOT/'implementation-spec.json') and new_e['E9']['records']==read(ROOT/'runtime-contract.json') and new_e['E8']['records']['bundle']==read(ROOT/'asset-bundle.json') and read(ROOT/'asset-bundle.json')['s12_sequence']==read(ROOT/'assets/s12-sequence.json')
checks['s12_and_asset_checks_recorded']=read(ROOT/'s12-validation.json')['pass'] and len(read(ROOT/'s12-validation.json')['checks'])==32 and read(ROOT/'s12-validator-tests.json')['pass'] and len(read(ROOT/'s12-validator-tests.json')['tests'])==12 and read(ROOT/'asset-validation.json')['pass'] and len(read(ROOT/'asset-validation.json')['checks'])==17
checks['previous_missing_s12_detected']=read(ROOT/'s12-before-validation.json')['pass'] is False
summary=read(BASE/'outputs/03-synthesize.json');plan=read(BASE/'outputs/01-plan.json');reviews=[read(BASE/f'outputs/02-C{i}.json') for i in range(1,7)]
obs=comparison['observations'];auto=comparison['automatic_validation'];response=read(BASE/'validation-response.json');all_=read(BASE/'validation-all.json');payload=read(BASE/'payloads/03-synthesize.json')
strip=lambda v:{k:x for k,x in v.items() if k not in ['stage','prompt_revision','output_schema_version','protocol_source']}
checks['reported_observations_match_raw']=obs['decision']==summary['decision'] and obs['readiness']==summary['readiness'] and obs['ready_for_implementation_prompt']==summary['ready_for_implementation_prompt'] and obs['classification']==plan['classification'] and obs['coverage']==summary['coverage']
checks['reported_checks_match_raw']=auto['response']==strip(response) and auto['pipeline']==all_['pipeline_validation'] and auto['reviews']==read(BASE/'validation-reviews.json') and auto['plan']==read(BASE/'validation-plan.json')
checks['response_only_and_all_agree']=strip(response)==all_['response_validation']
checks['eleven_response_checks_executed']=len(response.get('checks',{}))==11
checks['actual_report_and_originals_delivered']=payload['review_validation']==read(BASE/'review-validation.json') and payload['review_plan']==plan and payload['review_results']==reviews
checks['ready_observation_not_forced']=obs['comparison_to_previous_actual_c_v2']['implementation_ready_true']==(summary['ready_for_implementation_prompt'] is True)
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');after=MAIN.read_text(encoding='utf-8-sig')
checks['historical_sections_1_to_10_preserved']=before.split('## 1. ',1)[1].split('## 11.',1)[0]==after.split('## 1. ',1)[1].split('## 11.',1)[0]
checks['historical_protocol_preserved']=before.split('### 13.1.',1)[1].split('## 14.',1)[0]==after.split('### 13.1.',1)[1].split('## 14.',1)[0]
checks['historical_results_14_to_26_preserved']=before.split('## 14.',1)[1].split('## 변경 이력',1)[0].strip()==after.split('## 14.',1)[1].split('## 27.',1)[0].strip()
checks['section_27_once']=after.count('## 27. 사례 C v3: S12 보완 후 개정 0.9 전체 재실행')==1
removed=[l[1:] for l in difflib.unified_diff(before.splitlines(),after.splitlines()) if l.startswith('-') and not l.startswith('---')]
checks['only_three_current_metadata_lines_replaced']=len(removed)==3 and all(l.startswith(('- 최신 확인:','- 상태: 0.9의','- 13.2·13.5·13.7·13.8의 JSON은')) for l in removed)
checks['plan_complete']='- [ ]' not in (ROOT/'implementation-plan.md').read_text(encoding='utf-8')
(ROOT/'main-document-after.txt').write_text(after,encoding='utf-8');(ROOT/'main-document-change.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='before/ai-review-system-design.md',tofile='after/ai-review-system-design.md')),encoding='utf-8')
bad_links=[];bad_json=[];links=0;blocks=0
for p in [MAIN]+[ROOT/name for name in ['README.md','manual-review.md','runtime-notes.md','implementation-plan.md','s12-design.md','preparation-review.md']]:
    text=p.read_text(encoding='utf-8')
    for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',text):
        target=target.split('#',1)[0]
        if not target or target.startswith(('http://','https://','mailto:')):continue
        dest=(p.parent/target.strip('<>')).resolve();links+=1
        if not dest.exists() and dest!=ROOT/'final-verification.json':bad_links.append({'file':str(p),'target':target})
    for block in re.findall(r'```json\s*\n([\s\S]*?)\n```',text):
        blocks+=1
        try:json.loads(block)
        except ValueError as err:bad_json.append({'file':str(p),'error':str(err)})
checks['document_links_resolve']=not bad_links;checks['document_json_parse']=not bad_json
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'delivery_checks_pass':all(checks.values()),'scope':'Preservation, provenance and faithful reporting, separate from agent decision correctness and service implementation.','checks':checks,'preservation':preserved,'observations':{'classification':plan['classification']['target_types'],'review_states':[(r['criterion_id'],r['criterion_status']) for r in reviews],'response_pass':response.get('pass'),'pipeline_pass':all_.get('pass'),'decision':summary['decision'],'implementation_ready':summary['ready_for_implementation_prompt']},'documents':{'local_links_checked':links,'bad_links':bad_links,'json_blocks_checked':blocks,'bad_json':bad_json,'removed_original_lines':removed,'main_before_sha256':sha(ROOT/'main-document-before.txt'),'main_after_sha256':sha(MAIN)}}
(ROOT/'final-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'delivery_checks_pass':result['delivery_checks_pass'],'failed_checks':[k for k,v in checks.items() if not v],'preservation':preserved,'observations':result['observations'],'bad_links':bad_links,'bad_json':bad_json},ensure_ascii=False));raise SystemExit(0 if result['delivery_checks_pass'] else 1)

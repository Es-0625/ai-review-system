from pathlib import Path
import json,hashlib,re,sys
sys.stdout.reconfigure(encoding='utf-8');HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;WORKSPACE=ROOT.parents[1];SOURCE=WORKSPACE/'ai-review-implementations/2026-12-12-n05-track-v01'
def ext(p):return Path('\\\\?\\'+str(p.resolve()))
def load(p):return json.loads(ext(p).read_bytes().decode('utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
c=load(ROOT/'acceptance-contract-v01.json');fixed=load(ROOT/'fixed-ten-selection-v01.json');full=load(ROOT/'required-test-files-v01.json');e=load(ROOT/'input-evidence-v01.json');seed=load(HERE/'seed-inventory-private.json');protected=load(HERE/'protected-inputs-before.json');checks=[]
def check(n,v):checks.append({'name':n,'passed':bool(v)})
check('planning_only',c['status']=='specified_not_implemented_or_executed' and not c['M1_complete'] and c['future_candidate_sha256'] is None and e['tests_executed']==0 and not e['product_or_test_source_modified'])
check('baseline_binding',c['baseline_candidate_sha256']==fixed['baseline_candidate_sha256']==full['baseline_candidate_sha256']==e['baseline_candidate_sha256'])
lim=c['t01']['planned_limits_ms'];check('T01_limits_explicit',lim=={'preparation':30000,'verification':20000,'cleanup':5000,'native_case_watchdog':60000,'external_case_containment':70000})
check('limit_arithmetic',lim['native_case_watchdog']==sum(lim[k] for k in ['preparation','verification','cleanup'])+5000 and lim['external_case_containment']==lim['native_case_watchdog']+10000)
check('changed_outer_limit_declared',c['t01']['historical_whole_test_timeout_ms']==20000 and lim['native_case_watchdog']!=20000 and not c['t01']['limits_validated_in_current_environment'])
check('fixed10_names',len(fixed['cases'])==10 and [r['case_id'] for r in fixed['cases']]==['T'+str(i).zfill(2) for i in range(1,11)] and len({r['name'] for r in fixed['cases']})==10)
check('fixed5_files',len(fixed['files'])==5 and set(fixed['files'])=={r['file'] for r in fixed['cases']})
check('fixed_only_T01_timeout_change',fixed['cases'][0]['planned_native_timeout_ms']==60000 and all(r['planned_native_timeout_ms']==r['historical_timeout_ms'] for r in fixed['cases'][1:]))
check('fixed_file_hashes',all(sha(ext(SOURCE/r['file']).read_bytes())==r['baseline_file_sha256'] for r in fixed['cases']))
check('current123',len(full['files'])==123 and full['original_required_count']==119 and full['previous_required_count']==122 and e['required_files']==123)
check('file_hashes',all(sha(ext(SOURCE/r['path']).read_bytes())==r['sha256'] for r in full['files']))
check('concurrency_profiles',fixed['file_concurrency']==c['fixed_ten']['file_concurrency']==1 and c['full_suite']['file_concurrency']==4)
check('no_old_proof_reuse',not c['acceptance']['old_T02_pass_reusable_as_current_proof'] and not c['acceptance']['old_77_pass_reusable_as_full_proof'])
check('no_retry_downgrade',not c['acceptance']['automatic_retry'] and not c['acceptance']['automatic_profile_downgrade'])
check('seed_count_hash',seed['seed_count']==len(seed['files'])==c['preparation']['record_seed_count']==4723 and seed['manifest_sha256']==c['preparation']['additional_manifest_sha256'])
check('seed_rebinding_only_two',sum(r['target_rebinding_allowed'] for r in seed['files'])==2 and set(seed['only_rebinding_exceptions'])==set(c['preparation']['target_rebinding_only']))
check('failed_or_missing_blocks',not c['preparation']['allow_missing_seed'] and c['preparation']['failure_before_spawn']['tests_started']==0 and c['acceptance']['known_failure_over_unavailable'])
check('original_jobs_assertions',c['t01']['required_worker_jobs']==4 and c['t01']['original_behavior_assertions']==6)
check('not_product_budget',not c['t01']['runtime_or_user_budget_changed'] and 'no new global' in c['full_suite']['unrelated_test_timeouts'])
check('approval_boundary',c['acceptance']['R3_B']=='undetermined' and c['acceptance']['approval_ids_only']==['DEC01','DEC02','DEC03'] and not c['acceptance']['approval_expanded'] and c['acceptance']['user_final_semantic_review']=='not_run')
check('no_actual_execution',e['tests_executed']==e['actual_model_calls']==e['actual_environment_or_transport_probes']==0 and not c['acceptance']['live_08_ready'])
sources=load(HERE/'official-sources.json');check('version_matched_official',sources['observed_local_node_version']==e['runtime_observed']=='v24.18.0' and all(s['url'].startswith('https://nodejs.org/download/release/v24.18.0/') for s in sources['sources']))
changed=[]
for r in protected['files']:
 try:b=ext(WORKSPACE/r['path']).read_bytes();same=sha(b)==r['sha256'] and len(b)==r['bytes']
 except OSError:same=False
 if not same:changed.append(r['path'])
check('selected_originals_unchanged',not changed)
docs=['t01-and-full-acceptance-plan-v01.md','execution-and-local-checks-v01.md','START-HERE.md'];links=[]
for name in docs:
 text=(ROOT/name).read_text(encoding='utf-8');assert '\ufffd' not in text
 for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)',text):
  if not target.startswith('https://'):links.append({'document':name,'target':target,'exists':ext(ROOT/target.split('#')[0]).exists()})
check('local_links',all(r['exists'] for r in links))
result={'status':'passed' if all(r['passed'] for r in checks) else 'failed','checks':checks,'local_links_checked':len(links),'selected_original_files':len(protected['files']),'selected_original_bytes':sum(r['bytes'] for r in protected['files']),'original_changes':changed,'whole_workspace_audit':False,'document_checks_only':True,'product_tests_executed':0,'actual_model_calls':0,'actual_environment_or_transport_probes':0,'M1_complete':False}
put(HERE/'document-check.json',result);assert result['status']=='passed'
with (ROOT/'document-check-v01.md').open('x',encoding='utf-8',newline='\n') as f:f.write(f'# 문서·입력 정합성 결과\n\n**M1 미완료 · N05-P3 · 명세 확인 완료, 적용·실행 미완료.**\n\n계획값·단계 산술·고정10개·현재123파일 지문·4723개 자료와 위치 재결속 예외·승인 범위·링크·원본 보존 {len(checks)}/{len(checks)}항목을 확인했다. 선택 원본·실패 {len(protected["files"]):,}개·{sum(r["bytes"] for r in protected["files"]):,}바이트 변경0이다. 전체 작업 공간 전수 감사는 아니다.\n\n제품/시험 코드 변경0, 제품 검사 재실행0, 실제 모델·환경/전송0회다. 문서 확인은 T01 시간값 검증이나 전체 수용 증명이 아니다. R3-B 미확정·DEC01–03 제한 승인·사용자 최종not_run을 유지한다.\n')
print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False))

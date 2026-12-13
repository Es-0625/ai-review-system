from pathlib import Path
import hashlib, json, re, sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WS = ROOT.parents[1]
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p): return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def sha(b): return hashlib.sha256(b).hexdigest()
def unchanged(base, rows):
    for row in rows:
        b = (base / row['path']).read_bytes()
        assert len(b) == row['bytes'] and sha(b) == row['sha256'], row['path']
plan = load(HERE / 'frozen-plan.json')
execution = load(HERE / 'execution-summary.json')
unchanged(ROOT, plan['files'])
unchanged(ROOT, load(HERE / 'execution-entry-lock.json')['files'])
copies = load(HERE / 'copy-manifest.json')
unchanged(ROOT, copies['files'])
unchanged(WS / copies['source'], copies['files'])
rows = []
raw_checked = 0
for case in plan['cases']:
    cid = case['id']; directory = HERE / 'actual' / cid
    launch = load(directory / 'probe/launch-result.json')
    inp = load(directory / 'input.json')
    job = load(directory / 'job-summary.json')
    collected = load(directory / 'collected.json')
    summary = load(directory / 'summary.json')
    target = launch['child_pid']
    processes = {p['pid']: p for p in job['processes']}
    context_rows = [e for p in directory.glob('context-*.jsonl') for e in lines(p)]
    starts = {e['pid']: e for e in context_rows if e['event'] == 'context_start' and e.get('main_thread')}
    exits = {e['pid']: e for e in context_rows if e['event'] == 'context_exit' and e['thread_id'] == 0}
    bodies = [load(p) for p in (directory / 'probe').glob('body-*.json')]
    missing = [e['detail'] for e in collected['errors'] if e['code'] == 'NODE_DESCENDANT_CONTEXT_MISSING']
    raw_ok = True
    for rec in collected['raw']:
        b = (directory / rec['path']).read_bytes()
        if len(b) != rec['bytes'] or sha(b) != rec['sha256']: raw_ok = False
        raw_checked += 1
    checks = {
        'native_outer_passed': collected['counts'] == {'test_count':1,'passed':1,'failed':0,'cancelled':0,'skipped':0,'todo':0},
        'launch_succeeded': launch['exit_code'] == 0 and launch['signal'] is None and launch['error'] is None,
        'ownership_and_termination_settled': job['status'] == 'passed' and job['quiescent'] and job['owned_tree_observation_complete'] and job['active_processes'] == 0 and not job['interventions'] and not job['errors'],
        'target_in_job_and_zero_exit': target in processes and processes[target]['exit_code'] == 0 and processes[target]['exit_observation'] == 'completion_notification',
        'launcher_observed': launch['launcher_pid'] in starts and launch['launcher_pid'] in exits and starts[launch['launcher_pid']]['parent_pid'] == launch['launcher_parent_pid'],
        'target_context_matches_frozen_expectation': (target in starts and target in exits) == case['expected_target_context'],
        'missing_pid_matches_target_only': missing == ([target] if case['expected_missing_contexts'] else []) and len(collected['errors']) == case['expected_missing_contexts'],
        'collector_status_matches_expectation': collected['status'] == ('unavailable' if case['expected_missing_contexts'] else 'passed'),
        'body_records_match': len(bodies) == (case['inner_tests'] or 1) and all(b['case_id'] == cid and b['value'] == 4 and b['pid'] in processes and processes[b['pid']]['exit_code'] == 0 for b in bodies),
        'body_parentage_matches': all((b['parent_pid'] == target if case['inner_tests'] else b['pid'] == target and b['parent_pid'] == launch['launcher_pid']) for b in bodies),
        'nested_bodies_observed': not case['inner_tests'] or all(b['pid'] in starts and b['pid'] in exits and starts[b['pid']]['parent_pid'] == target for b in bodies),
        'body_environment_correct': all(b['node_test_context'] == ('child-v8' if case['inner_tests'] else None) for b in bodies),
        'context_bindings_match': all(e['run_id'] == inp['bindings']['run_id'] and e['shard_id'] == cid and e['bindings_sha256'] == inp['bindings_sha256'] for e in context_rows),
        'launch_environment_correct': launch['node_test_context_sent'] is None and launch['collector_run_id_sent'] == inp['bindings']['run_id'] and (launch['node_options_sent'] is None if cid in ['R06','R09'] else launch['node_options_sent'] == launch['node_options_inherited'] and '--import=' in launch['node_options_sent']),
        'explicit_import_correct': cid != 'R06' or any(a.startswith('--import=') for a in launch['args']),
        'raw_hashes_unchanged': raw_ok,
    }
    if case['inner_tests']:
        counts = {key: int(re.search(r'(?m)^\S+ ' + key + r' (\d+)\s*$', launch['stdout']).group(1)) for key in ['tests','pass','fail','cancelled']}
        checks['inner_counts_match'] = counts == {'tests':case['inner_tests'],'pass':case['inner_tests'],'fail':0,'cancelled':0}
    else: counts = None
    reporter = None
    if case['reporter']:
        events = lines(directory / 'probe/coordinator.jsonl')
        totals = [e for e in events if e['event'] == 'reporter_summary' and e['file'] is None]
        checks['reporter_pid_and_binding_match'] = all(e['pid'] == target and e['parent_pid'] == launch['launcher_pid'] and e['run_id'] == inp['bindings']['run_id'] and e['shard_id'] == cid and e['bindings_sha256'] == inp['bindings_sha256'] for e in events)
        checks['reporter_lifecycle_complete'] = events[0]['event'] == 'reporter_start' and events[-1]['event'] == 'reporter_end' and [e['seq'] for e in events] == list(range(1,len(events)+1)) and len(totals) == 1 and totals[0]['success'] and totals[0]['counts']['tests'] == case['inner_tests'] and totals[0]['counts']['passed'] == case['inner_tests']
        reporter = {'pid':target,'events':len(events),'target_context':target in starts,'verified':checks['reporter_pid_and_binding_match'] and checks['reporter_lifecycle_complete']}
    rows.append({'id':cid,'condition':case['condition'],'target_pid':target,'target_role':'nested_test_coordinator' if case['inner_tests'] else 'ordinary_node_script','target_context_present':target in starts,'target_kernel_exit_code':processes[target]['exit_code'],'observed_nested_child_pids':[b['pid'] for b in bodies] if case['inner_tests'] else [],'body_records':len(bodies),'inner_counts':counts,'collector_status':collected['status'],'functional_status':summary['functional'],'missing_context_pids':missing,'reporter':reporter,'checks':checks,'diagnostic_expectation_matched':all(checks.values())})
previous = load(WS / 'ai-review-implementations/n05-dependencies-v01/records/dependencies-v01/observation-gaps.json')
matches = []
for old, cid in zip(previous['rows'], ['R02','R03','R04','R05']):
    new = next(r for r in rows if r['id'] == cid)
    matches.append({'previous_missing_pid':old['missing_pid'],'comparison_case':cid,'previous_children':len(old['observed_children']),'reproduction_children':len(new['observed_nested_child_pids']),'same_structure':not old['own_main_context_present'] and old['kernel_exit_code'] == new['target_kernel_exit_code'] == 0 and not new['target_context_present'] and len(old['observed_children']) == len(new['observed_nested_child_pids']),'exact_command_replay':False,'qualification': 'The old selection runner resolved relative requests and automatic discovery to explicit absolute paths. R02 and R05 also examine direct relative CLI and native discovery variants; this is a structural comparison, not a byte-identical replay.'})
result = {'schema_version':'N05-OBSERVER-REPRO-ANALYSIS-0.2','status':'passed' if all(r['diagnostic_expectation_matched'] for r in rows) else 'failed','scope':'post-execution diagnostic evidence audit, not product acceptance','node_version':plan['node_version'],'platform':'win32-x64','diagnostic_cases':len(rows),'native_outer_passed':sum(r['checks']['native_outer_passed'] for r in rows),'inner_tests_passed':sum(r['inner_counts']['pass'] for r in rows if r['inner_counts']),'plain_script_bodies':sum(r['body_records'] for r in rows if not r['inner_counts']),'diagnostic_expectations_matched':sum(r['diagnostic_expectation_matched'] for r in rows),'collector_passed':sum(r['collector_status'] == 'passed' for r in rows),'collector_unavailable':sum(r['collector_status'] == 'unavailable' for r in rows),'raw_records_hash_checked':raw_checked,'frozen_input_and_entry_unchanged':True,'unchanged_source_copies':len(copies['files']),'rows':rows,'previous_gap_comparison':matches,'original_four_reclassified':False,'product_changes':False,'full_suite_starts':0,'full_proof_issued':False,'actual_model_calls':0,'actual_model_environment_probes':0,'R3_B':'undetermined','approval_expanded':False,'user_final':'not_run','M1_complete':False}
with (HERE / 'analysis.json').open('x', encoding='utf-8', newline='\n') as f: json.dump(result,f,ensure_ascii=False,indent=2); f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['rows','previous_gap_comparison']},ensure_ascii=False))
for row in rows:
    if not row['diagnostic_expectation_matched']: print(row['id'],[k for k,v in row['checks'].items() if not v])
sys.exit(0 if result['status'] == 'passed' else 1)

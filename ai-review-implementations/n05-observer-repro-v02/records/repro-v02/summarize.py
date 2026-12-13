from pathlib import Path
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a=load(HERE/'analysis.json');p=load(HERE/'original-preservation-after.json')
f=load(ROOT.parent/'n05-observer-repro-v01/records/repro-v01/bootstrap-failure-analysis.json')
runtime=load(HERE/'runtime-source-comparison.json')
assert a['status']=='passed' and p['status']=='passed' and not p['changes']
assert len(f['cases'])==9 and all(not r['probe_body_entered'] and r['native_counts']['failed']==1 for r in f['cases'])
assert len(runtime['rows'])==3 and all(r['normalized_matches_official'] and not r['raw_matches_official'] for r in runtime['rows'])
s={'schema_version':'N05-OBSERVER-EVIDENCE-0.2','scope':'minimal local diagnosis; not product acceptance','node_version':a['node_version'],'platform':a['platform'],'initial_setup_failure':{'version':'0.1','cases':len(f['cases']),'body_entered':0,'reason':'missing dynamic observer preload in authored diagnostic bundle','original_preserved':True},'corrected_diagnostic':{k:a[k] for k in ['diagnostic_cases','native_outer_passed','inner_tests_passed','plain_script_bodies','diagnostic_expectations_matched','collector_passed','collector_unavailable','raw_records_hash_checked','unchanged_source_copies']},'rows':[{k:r[k] for k in ['id','target_role','target_pid','target_context_present','target_kernel_exit_code','observed_nested_child_pids','collector_status','functional_status','diagnostic_expectation_matched']} for r in a['rows']],'all_owned_jobs_settled':all(r['checks']['ownership_and_termination_settled'] for r in a['rows']),'performance':'not_assessed','structural_match_to_previous_four':all(r['same_structure'] for r in a['previous_gap_comparison']),'exact_previous_command_replay':False,'runtime_source_normalized_matches':3,'runtime_source_raw_identity':False,'frozen_inputs_unchanged':a['frozen_input_and_entry_unchanged'],'original_preservation':p,'product_changes':False,'original_four_reclassified':False,'full_suite_starts':0,'full_proof_issued':False,'actual_model_calls':0,'actual_model_environment_probes':0,'R3_B':'undetermined','approval_scope':'DEC01-DEC03 only; unchanged','approval_expanded':False,'user_final':'not_run','M1_complete':False,'next_recommendation':'Separate product copy: attach unchanged observer through nested test reporter; verify startup/binding/child coverage and failures, then compare the previous larger gaps. Do not exempt unobserved Node by name or exit code.'}
with (ROOT/'observer-evidence-summary-v02.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(s,out,ensure_ascii=False,indent=2);out.write('\n')
md=(ROOT/'results-and-remaining-observer-v02.md').read_text(encoding='utf-8')
assert all(r['diagnostic_expectation_matched'] for r in s['rows'])
assert [s['corrected_diagnostic'][k] for k in ['diagnostic_cases','native_outer_passed','inner_tests_passed','plain_script_bodies','collector_passed','collector_unavailable','raw_records_hash_checked']]==[9,9,9,2,2,7,83]
assert p['files']==1987 and p['bytes']==114071029
assert all(x in md for x in ['2/9','7/9','83개','1,987파일 / 114,071,029바이트','제품 수정·전체 증명 없음','구조 비교','R3-B `undetermined`'])
check={'status':'passed','scope':'summary arithmetic, evidence links and critical qualifiers; not universal natural-language verification','corrected_cases':9,'initial_failed_cases':9,'units_kept_separate':True,'collector_unavailable_not_promoted':True,'previous_source_and_failure_unchanged':True,'runtime_newline_qualification_preserved':True,'original_command_difference_disclosed':True,'R3_B_undetermined':True,'approval_expanded':False,'M1_complete':False,'actual_model_calls':0}
with (HERE/'report-check.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(check,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps(check))

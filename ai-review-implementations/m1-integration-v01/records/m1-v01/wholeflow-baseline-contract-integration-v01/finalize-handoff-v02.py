"""Continue retained finalization after the inherited old-actual-absent helper failure. No tests or live wrappers invoked."""
from pathlib import Path
import json
import re
import subprocess
from dependencies import descriptor,closure

here=Path(__file__).resolve().parent;r=here.parent;w=r.parents[3]
proof=r/'wholeflow-baseline-contract-proof-v01';source=r/'wholeflow-baseline-contract-source-v01';entry=r/'wholeflow-baseline-contract-entrypoint-v01'
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(p,v):
    text=v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+'\n'
    if Path(p).exists():
        assert Path(p).read_bytes()==text.encode('utf8'), 'Existing finalization artifact differs: '+str(p)
    else:
        with Path(p).open('x',encoding='utf8',newline='\n') as f:f.write(text)
def verify_ref(v):
    actual=descriptor(w/v['record_ref']);assert actual['sha256']==v['sha256'] and actual['bytes']==v['bytes'],v['record_ref']
def nested(v):
    if isinstance(v,dict):
        if all(k in v for k in ['record_ref','sha256','bytes']):verify_ref(v)
        else:
            for x in v.values():nested(x)
    elif isinstance(v,list):
        for x in v:nested(x)
def suite(folder,count,reused=False):
    plan,summary=read(folder/'plan.json'),read(folder/'summary.json')
    assert summary['status']=='passed' and summary['exit_code']==0 and summary['source_unchanged'] and summary['complete_fixed_suite']
    assert summary['counts']=={'tests':count,'suites':0,'pass':count,'fail':0,'cancelled':0,'skipped':0,'todo':0}
    assert plan['expected_tests']==count and plan['repetitions']==1 and plan['automatic_retry'] is False
    for ref in plan['source_bindings']:assert descriptor(ref['record_ref'])==ref
    for name,ref in summary['artifacts'].items():assert descriptor(folder/name)==ref
    text=(folder/'stdout.tap').read_text('utf8').replace('\r\n','\n')
    assert re.findall(r'^(ok|not ok) (\d+) - (.+)$',text,re.M)==[('ok',str(i),n) for i,n in enumerate(plan['fixed_test_names'],1)]
    assert re.findall(r'^1\.\.(\d+)\s*$',text,re.M)==[str(count)]
    for key,n in summary['counts'].items():assert re.findall(r'^# '+key+r' (\d+)\s*$',text,re.M)==[str(n)]
    assert not re.search(r'^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b',text,re.M|re.I)
    exit_record=read(folder/'exit.json');assert exit_record['exit_code']==0 and exit_record['normal_exit']
    for row in read(folder/'source-snapshot.json'):
        assert descriptor(row['original']['record_ref'])==row['original']
        assert descriptor(row['snapshot']['record_ref'])==row['snapshot']
        assert row['snapshot']['sha256']==row['original']['sha256'] and row['snapshot']['bytes']==row['original']['bytes']
    return {'tests':count,'invocations_this_task':0 if reused else 1,'reused_unchanged':reused,
        **{n:descriptor(folder/f) for n,f in [('plan','plan.json'),('summary','summary.json'),('stdout','stdout.tap'),('stderr','stderr.txt'),('exit','exit.json'),('source_snapshot','source-snapshot.json')]}}

suites={}
for name,folder,count,reused in [
    ('integration55',here/'proof-001',55,False),('dispatch_coupling3',r/'wholeflow-dispatch-coupling-local-v06/proof-001',3,False),
    ('contract_flow9',here/'contract-proof-001',9,False),('entrypoint22',entry/'proof-001',22,False),
    ('semantic_boundary11',r/'wholeflow-n05-policy-runtime-local-v03/proof-001',11,True)]:suites[name]=suite(folder,count,reused)
runtime=closure(r);assert runtime==read(here/'proof-001/runtime-dependencies.json')==read(here/'contract-proof-001/runtime-dependencies.json')
assert runtime['files']==read(source/'manifest.json')['files'];assert len(runtime['files'])==132
assert len(runtime['baseline_instruction_readBound_materials'])==2
assert not (r/'wholeflow-baseline-contract-actual-v01').exists()
product=read(here/'production-map.json');replacement=read(here/'bookkeeping/creation.json')['replacements']
assert len(product)==6
for row in product:
    for key in ['original','new']:assert descriptor(row[key]['record_ref'])==row[key]
    expected=Path(row['original']['record_ref']).read_bytes()
    for a,b in replacement.items():expected=expected.replace(a.encode('utf8'),b.encode('utf8'))
    assert Path(row['new']['record_ref']).read_bytes()==expected
for name in ['prepare','execute']:
    expected=(r/f'{name}-policy05-wholeflow-v01.mjs').read_bytes()
    for a,b in replacement.items():expected=expected.replace(a.encode('utf8'),b.encode('utf8'))
    assert (r/f'{name}-baseline-contract-wholeflow-v01.mjs').read_bytes()==expected
unit=r/'baseline-contract-alignment-v01';unit_result=read(unit/'result.json');command=read(unit/'attempts/green-v02/command.json')
assert command['actual_exit']==0 and command['counts']=={'tests':26,'pass':26,'fail':0,'cancelled':0,'skipped':0,'todo':0}
unit_tap=(unit/'attempts/green-v02/stdout.tap').read_text('utf8').replace('\r\n','\n')
assert re.findall(r'^1\.\.(\d+)\s*$',unit_tap,re.M)==['26']
for key,n in command['counts'].items():assert re.findall(r'^# '+key+r' (\d+)\s*$',unit_tap,re.M)==[str(n)]
assert len(re.findall(r'^ok \d+ - .+$',unit_tap,re.M))==26
assert not re.search(r'^not ok |^Bail out!|^(?:ok|not ok)\b[^\n]*#[ \t]*(?:SKIP|TODO)\b',unit_tap,re.M|re.I)
assert descriptor(unit/'attempts/green-v02/contract.test.mjs')['sha256']==descriptor(unit/'contract.test.mjs')['sha256']
for ref in unit_result['generation_files']:
    d=descriptor(r/ref['path']);assert d['sha256']==ref['sha256'] and d['bytes']==ref['bytes']
for ref in read(unit/'frozen-inputs.json')['sources']:
    d=descriptor(r/ref['path']);assert d['sha256']==ref['sha256'] and d['bytes']==ref['bytes']
unit_reuse={'status':'passed_exact_unchanged_companion_reinspection','tests':26,'tests_executed_this_task':0,
    'result':descriptor(unit/'result.json'),'frozen_sources':descriptor(unit/'frozen-inputs.json'),
    'executed_test_snapshot':descriptor(unit/'attempts/green-v02/contract.test.mjs'),'command':descriptor(unit/'attempts/green-v02/command.json'),
    'stdout':descriptor(unit/'attempts/green-v02/stdout.tap'),'generation_files':unit_result['generation_files'],
    'scope':'Existing relational unit coverage only. New wholeflow mechanics use fresh9/55/3; no semantic accuracy or live adoption claim.'}
save(proof/'contract-unit-reuse.json',unit_reuse)
oldproof=r/'wholeflow-policy05-local-proof-v01'
for name in ['historical-reuse.json','formal-core-reuse.json','reused-source-audit.json']:nested(read(oldproof/name))
history=read(r/'wholeflow-policy04-local-proof-v01/historical-policy-failure-preservation.json')
nested(history)
for row in history['files']:
    d=descriptor(w/row['path']);assert d['sha256']==row['sha256'] and d['bytes']==row['bytes']
nested(read(r/'wholeflow-policy04-local-proof-v01/unchanged-f01-c13-reuse.json'))
save(proof/'historical-reuse.json',{'status':'passed_exact_unchanged_reinspection','tests_executed':0,
    'references':[descriptor(oldproof/n) for n in ['historical-reuse.json','formal-core-reuse.json','reused-source-audit.json']],
    'F01_eight_C13_one':descriptor(r/'wholeflow-policy04-local-proof-v01/unchanged-f01-c13-reuse.json'),
    'retained_failure_records':descriptor(r/'wholeflow-policy04-local-proof-v01/historical-policy-failure-preservation.json'),
    'scope':'Unchanged original core/proofs only. No new formal proof or semantic calibration.'})

readonly=[]
# The completed composed/entrypoint checks and final preservation are retained,
# verified by exact descriptors, and not redundantly rerun after this bookkeeping-only fix.
for label in ['composed-proof','entrypoint']:
    record=read(here/f'{label}-readonly.json');assert record['actual_exit']==0
    nested(record);readonly.append(descriptor(here/f'{label}-readonly.json'))
for label,cmd in [('adoption-v02',['node',str(entry/'verify-adoption-readonly.mjs')])]:
    p=subprocess.run(cmd,cwd=w,capture_output=True)
    for suffix,data in [('stdout.json',p.stdout),('stderr.txt',p.stderr)]:
        with (here/f'{label}-readonly.{suffix}').open('xb') as f:f.write(data)
    value={'command':cmd,'script':descriptor(cmd[-1]),'actual_exit':p.returncode,'tests_executed':0,'actual_model_calls':0,'actual_probe_calls':0,
        'stdout':descriptor(here/f'{label}-readonly.stdout.json'),'stderr':descriptor(here/f'{label}-readonly.stderr.txt')}
    save(here/f'{label}-readonly.json',value);assert p.returncode==0 and p.stderr==b'',p.stderr.decode('utf8',errors='replace')
    readonly.append(descriptor(here/f'{label}-readonly.json'))
preservation=read(here/'entrypoint-readonly.stdout.json')['preservation'];assert preservation['status']=='passed'
save(here/'final-preservation.json',{**preservation,'before':descriptor(here/'preservation-before.json'),
    'verification':descriptor(here/'entrypoint-readonly.json'),'scope':'Exact prior64336 references plus selected direct additions. No whole stopped-run recursive rehash or new folder-set claim.'})
original=read(r/'wholeflow-policy05-actual-v01/driver-summary.json')
assert original['counts']=={'valid':17,'invalid':1,'unavailable':0,'not_run':138,'missing_record':0}
assert original['actual_model_calls']==85 and original['automatic_retries']==0 and original['execution_completed'] is False
result={'schema_version':'M1-BASELINE-CONTRACT-WHOLEFLOW-HANDOFF-0.1','status':'DONE_WITH_CONCERNS',
    'review_status':'pending_independent_spec_then_quality_review','product_files':product,'product_file_count':6,
    'wrappers':[descriptor(r/f'{name}-baseline-contract-wholeflow-v01.mjs') for name in ['prepare','execute']],
    'product_scope':'Necessary version/import rebinding only; six source files plus two wrappers. Baseline v11 and all F01/N05/core/meaning/input/expected sources unchanged.',
    'runtime_files':132,'runtime_closure':descriptor(here/'proof-001/runtime-dependencies.json'),
    'runtime_closure_delta':{'new_module_files':1,'new_text_materials':1,'total_added_paths':2,
        'scope_plan_legacy_runtime_modules_added_field':2,'legacy_field_note':'The frozen entrypoint scope field counts added runtime files, including the text contract; it does not mean two JavaScript modules.'},
    'test_dependency_files':len(read(here/'proof-001/test-dependencies.json')['files']),
    'baseline_bound_materials':runtime['baseline_instruction_readBound_materials'],
    'source_manifest':read(source/'descriptor.json'),'local_proof':read(proof/'summary.json')['proof'],
    'eight_role_composition':descriptor(proof/'summary.json'),'suites':suites,'fixed_suite_plan':descriptor(here/'fixed-suite-plan.json'),
    'new_suite_invocations':4,'new_test_cases_executed':89,'role_reuse':'One integration55 invocation shared by conversation/controller/inspection/environment; coupling3 one invocation. Reporter behavior also covered in55.',
    'unchanged_companions':[descriptor(proof/'contract-unit-reuse.json'),suites['semantic_boundary11']],
    'unchanged_role_suites':[12,10,6],'unchanged_plan_source_entries':15,'historical_reuse':descriptor(proof/'historical-reuse.json'),
    'adoption_reuse':read(here/'adoption-reuse.json'),'calibration_gate_separate_from_runtime_closure':True,
    'gate_refs':631,'gate_dependencies':601,'completed_actual18_files':408,'gate_original_local_tests':27,
    'preservation':descriptor(here/'final-preservation.json'),'original_failed_run':descriptor(r/'wholeflow-policy05-actual-v01/driver-summary.json'),
    'original_counts':original['counts'],'original_model_calls':85,'original_trial_resumed_repaired_or_stitched':False,
    'historical_numeric_results':{'matched':24,'total':27,'mismatched':3},'historical_U03':'undetermined',
    'D02_scoped_meaning':'user_confirmation_pending_input_and_expectations_unchanged',
    'read_only_reinspections':readonly,'failed_local_attempts':[descriptor(here/'bookkeeping/finalize-failed-001/failure.json')],
    'failed_test_attempts':[], 'failed_read_only_attempts':[descriptor(here/'bookkeeping/finalize-failed-001/failure.json')],
    'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'actual_environment_checked':False,
    'wholeflow_prepared':False,'wholeflow_started':False,'new_actual_directory_absent':True,
    'budget_mode':'record_only','whole_execution_deadline_ms':None,'automatic_retries':0,
    'M1_complete':False,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,
    'limitations':['Local mechanics and integrity only; no model compliance or semantic accuracy claim.',
        'Sealed wrapper dependencies are mocked; read-only original adoption verifier is separately checked.',
        'Source binding is not statement coverage. Unchanged proofs retain original exact scope.',
        'Independent reviews, future authorized environment/evaluation and D02 meaning confirmation remain pending.']}
save(here/'result.json',result);save(here/'handoff.json',result)
save(here/'self-review.json',{'status':'implementation_self_review_complete_independent_reviews_pending',
    'exact_product_rebinding_files':6,'exact_wrapper_rebinding_files':2,'runtime_files':132,'fresh_test_cases':89,
    'readBound_paths_hashes_bytes_in_runtime_and_executed_plans':True,'no_original_edits':True,'no_live_invocations':True,
    'original_D09_failure_and_D02_expectations_preserved':True,'source_binding_is_not_statement_coverage':True})
save(here/'README.md','''# Baseline contract wholeflow integration

Local implementation is complete; independent specification and quality reviews remain pending. New conversation08/controller14/environment12/report09 connect the reviewed baseline v11. The six source files and two future wrappers contain only necessary import/version rebinding. Exact mapping is in production-map.json. F01/N05 generation/core, policy0.5, input26/156 and expected values are unchanged.

Fresh actual Node TAP results: integration55, coupling3, contract-flow9 and sealed wrappers22, all exit0 with fail/cancel/skip/TODO0. Four invocations executed89 tests. The original55,3 and first19 wrapper case names/order are retained;9 focused boundaries and3 prepare cases are additional. One55 invocation serves four of the eight proof roles, not four independent runs. Exact plans, exits, TAP, source/material snapshots and before/after preservation are retained in their proof directories. All test invocations passed on their first attempts. One inherited read-only helper failed because it required the original stopped actual folder to be absent. Its source/stdout/stderr/exit are retained under bookkeeping/finalize-failed-001; the new helper verifies the new actual folder is absent and reuses the exact original adoption boundary/prerequisites. The completed original-preservation check was reused by exact evidence, not rerun.

Runtime closure contains132 files. The actual baseline v11 turn imports instructions.mjs; both baseline-contract.txt and the original baseline-prompt.txt are bound by exact path/SHA256/bytes in the runtime manifest and executed plans. Four original N05 plan reads and dynamic F01 rules remain bound. Gate calibration/adoption, old raw outputs, oracle data and test fixtures are excluded from runtime source closure and model payloads. Source binding does not claim statement coverage.

The closure adds one JavaScript module and one text material. The frozen entrypoint scope uses the inherited field name runtime_modules_added=2 for these two files; the more precise breakdown is in result.json. Sealed entrypoint execution loaded zero production modules.

The focused suite exercises the actual new conversation and bound transport factory with authored simulation. Baseline dispatch receives exactly old prompt + contract + unchanged schema and original raw input; candidate prompts and first raw input remain byte-identical across old/new conversations. Missing/changed text prevents import before dispatch; later material drift is rejected by source reinspection before runner dispatch. The saved original D09 three failures and stopped17/1/138 counts remain unchanged. There is no repaired or stitched trial.

Unchanged boundary11 and contract26 are companions, not newly executed tests. Accounting12/dispatch10/factory6 retain their fifteen exact original path/hash/byte bindings. Formal09 and original F01eight/C13one proofs are read-only reuse of unchanged core; no new formal or accuracy claim. Existing gate27 is separately verified using the exact original adoption boundary and real root adoption, with631 refs/601 dependencies/408 completed actual18 files. No synthetic adoption serves as live authority.

Both future wrappers preserve fresh awaited adoption verification, drift/provenance checks before environment/model work,26 cases/156 repeat-major positions, four existing R02 confirmations, record_only, null whole deadline, retry0, first invalid/unavailable/control failure stopping later positions as not_run, and all final identity/count/returned-versus-saved/coverage guards. The sealed positive prepare test retains the exact real input-contract schedule; all environment/runtime calls are mocked. Real wrappers were never invoked and wholeflow-baseline-contract-actual-v01 remains absent.

Preservation uses the prior64336 exact file references and selected direct reviewed/alignment/v11/stopped-run inputs/raw/check/summary/evaluation/report refs. The final record states the deduplicated count. No recursive R or original actual scan was made; the entire stopped run is not claimed rehashed, and inherited complete-folder sets were not newly enumerated. Repeated exact-reference preservation is an operational cost, not a change in guards.

Original stopped run:17 valid,1 invalid,0 unavailable,138 not_run;85 model calls and0 automatic retries. Driver unavailable describes incomplete whole execution, not a newly inferred model transport failure. Historical24/27 matches and3 mismatches remain numeric observations; historical U03 and D11 R3-B remain undetermined. POL05-R1-U01 remains one old proposal-field confirmation only. D02 initial-scope meaning awaits user confirmation; no fixture/input/expectation edit was made. user_final=not_run, approval_expanded=false, M1_complete=false.

No actual model, environment, authentication or probe calls; no preparation/execution, Git, installation or publication. Pending work is independent review, any separately authorized/versioned D02 alignment, and future environment/evaluation work. Local success does not establish model contract compliance or semantic accuracy.
''')
for folder,title in [(proof,'Eight-role proof'),(source,'Runtime source manifest'),(entry,'Sealed wrapper proof'),(r/'wholeflow-dispatch-coupling-local-v06','Bound dispatch coupling proof')]:
    save(folder/'README.md',f'# {title}\n\nSee ../wholeflow-baseline-contract-integration-v01/README.md and result.json for exact sources, proof descriptors and limits. No actual wrapper/model/environment invocation.\n')
owned=[here,proof,source,entry,r/'wholeflow-dispatch-coupling-local-v06',r/'wholeflow-dispatch-coupling-proposal-v06',
    r/'wholeflow-conversation-proposal-v08',r/'wholeflow-controller-proposal-v14',r/'wholeflow-environment-proposal-v12',r/'wholeflow-report-proposal-v09']
# Enumerate only newly owned folders for the new-artifact inventory, never original directories.
inventory=[descriptor(p) for folder in owned for p in folder.rglob('*') if p.is_file()]
inventory.extend(descriptor(r/f'{name}-baseline-contract-wholeflow-v01.mjs') for name in ['prepare','execute'])
save(here/'changed-files.json',{'schema_version':'M1-BASELINE-CONTRACT-NEW-FILES-0.1','files':inventory,
    'scope':'New owned files only; inventory excludes itself. Old artifacts were not copied as new results. Isolated runtime copies are test source snapshots, not production versions.'})
print(json.dumps({'status':result['status'],'result':descriptor(here/'result.json'),'runtime_files':132,'new_suite_counts':[55,3,9,22],'preserved_files':preservation['files'],'new_actual_directory_absent':True}))

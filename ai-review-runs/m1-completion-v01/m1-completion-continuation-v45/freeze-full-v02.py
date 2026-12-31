"""Freeze complete sources, all executable harness bytes, commands and expectations."""
from pathlib import Path
import ast,hashlib,json,sys
C=Path(__file__).resolve().parent;W=C.parents[2];N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01'
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
label=sys.argv[1];assert len(label)==3 and label[0]=='r' and label[1:].isdigit()
contract=doc(N/'runtime/local-check-contract.json')
assert len(contract['node']['names'])==199 and len(contract['python']['names'])==32 and len(contract['cold_cli']['conditions'])==6
anchors={key:pin(N/name) for key,name in [('source_manifest','source-manifest.json'),('prepared_plan','prepared-plan.json'),('profile','profile.json'),('source_inventory','source-files.json')]}
refs={row['record_ref']:row for row in doc(N/'source-manifest.json')['files']}
for row in [*anchors.values(),pin(N/'runtime/local-check-contract.json')]:refs[row['record_ref']]=row
for row in refs.values():assert pin(Path(row['record_ref']))==row
names=['copy-owned-v01.py','build-full-metadata-v01.py','create-collectors-v01.py','collect-local-v01.py','collect-cold-v01.py','assemble-full-proof-v01.py','cold-cli-preload-v01.mjs','python-local-guard-v01.py','proof-and-preparation-v01.mjs','preparation-guard-v01.mjs','freeze-full-v01.py','run-helper-v01.py']
names += ['freeze-full-v02.py','create-freeze-v02.py','focus-fixture-v01.py','extract-focused-red-v01.py','correct-fixture-namespace-v01.py','finish-implementation-v01.py','build-full-metadata-v02.py','create-metadata-v02.py']
helpers={name:pin(C/name) for name in names}
helpers['inherited_no_model_guard']=contract['cold_cli']['guard']
for name in names:
 if name.endswith('.py'):ast.parse((C/name).read_text(encoding='utf-8'))
out=C/f'frozen-{label}';out.mkdir();own=[];helper_snapshots=[]
paths=[N/row['path'] for row in doc(N/'source-files.json')['files']]+[N/'source-files.json']
for index,file in enumerate(sorted(paths)):
 target=out/f'source-{index:03d}{file.suffix}'
 with target.open('xb') as stream:stream.write(file.read_bytes())
 own.append(dict(path=file.relative_to(N).as_posix(),**pin(file),snapshot=pin(target)))
for index,(name,row) in enumerate(helpers.items()):
 file=Path(row['record_ref']);target=out/f'helper-{index:03d}{file.suffix}'
 with target.open('xb') as stream:stream.write(file.read_bytes())
 helper_snapshots.append(dict(name=name,**row,snapshot=pin(target)))
commands=dict(node=contract['node']['command'],python=contract['python']['command'],cold=dict(entrypoints=contract['cold_cli']['entrypoints'],conditions=contract['cold_cli']['conditions'],guard=contract['cold_cli']['guard'],preload=contract['cold_cli']['preload'],run_namespace='task06-cold-g'+str(200+int(label[1:]))+'-{e|p}-{0..2}-<8hex>'),acceptance=['node','--import',Path(contract['cold_cli']['guard']['record_ref']).as_uri(),'--import',(C/'preparation-guard-v01.mjs').as_uri(),str(C/'proof-and-preparation-v01.mjs'),label])
value=dict(schema_version='M1-C45-FULL-FREEZE-0.1',anchors=anchors,local_check_contract=pin(N/'runtime/local-check-contract.json'),source_bindings=list(refs.values()),owned_source_snapshot=own,helpers=helpers,helper_snapshots=helper_snapshots,commands=commands,expected=dict(node_tests=199,python_tests=32,cold_conditions=6,node_failure_receipts=16),counts=dict(owned_sources=len(own),manifest_sources=len(doc(N/'source-manifest.json')['files']),proof_source_bindings=len(refs)),prior_source_baseline=pin(C/'PRESERVATION-BEFORE-v01.json'),current_runtime_observation=pin(C/'CURRENT-RUNTIME-v01.json'),automatic_retries=0,actual_execution_authority=False,old_results_reassigned=False,source_binding_is_not_statement_coverage=True,R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
assert label=='r02'
value.update(previous_failed_freeze=pin(C/'FREEZE-r01.json'),fixture_correction=pin(C/'FIXTURE-CORRECTION-v01.json'),exact_test_diff=pin(C/'FIXTURE-NAMESPACE-DIFF-v01.patch'),focused_red=pin(C/'focus-red-r01/result.json'),focused_green=pin(C/'focus-green-r02/result.json'))
save(C/f'FREEZE-{label}.json',value)
print(json.dumps(dict(freeze=pin(C/f'FREEZE-{label}.json'),counts=value['counts'],expected=value['expected'])))

"""Bind actual frozen results without generating or normalizing test outcomes."""
from pathlib import Path
import hashlib,json,sys
W=Path(r'<WORKSPACE>');N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-runtime-proof-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v45'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
label=sys.argv[1];assert len(label)==3 and label[0]=='r' and label[1:].isdigit()
freeze=doc(C/f'FREEZE-{label}.json');contract=doc(N/'runtime/local-check-contract.json')
for ref in freeze['source_bindings']+list(freeze['helpers'].values()):assert pin(Path(ref['record_ref']))==ref
node=C/f'full-{label}-all';result=doc(node/'result.json');plan=doc(node/'plan.json');python=C/f'full-{label}-python';cold=C/f'cold-{label}'
assert result['exit_code']==0 and result['source_unchanged'] and result['counts']==dict(tests=199,**{'pass':199},fail=0,cancelled=0,skipped=0,todo=0)
assert doc(python/'result.json')['exit_code']==0 and doc(python/'result.json')['counts']==dict(tests=32,**{'pass':32},fail=0,errors=0,skipped=0)
assert doc(cold/'result.json')['counts']==dict(conditions=6,**{'pass':6},fail=0)
for completed in [result,doc(python/'result.json'),doc(cold/'result.json')]:
 assert completed['source_unchanged'] and completed['helpers_unchanged'] and completed['call_counts_verified']
 assert all(completed[key]==0 for key in ['actual_model_calls','actual_probe_calls','actual_auth_reads','automatic_retries'])
assert plan['source_bindings']==freeze['source_bindings']
raw=(node/'stdout.log').read_bytes();start=raw.index(b'TAP version 13');assert raw.find(b'TAP version 13',start+1)==-1
receipts=[json.loads(line) for line in raw.splitlines() if line.startswith(b'{')];assert len(receipts)==16 and all(r['status']=='failed_execution_wrapper' for r in receipts)
out=C/f'proof-{label}';out.mkdir()
with (out/'stdout.tap').open('xb') as f:f.write(raw[start:])
summary=dict(status='passed',exit_code=result['exit_code'],counts=result['counts'],source_unchanged=result['source_unchanged'],actual_model_calls=0,actual_probe_calls=0,actual_auth_reads=0,artifacts={'plan.json':pin(node/'plan.json'),'stdout.tap':pin(out/'stdout.tap')},raw_stdout=pin(node/'stdout.log'),stderr=pin(node/'stderr.log'),tap_segment=dict(start=start,end=len(raw),receipts=len(receipts)),guards=result['guards'],original_raw_stdout_unchanged=True,derived_tap_view_is_exact_byte_slice=True,unique_test_processes=1)
save(out/'node-summary.json',summary)
roles=['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'];groups={role:[] for role in roles}
for ref in doc(N/'source-manifest.json')['files']:
 path=ref['record_ref'].lower().replace('\\','/')
 role='accounting' if 'accounting' in path else 'dispatch_factory' if 'factory' in path else 'dispatch_coupling' if '/wiring/' in path or 'slot-binding' in path else 'controller' if '/controller/' in path or 'control-restoration' in path else 'conversation' if 'conversation' in path or '/f01/' in path or '/session' in path else 'dispatch' if 'dispatch' in path or 'transport' in path else 'environment' if '/runtime/' in path or '/entrypoint/' in path or '/environment' in path or 'preflight' in path else 'inspection'
 groups[role].append(ref)
assert all(groups.values())
limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
proof=dict(schema_version='M1-WHOLEFLOW-LOCAL-PROOF-0.1',phase='final',source_manifest=freeze['anchors']['source_manifest'],anchors=freeze['anchors'],local_check_contract=freeze['local_check_contract'],checks=[dict(role=role,plan=pin(node/'plan.json'),summary=pin(out/'node-summary.json'),stdout=pin(out/'stdout.tap'),covered_sources=groups[role]) for role in roles],typed_checks=dict(python=pin(python/'result.json'),cold_cli=pin(cold/'result.json')),actual_model_calls=0,actual_probe_calls=0,actual_auth_reads=0,actual_execution_authority=False,automatic_retries=0,scope='One executed final Node suite serves all eight source-binding roles. Python and six actual expected-failure CLI processes remain separately typed; source binding is not statement coverage.',**limits)
save(out/'local-proof.json',proof)
inputs=doc(N/'runtime/preparation-inputs.json');selection=doc(Path(inputs['runtime_selection']['record_ref']));binary=Path(selection['executable']).read_bytes();digest=hashlib.sha256(binary).hexdigest();assert digest==selection['sha256']
runtime=dict(schema_version='M1-LOCAL-RUNTIME-READ-0.1',runtime_selection=inputs['runtime_selection'],executable=selection['executable'],sha256=digest,bytes=len(binary),executable_invoked=False,authorization_read=False,environment_or_transport_probe=False,actual_execution_authority=False,scope='Local selected binary bytes only, no environment/transport/authentication probe',**limits)
save(out/'runtime-read.json',runtime)
save(out/'evidence-binding.json',dict(schema_version='M1-MEANING-READINESS-BINDING-0.1',**freeze['anchors'],local_proof=pin(out/'local-proof.json'),runtime_evidence=pin(out/'runtime-read.json'),actual_execution_authority=False,automatic_retries=0,**limits))
print(json.dumps(dict(proof=pin(out/'local-proof.json'),evidence_binding=pin(out/'evidence-binding.json'),runtime_read=pin(out/'runtime-read.json'),role_bindings={role:len(values) for role,values in groups.items()},unique_node_tests=199,python_tests=32,cold_conditions=6,receipts=len(receipts))))

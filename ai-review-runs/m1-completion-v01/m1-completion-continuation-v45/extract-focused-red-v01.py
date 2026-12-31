"""Index the already executed r01 failure; this is not another test invocation."""
from pathlib import Path
import hashlib,json
C=Path(__file__).resolve().parent;source=C/'full-r01-all'
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(file):return json.loads(file.read_text(encoding='utf-8'))
def save(file,value):
 with file.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
result=doc(source/'result.json');assert result['exit_code']==1 and result['source_unchanged'] and result['helpers_unchanged']
name='Task4 checker tables are absent from every existing model-facing source'
raw=(source/'stdout.log').read_bytes();marker=('# Subtest: '+name).encode('utf-8');start=raw.index(marker);end=raw.index(b'# Subtest:',start+len(marker));view=raw[start:end]
assert b'not ok 72 - '+name.encode('utf-8') in view
assert b"Cannot read properties of undefined (reading 'snapshot')" in view
inventory_name='Task 7 inventory is exact and separates source closure from execution authority'
second_start=raw.index(('# Subtest: '+inventory_name).encode('utf-8'));second_end=raw.index(b'# Subtest:',second_start+12);second_view=raw[second_start:second_end]
assert b'not ok 146 - '+inventory_name.encode('utf-8') in second_view
assert b'c45_current_runtime_full_local_contract' in second_view and b'task07_final_source_and_inactive_readiness' in second_view
out=C/'focus-red-r01';out.mkdir()
with (out/'stdout.log').open('xb') as stream:stream.write(view)
with (out/'inventory.tap').open('xb') as stream:stream.write(second_view)
with (out/'stderr.log').open('xb') as stream:stream.write((source/'stderr.log').read_bytes())
save(out/'plan.json',dict(kind='derived_exact_failed_named_test_slice',new_process_invocations=0,original_plan=pin(source/'plan.json'),original_result=pin(source/'result.json'),original_stdout=pin(source/'stdout.log'),byte_range=dict(start=start,end=end),expected_name=name,prelaunch_freeze=pin(C/'FREEZE-r01.json'),extractor=pin(Path(__file__))))
save(out/'result.json',dict(kind='derived_exact_failed_named_test_slices',new_process_invocations=0,original_exit_code=result['exit_code'],original_counts=result['counts'],named_test_status='failed',original_stdout=pin(source/'stdout.log'),byte_range=dict(start=start,end=end),second_failure=dict(name=inventory_name,byte_range=dict(start=second_start,end=second_end),view=pin(out/'inventory.tap')),plan=pin(out/'plan.json'),stdout=pin(out/'stdout.log'),stderr=pin(out/'stderr.log'),guard=next(row for row in result['guards'] if row['record_ref'].endswith('task04-no-model-guard.json')),raw_slice_exact=True,automatic_retries=0))
print(json.dumps(dict(extracted_name=name,start=start,end=end,new_process_invocations=0)))

"""Preserve the second raw failure and adapt only the independent test expectation."""
from pathlib import Path
import json
from dependencies import descriptor, preserved

here = Path(__file__).resolve().parent
proof = here / 'proof-002'
summary = json.loads((proof / 'summary.json').read_text('utf8'))
assert summary['status'] == 'failed' and summary['counts']['pass'] == 54 and summary['counts']['fail'] == 1
test = here / 'tests/conversations.test.mjs'
snapshot = next(item for item in json.loads((proof / 'source-snapshot.json').read_text('utf8')) if item['original']['record_ref'] == str(test))
assert descriptor(test) == snapshot['original']
assert test.read_bytes() == Path(snapshot['snapshot']['record_ref']).read_bytes()

def dump(name, value):
    with (here / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

folders = [here / 'proof-001', proof, here / 'fixtures']
paths = sorted(p for folder in folders for p in folder.rglob('*') if p.is_file())
dump('failure-preservation-before-v02.json', {'files': [descriptor(p) for p in paths],
    'complete_folders': [str(here / 'proof-001'), str(proof)],
    'note': 'Two failed proofs and all existing generated fixtures remain untouched; only new fixture directories may be added.'})
before = descriptor(test)
text = test.read_text('utf8')
old = " const generated=seen.find(v=>v.role==='n05_generation').input;assert.deepEqual(semantic.sources,generated.sources);assert.deepEqual(semantic.n05_input.accepted_request,generated.accepted_request);"
new = """ const generated=seen.find(v=>v.role==='n05_generation').input;assert.deepEqual(semantic.sources,generated.sources);
 const original=JSON.parse(readArtifact(connected.run.result.provenance.model_input,{roots:[f.dir]}));
 assert.deepEqual(original.accepted_request,generated.accepted_request);
 assert.equal(original.accepted_request.request_id,generated.request_identity.request_id);
 assert.equal(original.accepted_request.turn_id,generated.request_identity.turn_id);
 const expected=structuredClone(original.accepted_request);delete expected.request_id;delete expected.turn_id;
 assert.deepEqual(semantic.n05_input.accepted_request,expected);
 assert.equal(semantic.n05_input.accepted_request.request_id,undefined);assert.equal(semantic.n05_input.accepted_request.turn_id,undefined);"""
assert text.count(old) == 1
test.write_text(text.replace(old, new), encoding='utf8', newline='\n')
dump('projection-expectation-correction.json', {'status': 'test_expectation_adapted_pending_proof_003',
    'failed_proof': descriptor(proof / 'summary.json'), 'failed_raw': descriptor(proof / 'stdout.tap'),
    'before': before, 'preserved_before_bytes': snapshot['snapshot'], 'after': descriptor(test),
    'reason': 'The previous assertion required execution IDs in the new model view. Its independent expected copy now removes exactly those two IDs; original saved input IDs and every other accepted request field remain checked.',
    'product_code_changed': False, 'test_cases_added_removed_or_skipped': 0, 'actual_model_calls': 0})
assert preserved(json.loads((here / 'failure-preservation-before-v02.json').read_text('utf8')))['status'] == 'passed'
print(json.dumps({'corrected_assertion': 1, 'preserved_failed_files': len(paths), 'actual_model_calls': 0}))

"""Preserve proof-001, then create the explicitly authorized two-file policy boundary adapter."""
from pathlib import Path
import json
import re
from dependencies import descriptor, preserved

here = Path(__file__).resolve().parent
r = here.parent
local = r / 'wholeflow-n05-policy-runtime-local-v01'
target = r / 'wholeflow-n05-policy-runtime-proposal-v01'
assert not target.exists()
cases = json.loads((local / 'boundary-cases.json').read_text('utf8'))
assert cases['expected_tests'] == len(cases['tests']) == 11
failed = here / 'proof-001'
summary = json.loads((failed / 'summary.json').read_text('utf8'))
assert summary['status'] == 'failed' and summary['counts']['pass'] == 50 and summary['counts']['fail'] == 5
assert summary['source_unchanged']
for item in json.loads((failed / 'source-snapshot.json').read_text('utf8')):
    assert descriptor(item['original']['record_ref']) == item['original']
    assert descriptor(item['snapshot']['record_ref']) == item['snapshot']
    assert Path(item['original']['record_ref']).read_bytes() == Path(item['snapshot']['record_ref']).read_bytes()

def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)

def dump(path, value):
    put(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')

failed_files = sorted(p for folder in [failed, here / 'fixtures'] for p in folder.rglob('*') if p.is_file())
dump(here / 'failure-preservation-before.json', {'files': [descriptor(p) for p in failed_files],
    'complete_folders': [str(failed)], 'failed_proof': descriptor(failed / 'summary.json'),
    'note': 'Complete failed proof and every raw fixture file from its one execution; future fixture directories may only be added.'})
source = r / 'general-m07-candidate-proposal-v02/candidate/src'
semantic_original = source / 'semantic.mjs'
semantic = semantic_original.read_text('utf8')
semantic = re.sub(r"(['\"])\./([^'\"]+)\1", lambda m: m[1] + '../general-m07-candidate-proposal-v02/candidate/src/' + m[2] + m[1], semantic)
semantic = "import {prepareMeaningPayload, POLICY_VERSION} from '../d07-meaning-policy-v03/index.mjs';\n" + semantic
before = "    const blindInput=clone(input),blindOutput=clone(output);delete blindInput.request_identity;delete blindInput.source_binding;delete blindOutput.request_identity;delete blindOutput.input_sha256;\n    requireThat(equal(data.n05_input,blindInput)&&equal(data.actual_response,blindOutput)&&equal(data.sources,input.sources),'의미 대조 원입력 내용/대상 불일치');"
after = "    requireThat(req.policy_version===POLICY_VERSION,'의미 대조 정책 버전 불일치');\n    requireThat(equal(data,prepareMeaningPayload({input,output})),'의미 대조 원입력 내용/대상 불일치');"
assert semantic.count(before) == 1
semantic = semantic.replace(before, after)
put(target / 'semantic.mjs', semantic)
workflow_original = source / 'workflow-core.mjs'
workflow = workflow_original.read_text('utf8')
workflow = re.sub(r"(['\"])\./([^'\"]+)\1", lambda m: m[1] + '../general-m07-candidate-proposal-v02/candidate/src/' + m[2] + m[1], workflow)
workflow = workflow.replace("'../general-m07-candidate-proposal-v02/candidate/src/semantic.mjs'", "'./semantic.mjs'")
workflow = workflow.replace("new URL('../prompts/review.txt'", "new URL('../general-m07-candidate-proposal-v02/candidate/prompts/review.txt'")
workflow += "\nexport function runLiveReview(options){\n if(!['live','simulation'].includes(options.executionMode))throw new TypeError('Explicit live or simulation executionMode required');\n return runReviewCore(options);\n}\n"
put(target / 'workflow.mjs', workflow)
conversation = r / 'wholeflow-conversation-proposal-v05/conversations.mjs'
original_conversation = descriptor(conversation)
text = conversation.read_text('utf8')
old = "'../general-m07-candidate-proposal-v02/candidate/src/live-workflow.mjs'"
assert text.count(old) == 1
conversation.write_text(text.replace(old, "'../wholeflow-n05-policy-runtime-proposal-v01/workflow.mjs'"), encoding='utf8', newline='\n')
provider = r / 'wholeflow-n05-meaning-proposal-v02/provider.mjs'
original_provider = descriptor(provider)
text = provider.read_text('utf8')
old = "blind_fields:['input.request_identity','input.source_binding','output.request_identity','output.input_sha256']"
new = "blind_fields:['input.request_identity','input.source_binding','input.upstream_review.ai.request_record','input.upstream_review.ai.response_record','input.upstream_review.ai.subject_sha256','input.upstream_review.user_final.record','input.upstream_review.user_final.subject_sha256','input.accepted_request.request_id','input.accepted_request.turn_id','output.request_identity','output.input_sha256']"
assert text.count(old) == 1
provider.write_text(text.replace(old, new), encoding='utf8', newline='\n')
dump(here / 'runtime-adapter-correction.json', {'status': 'code_corrected_pending_fixed_proof_002',
    'reason': 'Original core manually reconstructs the old model view; POLv03 excludes seven additional execution metadata fields.',
    'failed_proof': descriptor(failed / 'summary.json'), 'failed_raw': descriptor(failed / 'stdout.tap'),
    'failed_source_snapshot': descriptor(failed / 'source-snapshot.json'),
    'boundary_cases_frozen_before_changes': descriptor(local / 'boundary-cases.json'),
    'new_adapter_files': [{'original': descriptor(semantic_original), 'new': descriptor(target / 'semantic.mjs')},
                          {'original': descriptor(workflow_original), 'new': descriptor(target / 'workflow.mjs')}],
    'changed_owned_files': [{'before': original_conversation, 'after': descriptor(conversation)},
                            {'before': original_provider, 'after': descriptor(provider)}],
    'formal09_covers_original_core_only': True, 'actual_model_calls': 0})
dump(here / 'production-map-v02.json', [
    {**item, 'new': descriptor(item['new']['record_ref'])}
    for item in json.loads((here / 'production-map.json').read_text('utf8'))] + [
    {'original': descriptor(semantic_original), 'new': descriptor(target / 'semantic.mjs'), 'scope': 'POLv03 exact model view adoption boundary'},
    {'original': descriptor(workflow_original), 'new': descriptor(target / 'workflow.mjs'), 'scope': 'Explicit unchanged workflow with new semantic import and unchanged live mode guard'}])
assert preserved(json.loads((here / 'failure-preservation-before.json').read_text('utf8')))['status'] == 'passed'
print(json.dumps({'new_adapter_files': 2, 'total_product_files': 14, 'failed_files_preserved': len(failed_files), 'boundary_cases': 11, 'actual_model_calls': 0}))

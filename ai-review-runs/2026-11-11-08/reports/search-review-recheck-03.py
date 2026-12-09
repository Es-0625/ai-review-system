"""Assert concrete reviewed fixes without rerunning any comparison dataset."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'service/doc_service/search_intent.py'
before_hash = hashlib.sha256(source.read_bytes()).hexdigest()
buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    runpy.run_path(str(ROOT / 'reports/search-review-probe-01.py'), run_name='__main__')
observed = json.loads(buffer.getvalue())
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain

old = json.loads((ROOT / 'reports/search-review-recheck-02.json').read_text(encoding='utf-8'))
extra = {}
for name, item in old['additional_probes'].items():
    result = explain(item['query'], {'text': item['text'], 'metadata': {'title': item['text'].splitlines()[0], 'category': '업무', 'tags': []}})
    extra[name] = {'score': result['score'], 'state': result['state'], 'time': result['time'], 'constraints': result['query_constraints']}

for name in ('approval_future_heading', 'approval_contradicted_body', 'payment_future_heading', 'payment_future_body', 'same_clause_other_action', 'regex_name_boundary'):
    assert observed['semantic'][name]['state']['status'] != 'supported', name
assert observed['semantic']['partial_all']['state']['status'] == 'contradicted'
assert observed['semantic']['nonnegative_completion']['state']['status'] == 'supported'
for name in ('question_done', 'question_pending'):
    assert observed['semantic'][name]['constraints']['state'] is None
for name in ('foreign_event_date', 'future_event_date', 'year_not_matched'):
    assert observed['semantic'][name]['time']['status'] == 'contradicted', name
assert observed['semantic']['same_event_date']['time']['status'] == 'supported'
assert all(item['restore']['ok'] for item in observed['service'].values())
assert observed['body_duplicate_role_window'][0]['score'] == observed['body_duplicate_role_window'][1]['score']
assert len(set(observed['duplicate_same_evidence_scores'])) == len(set(observed['normalization_scores'])) == 1
assert extra['approval_topic_is_not_assertion']['state']['status'] != 'supported'
for name in ('completion_percentage', 'completion_target'):
    assert extra[name]['state']['status'] != 'supported', name
assert extra['cross_year_binding']['time']['status'] == 'contradicted'
assert extra['matching_year_binding']['time']['status'] == 'supported'
assert before_hash == hashlib.sha256(source.read_bytes()).hexdigest()

output = {
    'status': 'reviewed_concrete_fixes_passed', 'source_sha256': observed['source_sha256'],
    'initial_semantic_recheck': {name: {'score': item['score'], 'state': item['state']['status'], 'time': item['time']['status']}
                               for name, item in observed['semantic'].items()},
    'restore_success': {mode: item['restore']['ok'] for mode, item in observed['service'].items()},
    'repeated_heading_scores': [item['score'] for item in observed['body_duplicate_role_window']],
    'additional_rechecks': extra,
    'limit': 'Mixed approvals across different objects remain a document-role limitation; no universal semantic claim.',
}
with (ROOT / 'reports/search-review-recheck-03.json').open('x', encoding='utf-8') as file:
    json.dump(output, file, ensure_ascii=False, indent=2)
    file.write('\n')
print(json.dumps(output, ensure_ascii=False, indent=2))

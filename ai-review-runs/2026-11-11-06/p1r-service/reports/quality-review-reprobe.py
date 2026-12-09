"""Focused independent Q-01 recheck; preserves all initial review evidence."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from doc_service.dispatcher import Service

ASSETS = ROOT.parent / 'bundle' / 'assets'
INITIAL = ROOT / 'reports' / 'quality-review-probes.json'
INITIAL_REPORT = ROOT / 'reports' / 'quality-review.md'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def request(identifier, op, args):
    return {'request_id': identifier, 'token': 'synthetic-P01-token', 'op': op, 'args': args}


def encode_requests(requests, ascii_only=True):
    return ''.join(json.dumps(r, ensure_ascii=ascii_only) + '\n' for r in requests).encode('utf-8')


def invoke(payload, check_state=False):
    with tempfile.TemporaryDirectory(prefix='p1r-quality-recheck-') as directory:
        command = [sys.executable, '-B', '-X', 'utf8', '-m', 'doc_service',
                   '--assets', str(ASSETS), '--state-dir', directory]
        completed = subprocess.run(command, cwd=ROOT, input=payload, capture_output=True, timeout=30)
        result = {'exit_code': completed.returncode,
                  'responses': [json.loads(line) for line in completed.stdout.splitlines()],
                  'stderr': completed.stderr.decode('utf-8')}
        if check_state:
            service = Service(ASSETS, directory)
            try:
                doc = service.repo.get_document('P01', 'D001')
                result['persisted'] = {'version': doc['version'], 'metadata': doc['metadata'],
                                       'history': service.repo.rows('history'),
                                       'request_ids': [row[0] for row in service.repo.connection.execute('SELECT request_id FROM requests ORDER BY rowid')]}
            finally:
                service.close()
        return result


before = {p.name: digest(p) for p in (INITIAL, INITIAL_REPORT)}
source_before = {p.name: digest(p) for p in sorted((ROOT / 'doc_service').glob('*.py'))}
initial = json.loads(INITIAL.read_text(encoding='utf-8'))
original_bytes = initial['unicode_transport']['input_utf8'].encode('utf-8')
results = {}
results['identical_original_input'] = invoke(original_bytes)
first = results['identical_original_input']
first['passed'] = first['exit_code'] == 2 and not first['responses'] and first['stderr'].strip() == 'ENVELOPE_ERROR: malformed JSON request'
prefix = request('valid-first', 'list', {})
results['valid_prefix_then_original'] = invoke(encode_requests([prefix]) + original_bytes)
second = results['valid_prefix_then_original']
second['passed'] = (second['exit_code'] == 2 and len(second['responses']) == 1
                    and second['responses'][0]['request_id'] == 'valid-first'
                    and second['responses'][0]['ok'] and 'Traceback' not in second['stderr'])

setup = [request('ingest', 'ingest', {'path': 'assets/pdf/D001.pdf', 'client_document_id': 'D001'}),
         request('process', 'process', {'doc_id': 'D001', 'expected_version': 1})]
for label, changed in [('nested_title', {'title': '\udfff'}),
                       ('nested_tags', {'tags': ['safe', '\ud800']}),
                       ('nested_key', {'\ud800': 'bad-key'})]:
    bad = request('bad-edit', 'edit', {'doc_id': 'D001', 'expected_version': 1, **changed})
    after = request('must-not-run', 'edit', {'doc_id': 'D001', 'expected_version': 1, 'title': 'must not commit'})
    result = invoke(encode_requests([*setup, bad, after]), check_state=True)
    result['passed'] = (result['exit_code'] == 2 and len(result['responses']) == 2
                        and all(response['ok'] for response in result['responses'])
                        and 'Traceback' not in result['stderr']
                        and result['persisted']['version'] == 1
                        and result['persisted']['metadata'] == result['responses'][-1]['data']['metadata']
                        and result['persisted']['history'] == []
                        and result['persisted']['request_ids'] == ['ingest', 'process'])
    results[label] = result

for ascii_only in (True, False):
    edit = request('정상😀', 'edit', {'doc_id': 'D001', 'expected_version': 1,
                                   'title': '정상 한글 😀', 'tags': ['쌍💡']})
    result = invoke(encode_requests([*setup, edit], ascii_only=ascii_only), check_state=True)
    result['passed'] = (result['exit_code'] == 0 and not result['stderr']
                        and len(result['responses']) == 3 and all(r['ok'] for r in result['responses'])
                        and result['responses'][-1]['request_id'] == '정상😀'
                        and result['persisted']['version'] == 2
                        and result['persisted']['metadata']['title'] == '정상 한글 😀'
                        and result['persisted']['metadata']['tags'] == ['쌍💡'])
    results['valid_escaped_pairs' if ascii_only else 'valid_literal_utf8'] = result

report = {'cases': results, 'all_passed': all(r['passed'] for r in results.values()),
          'initial_evidence_sha256': before,
          'initial_evidence_unchanged': before == {p.name: digest(p) for p in (INITIAL, INITIAL_REPORT)},
          'production_sha256': source_before,
          'production_unchanged_during_recheck': source_before == {p.name: digest(p) for p in sorted((ROOT / 'doc_service').glob('*.py'))}}
with (ROOT / 'reports' / 'quality-review-reprobe.json').open('x', encoding='utf-8') as stream:
    json.dump(report, stream, ensure_ascii=True, indent=2)
print(json.dumps({'all_passed': report['all_passed'], 'cases': {k: v['passed'] for k, v in results.items()},
                  'initial_evidence_unchanged': report['initial_evidence_unchanged'],
                  'production_unchanged_during_recheck': report['production_unchanged_during_recheck']}))
raise SystemExit(0 if report['all_passed'] and report['initial_evidence_unchanged'] and report['production_unchanged_during_recheck'] else 1)

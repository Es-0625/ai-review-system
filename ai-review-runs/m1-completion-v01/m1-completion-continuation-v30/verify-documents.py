from pathlib import Path
import hashlib, json, re

H = Path(__file__).resolve().parent
W = H.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-local-v01'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
result = read(H / 'results-v01.json')
version = result['final_test_version']
assert re.fullmatch('v[0-9]{2}', version)
tests = read(H / ('source-verification-' + version + '.json'))
before = read(H / 'preservation-result-v01.json')
baseline = read(H / 'baseline-result-v01.json')
assert tests['status'] == before['status'] == 'passed'
assert result['status'] == 'passed_local_connection_only'
assert result['local_checks']['tests'] == tests['counts']['tests'] == tests['counts']['pass']
assert result['local_checks']['failed'] == tests['counts']['fail'] == 0
assert result['actual_model_calls'] == result['actual_probe_calls'] == 0
assert result['semantic_accuracy'] == 'not_evaluated'
assert result['live_execution_authority'] is False
assert baseline['checks'] == baseline['passed'] == 19
assert result['preserved_original_records'] == before['original_records_checked'] == 882
manifest = read(H / ('source-manifest-' + version + '.json'))
current_sources = {str(p.resolve()) for p in N.rglob('*') if p.is_file() and 'local-checks' not in p.relative_to(N).parts and '__pycache__' not in p.parts}
assert current_sources == {item['record_ref'] for item in manifest['files']}
for item in manifest['files']:
    data = Path(item['record_ref']).read_bytes()
    assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256']
documents = [H / 'PLAN-v01.md', H / 'RESULT.md', H / 'REVIEW-v01.md', H.parent / 'START-HERE-v129.md', N / 'README.md']
links = 0
for document in documents:
    body = document.read_text(encoding='utf-8')
    assert not re.search(r'\b(?:TBD|TODO)\b', body), str(document)
    for raw in re.findall(r'\]\(([^)]+)\)', body):
        target = raw.strip().strip('<>')
        if re.match(r'^(?:https?://|mailto:|#)', target):
            continue
        target = re.sub(r':\d+$', '', target.split('#', 1)[0])
        resolved = (document.parent / target).resolve()
        resolved.relative_to(W)
        assert resolved.exists(), str(resolved)
        links += 1
for key, expected in [('R3_B','undetermined'),('user_final','not_run'),('approval_expanded',False),('M1_complete',False),('closed_trial_resume',False)]:
    assert result[key] == expected
output = {'status': 'passed', 'documents_checked': len(documents), 'local_links_checked': links,
          'source_identity_matches_final_test': True, 'counts_match_test_and_preservation_records': True,
          'actual_model_evaluation': 'not_run', 'semantic_accuracy': 'not_evaluated',
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False}
with (H / 'document-verification-v01.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(output, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps(output))

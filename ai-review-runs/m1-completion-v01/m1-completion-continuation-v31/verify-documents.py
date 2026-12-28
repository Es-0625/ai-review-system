"""Cross-check result counts, inactive execution state, source identity and MD links."""
from pathlib import Path
import hashlib, json, os, re

H = Path(__file__).resolve().parent
W = H.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
result = read(H / 'results-v01.json')
version = result['final_test_version']
assert re.fullmatch('v[0-9]{2}', version)
tests = read(H / ('source-verification-' + version + '.json'))
preserved = read(H / 'preservation-result-v01.json')
prepared = read(H / 'preparation-verification-v01.json')
assert tests['status'] == preserved['status'] == 'passed'
assert result['status'] == 'passed_local_connection_only'
assert result['local_checks'] == tests['counts']
assert result['local_checks']['tests'] == result['local_checks']['pass'] > 0
assert all(result['local_checks'][k] == 0 for k in ['fail','cancelled','skipped','todo'])
assert result['actual_model_calls'] == result['actual_probe_calls'] == 0
assert result['semantic_accuracy'] == 'not_evaluated' and result['live_execution_authority'] is False
assert result['preserved_original_records'] == preserved['original_records_checked'] == 931
assert result['changed_original_sources'] == preserved['changed_original_sources'] == 0
assert prepared['status'] == 'passed_inactive_preparation'
assert prepared['evaluation_action'] == prepared['probe_action'] == 'pause'
assert prepared['evaluation_authorized'] is prepared['probe_authorized'] is False
assert prepared['environment_status'] == 'unavailable' and prepared['probe_status'] == 'not_run'

def verify(d):
    raw = Path(d['record_ref']).read_bytes()
    assert len(raw) == d['bytes'] and hashlib.sha256(raw).hexdigest() == d['sha256'], d['record_ref']

manifest = read(H / ('source-manifest-' + version + '.json'))
current = set()
for root, dirs, files in os.walk(N):
    dirs[:] = [d for d in dirs if d not in ['local-checks','__pycache__'] and not d.startswith('prepared-')]
    current.update(str((Path(root) / n).resolve()) for n in files)
assert current == {d['record_ref'] for d in manifest['files']}
for d in [*manifest['files'], manifest['guard'], manifest['execution_closure']]:
    verify(d)
for d in read(Path(manifest['execution_closure']['record_ref']))['files']:
    verify(d)
for d in [prepared['source_manifest'], prepared['local_proof'], prepared['preparation'], *prepared['controls'].values()]:
    verify(d)
for d in prepared['controls'].values():
    c = read(Path(d['record_ref']))
    assert c['action'] == 'pause' and c['authorized'] is False and c['grant'] is None
p = read(Path(prepared['preparation']['record_ref']))
assert not Path(p['run_directory']).exists() and not Path(p['probe_directory']).exists()
scenario = result['full_synthetic_scenario']
assert scenario == tests['full_scenario'] and tests['full_scenario_verified']
assert scenario['observations'] == scenario['valid'] == 57
assert scenario['accounting']['simulated_dispatch_count'] == 84
assert scenario['accounting']['host_assessment_count'] == 57
for name in ['error_detection','normal_preservation']:
    assert scenario['calibration'][name]['numerator'] == scenario['calibration'][name]['denominator'] == 15
assert scenario['generation']['all_condition_pass']['numerator'] == 27
assert scenario['repeat_consistency']['calibration']['numerator'] == 10
assert scenario['repeat_consistency']['generation']['numerator'] == 9
assert scenario['complete_passing_contrasts'] == 6
documents = [H/'PLAN-v01.md', H/'EXECUTION-ORDER-v01.md', H/'RESULT.md', H/'REVIEW-v01.md',
             H.parent/'START-HERE-v130.md', N/'README.md', N/'HOST-ASSESSMENT.md']
links = 0
for document in documents:
    body = document.read_text(encoding='utf-8')
    assert not re.search(r'\b(?:TBD|TODO)\b', body), str(document)
    for raw in re.findall(r'\]\(([^)]+)\)', body):
        target = raw.strip().strip('<>')
        if re.match(r'^(?:https?://|mailto:|#)', target):
            continue
        target = re.sub(r':\d+$', '', target.split('#',1)[0])
        resolved = (document.parent / target).resolve()
        resolved.relative_to(W)
        assert resolved.exists(), str(resolved)
        links += 1
for key, expected in [('R3_B','undetermined'),('user_final','not_run'),('approval_expanded',False),('M1_complete',False),('closed_trial_resume',False)]:
    assert result[key] == prepared[key] == expected
output = {'status':'passed', 'documents_checked':len(documents), 'local_links_checked':links,
          'source_identity_matches_final_test':True, 'counts_match_test_and_preservation_records':True,
          'fresh_preparation_inactive':True, 'actual_model_evaluation':'not_run', 'semantic_accuracy':'not_evaluated',
          'R3_B':'undetermined', 'user_final':'not_run', 'approval_expanded':False, 'M1_complete':False}
with (H/'document-verification-v01.json').open('x',encoding='utf-8',newline='\n') as f:
    json.dump(output,f,ensure_ascii=False,indent=2)
    f.write('\n')
print(json.dumps(output))

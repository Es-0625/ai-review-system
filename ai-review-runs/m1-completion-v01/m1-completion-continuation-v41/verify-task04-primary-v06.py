"""Fresh saved-evidence verification of Task4 after its independent review fixes."""
from pathlib import Path
import hashlib
import json
import re
import sys

C = Path(__file__).resolve().parent
W = C.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01'
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def pin(p):
    p = Path(p).resolve(); raw = p.read_bytes()
    return {'record_ref': str(p), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
def verify(ref, at=None):
    found = pin(at or ref['record_ref'])
    assert all(found[k] == ref[k] for k in ['sha256', 'bytes']), found['record_ref']
    return found
def table(rows): return {x['record_ref']: (x['sha256'], x['bytes']) for x in rows}
def raw_run(ref, expected):
    r = read(verify(ref)['record_ref'])
    raw = Path(verify(r['stdout'])['record_ref']).read_text(encoding='utf-8'); verify(r['stderr'])
    counts = {k: int(v) for k, v in re.findall(r'^# (tests|pass|fail|cancelled|skipped|todo) (\d+)\s*$', raw, re.M)}
    assert counts == r['counts'] and tuple(counts[k] for k in ['tests', 'pass', 'fail']) == expected
    assert all(counts[k] == 0 for k in ['cancelled', 'skipped', 'todo'])
    assert r['exit_code'] == (1 if counts['fail'] else 0) and r['stderr']['bytes'] == 0
    assert len(re.findall(r'^ok \d+ - ', raw, re.M)) == counts['pass']
    assert len(re.findall(r'^not ok \d+ - ', raw, re.M)) == counts['fail']
    for gref in r.get('guards', [r.get('guard')]):
        assert gref is not None
        g = read(verify(gref)['record_ref']); assert g['forbidden_attempts'] == []
        assert all(g[k] == 0 for k in ['actual_model_calls', 'probe_calls', 'automatic_retries'])
    for source in r['source_snapshot']: verify(source, source['snapshot'])
    return r

invariants = {'actual_model_calls': 0, 'probe_calls': 0, 'automatic_retries': 0,
              'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
              'M1_complete': False, 'closed_trial_resume': False}
result = {'schema_version': 'M1-TASK04-PRIMARY-VERIFICATION-0.6', 'status': 'failed',
          'verification_method': 'Fresh raw-proof, source and preservation checks; no duplicate test execution',
          'prior_test_suite_rerun': False, **invariants}
try:
    histories = [
        ('v01', {'task04-red-001': (18, 1, 17), 'task04-green-001': (18, 18, 0), 'task04-red-002': (23, 20, 3), 'task04-green-002': (23, 23, 0), 'task04-green-003': (87, 87, 0)}),
        ('v02', {'task04-fix-red-001': (32, 23, 9), 'task04-fix-red-002': (33, 23, 10), 'task04-fix-green-001': (33, 33, 0), 'task04-fix-green-002': (97, 97, 0)}),
        ('v03', {'task04-quality-red-001': (41, 34, 7), 'task04-quality-green-001': (41, 41, 0), 'task04-quality-green-002': (105, 105, 0)})]
    checked_runs = {}
    cumulative_expected = {}
    for version, expected in histories:
        h = read(C / ('TASK04-PINS-' + version + '.json'))
        for ref in h['documents_and_helpers']: verify(ref)
        for ref in h['dependencies']: verify(ref)
        cumulative_expected.update(expected)
        expected_manifest = cumulative_expected if version == 'v03' else expected
        assert {r['label'] for r in h['runs']} == set(expected_manifest)
        for entry in h['runs']:
            checked = raw_run(entry['result'], expected_manifest[entry['label']])
            record = {'label': entry['label'], 'result': entry['result'], 'counts': checked['counts']}
            if entry['label'] in checked_runs: assert checked_runs[entry['label']] == record
            checked_runs[entry['label']] = record
    handoff = h
    assert handoff['schema_version'] == 'M1-TASK04-PINS-0.3'
    self_review = read(C / 'TASK04-SELF-REVIEW-v03.json')
    assert handoff['final_full_run'] == self_review['full_run']
    assert handoff['guards'] == [entry['ref'] for entry in self_review['all_final_guard_records']]
    for entry in self_review['all_final_guard_records']: assert read(verify(entry['ref'])['record_ref']) == entry['value']
    r = raw_run(handoff['final_full_run'], (105, 105, 0))
    names = ['policy.test.mjs', 'f01-binding.test.mjs', 'prompt-wire.test.mjs', 'expectations.test.mjs']
    preload = N.parent / 'wholeflow-attribution-preflight-v01/tests/no-model.mjs'
    command = ['node', '--import', preload.as_uri(), '--test', '--test-isolation=none', '--test-reporter=tap', *[str(N / 'tests' / name) for name in names]]
    assert r['command'] == command and Path(r['cwd']) == W
    assert len(r['guards']) == 2 and r['guards'] == handoff['guards']
    for ref in r['guards']:
        assert Path(ref['record_ref']).parent == Path(r['environment']['TASK04_PROOF_DIR'])
        assert read(ref['record_ref'])['synthetic_semantics_are_not_natural_language_accuracy'] is True
    for ref in r['source_snapshot']: verify(ref)
    sources = table(r['source_snapshot']); assert sources == table(handoff['current_sources']) and len(sources) == 40
    assert set(sources) == {str(p.resolve()) for p in N.rglob('*') if p.is_file() and 'local-checks' not in p.relative_to(N).parts}
    manifest = read(N / 'source-files.json'); assert manifest['final_wholeflow_closure'] is False
    assert {k: v for k, v in sources.items() if Path(k).name != 'source-files.json'} == {str((N / x['path']).resolve()): (x['sha256'], x['bytes']) for x in manifest['files']}
    deps = read(N / 'dependency-files.json')['files']; assert len(deps) == 175 and table(deps) == table(handoff['dependencies'])
    for ref in deps: verify(ref)
    preservation = []
    for filename, original_groups, source_count in [
        ('TASK04-before-v01/before.json', {'original_sources': 49, 'protected_task1': 4, 'task03_originals': 68, 'extra_originals': 3, 'dependencies': 64}, 34),
        ('TASK04-fix-before-v01/before.json', {'dependencies': 102, 'documents': 15}, 39),
        ('TASK04-quality-before-v01/before.json', {'dependencies': 134, 'documents': 18}, 40)]:
        before = read(C / filename); assert len(before['sources']) == source_count
        for ref in before['sources']: verify(ref, ref['snapshot'])
        for key, count in original_groups.items():
            assert len(before[key]) == count
            for ref in before[key]:
                verify(ref)
                if 'snapshot' in ref: verify(ref, ref['snapshot'])
        preservation.append({'before': pin(C / filename), 'source_snapshots': source_count, 'original_groups': original_groups})
    for version in ['v01', 'v02', 'v03']:
        for ref in read(C / ('TASK04-SELF-REVIEW-' + version + '.json')).get('current_sources', []): verify(ref, ref['snapshot'])
    for key, value in invariants.items():
        assert r[key] == value
        if key in ['actual_model_calls', 'probe_calls', 'automatic_retries']:
            assert self_review[key] == value
        else:
            assert handoff[key] == value
    reviews = [C / 'TASK04-SPEC-REVIEW-v03.md', C / 'TASK04-QUALITY-REVIEW-v02.md']
    for p in reviews: assert p.is_file(), p
    result.update(status='passed_primary_task04_saved_evidence_verification', counts=r['counts'], full_run=handoff['final_full_run'],
                  stdout=verify(r['stdout']), stderr=verify(r['stderr']), guards=r['guards'],
                  current_source_count=40, external_pin_count=175, source_manifest=pin(N / 'source-files.json'),
                  prior_runs=list(checked_runs.values()), preservation=preservation, handoff=pin(C / 'TASK04-PINS-v03.json'),
                  reviews=[pin(p) for p in reviews], original_comparator_preserved=True,
                  preservation_groups_overlap=True, test_runs_overlap_not_additive=True,
                  semantic_accuracy='not_established_by_local_tests', unused_prepared_verifiers=['v01', 'v02'],
                  reserved_test_label_not_executed='task04-green-004',
                  prior_verifier_failures=[pin(C / ('TASK04-PRIMARY-VERIFICATION-' + v + '.json')) for v in ['v03', 'v04', 'v05']],
                  correction='Read the exact PINS-0.3 cumulative 12-run layout and final_full_run/guards fields; call counters are in pinned self-review and raw run; self-review guards are explicit ref/value pairs whose refs and saved values both match. Original handoff and product results are unchanged.')
except Exception as error:
    result['error'] = {'type': type(error).__name__, 'message': str(error)}
with (C / 'TASK04-PRIMARY-VERIFICATION-v06.json').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: result.get(k) for k in ['status', 'counts', 'current_source_count', 'external_pin_count', 'error']}, ensure_ascii=False))
sys.exit(0 if result['status'] == 'passed_primary_task04_saved_evidence_verification' else 1)

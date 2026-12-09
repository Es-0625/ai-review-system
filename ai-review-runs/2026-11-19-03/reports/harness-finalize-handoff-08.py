"""Create an exclusive HOLD handoff; never execute or inspect blind inputs."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import closure_artifacts as a
import closure_fifth as fifth

owned = ['closure_artifacts.py', 'closure_audit.py', 'closure_build.py', 'closure_continuation.py',
         'closure_fifth.py', 'closure_input_validation.py', 'closure_seal.py', 'closure_trial.py',
         'preflight_inputs.py', 'tests/test_fifth_harness.py', 'tests/test_fifth_inputs.py']
final = a.load(root/'reports/harness-final-07/result.json')
inputs = a.load(root/'reports/harness-inputs-green-02/result.json')
mixed = a.load(root/'reports/harness-regression-04/result.json')
focused = a.load(root/'reports/harness-anchor-focused-10/result.json')
parent = a.load(root/'reports/harness-parent-anchor-09.json')
assert final['success'] and final['passed'] == final['executed'] == 18
assert inputs['success'] and inputs['passed'] == inputs['executed'] == 7
assert mixed['success'] and mixed['source_unchanged'] and mixed['passed'] == 148
assert focused['success'] and focused['passed'] == focused['executed'] == 4 and focused['source_unchanged']
assert parent['passed'] and parent['parent_count'] == fifth.FIXED_PARENT_COUNT == 7528
assert parent['parent_ledger_sha256'] == fifth.FIXED_PARENT_SHA256
baseline = a.load(root/'reports/harness-inherited-source-before.json')
changed = [name for name, digest in baseline['files'].items() if a.sha(root/name) != digest]
assert not changed
fifth.verify_generation_contract(root)
assert fifth.active_generation(root) is fifth
markers = {name: (root/'reports'/name).exists() for name in (
    'closure-code-seal.json', 'closure-holdout-first-open.json', 'closure-input-build.json',
    'closure-input-seal.json', 'closure-holdout-attempt.json', 'closure-holdout-audit-attempt.json')}
assert not any(markers.values())
source = {name: a.sha(root/name) for name in owned}
unchanged_production = all(source[name] == digest for name, digest in mixed['source_sha256'].items()
                           if name not in ('tests/test_fifth_harness.py', 'closure_fifth.py'))
earlier = (root/'reports/harness-regression-04/source/closure_fifth.py').read_text(encoding='utf8')
expected_fifth = earlier.replace('FIXED_PARENT_COUNT = None', 'FIXED_PARENT_COUNT = 7528').replace(
    'FIXED_PARENT_SHA256 = None', "FIXED_PARENT_SHA256 = '"+fifth.FIXED_PARENT_SHA256+"'")
anchor_only = expected_fifth == (root/'closure_fifth.py').read_text(encoding='utf8')
assert unchanged_production and anchor_only
out = root/'reports/harness-handoff-11'
out.mkdir()
for name in owned:
    destination = out/'source'/name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root/name, destination)
report = {
    'status': 'HOLD', 'created_utc': a.now(), 'scope': 'Fifth generation harness only; real fresh evaluation is unexecuted.',
    'own_source_sha256': source,
    'own_source_map_sha256': hashlib.sha256(json.dumps(source, sort_keys=True).encode('utf8')).hexdigest(),
    'new_fifth_unique_tests': 25,
    'new_harness_final': {'path': 'reports/harness-final-07/result.json', 'passed': 18, 'sha256': a.sha(root/'reports/harness-final-07/result.json')},
    'new_inputs_final': {'path': 'reports/harness-inputs-green-02/result.json', 'passed': 7, 'sha256': a.sha(root/'reports/harness-inputs-green-02/result.json')},
    'mixed_regression': {'path': 'reports/harness-regression-04/result.json', 'passed': 148,
                         'inherited_harness': 124, 'then_current_fifth': 24,
                         'sha256': a.sha(root/'reports/harness-regression-04/result.json'),
                         'production_except_fixed_anchor_and_inputs_source_matches_final': unchanged_production,
                         'later_change': 'New fifth harness added one actual-audit integration case; fifth module filled only the two finalized parent anchors.'},
    'parent_anchor_only_production_change': anchor_only,
    'final_anchor_focused_check': {'path': 'reports/harness-anchor-focused-10/result.json', 'passed': 4,
                                  'sha256': a.sha(root/'reports/harness-anchor-focused-10/result.json')},
    'real_parent_binding_verification': {'path': 'reports/harness-parent-anchor-09.json', 'preservation': False,
                                       'sha256': a.sha(root/'reports/harness-parent-anchor-09.json')},
    'preserved_red_or_diagnostic_reports': ['reports/harness-red-01', 'reports/harness-inputs-red-01',
        'reports/harness-transition-02', 'reports/harness-final-05', 'reports/harness-integration-debug-06.json'],
    'inherited_source_files': len(baseline['files']), 'inherited_source_changes': changed,
    'generation_three_and_four_modules_unchanged': True,
    'remaining_parent_anchors': {},
    'fixed_parent_anchors': {'FIXED_PARENT_COUNT': fifth.FIXED_PARENT_COUNT,
                             'FIXED_PARENT_SHA256': fifth.FIXED_PARENT_SHA256},
    'real_fresh_markers': markers, 'fresh_semantic_contents_read_or_written': False,
    'not_performed': ['Full current search/service suite', 'Official five-development runs/reviews/audits',
                      'Real code/input sealing', 'Real fresh first opening/build/trial/audit'],
    'handoff': ['Root performs independent harness review and full same-source tests before official five-development approval.',
                'All actual fresh steps remain exclusively assigned to root.']}
a.write(out/'result.json', report)
print({key: report[key] for key in ('status', 'new_fifth_unique_tests', 'inherited_source_files',
                                   'inherited_source_changes', 'remaining_parent_anchors', 'own_source_map_sha256')})

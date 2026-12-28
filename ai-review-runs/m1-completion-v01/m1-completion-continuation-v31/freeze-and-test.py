"""Run the reviewed local suite once against a pre-frozen source/dependency closure."""
from pathlib import Path
import hashlib, json, os, re, subprocess, sys

H = Path(__file__).resolve().parent
W = H.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01'
G = N.parent / 'wholeflow-attribution-preflight-v01/tests/no-model.mjs'
assert len(sys.argv) == 2 and re.fullmatch('v[0-9]{2}', sys.argv[1]), 'Supply a new result version'
version = sys.argv[1]
read = lambda p: json.loads(p.read_text(encoding='utf-8'))

def desc(p):
    raw = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def save(name, value):
    with (H / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')

execution_file = H / ('execution-source-manifest-' + version + '.json')
execution_manifest = read(execution_file)
execution_ref = desc(execution_file)
for item in execution_manifest['files']:
    assert desc(Path(item['record_ref'])) == item, item['record_ref']
sources = []
for root, dirs, files in os.walk(N):
    dirs[:] = [d for d in dirs if d not in ['local-checks', '__pycache__'] and not d.startswith('prepared-')]
    for name in files:
        p = Path(root) / name
        assert p.suffix in ['.mjs', '.md', '.json', '.py'], str(p)
        sources.append(p)
sources.sort()
assert sources and G.is_file()
manifest = {'schema_version': 'ATTRIBUTION-REGRESSION-LIVE-SOURCES-0.1',
            'files': [desc(p) for p in sources], 'guard': desc(G), 'execution_closure': execution_ref}
save('source-manifest-' + version + '.json', manifest)
tests = sorted((N / 'tests').glob('*.test.mjs'))
assert tests and all(p.is_file() for p in tests), 'Designated test files are required'
before_scenarios = set((N / 'local-checks').glob('test-full-*/report.json'))
directory = H / ('local-test-' + version)
directory.mkdir()
command = ['node', '--import', G.as_uri(), '--test', '--test-isolation=none', '--test-reporter=tap', *map(str, tests)]
with (directory / 'stdout.txt').open('xb') as stdout, (directory / 'stderr.txt').open('xb') as stderr:
    completed = subprocess.run(command, cwd=W, stdout=stdout, stderr=stderr, check=False)
log = (directory / 'stdout.txt').read_text(encoding='utf-8')
counts = {}
for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']:
    matches = re.findall(r'^# ' + key + r' ([0-9]+)\s*$', log, re.M)
    counts[key] = int(matches[-1]) if matches else None
own_unchanged = all(desc(Path(item['record_ref'])) == item for item in [*manifest['files'], manifest['guard'], execution_ref])
closure_unchanged = all(desc(Path(item['record_ref'])) == item for item in execution_manifest['files'])
guard_verified = 'NO_MODEL_GUARD_VERIFIED_0_ATTEMPTS' in log
scenarios = sorted(set((N / 'local-checks').glob('test-full-*/report.json')) - before_scenarios)
scenario = None
scenario_ok = False
if len(scenarios) == 1:
    full = read(scenarios[0])
    scenario = {'record': desc(scenarios[0]), 'status': full['status'], 'execution_mode': full['execution_mode'],
                'observations': len(full['rows']), 'valid': sum(row['status'] == 'valid' for row in full['rows']),
                'accounting': full['accounting'], 'calibration': full['calibration'],
                'generation': full['generation'], 'repeat_consistency': full['repeat_consistency'],
                'complete_passing_contrasts': sum(item['complete'] and item['passed'] for item in full['contrasts'])}
    scenario_ok = (scenario['status'] == 'finished_local_simulation' and scenario['execution_mode'] == 'local_simulation'
                   and scenario['observations'] == scenario['valid'] == 57
                   and scenario['accounting']['simulated_dispatch_count'] == 84
                   and scenario['accounting']['host_assessment_count'] == 57
                   and all(scenario['accounting'][key] == 0 for key in ['actual_model_calls', 'actual_probe_calls', 'actual_turn_start_count'])
                   and scenario['complete_passing_contrasts'] == 6)
passed = (completed.returncode == 0 and counts['tests'] is not None and counts['tests'] > 0
          and counts['pass'] == counts['tests'] and all(counts[k] == 0 for k in ['fail', 'cancelled', 'skipped', 'todo'])
          and own_unchanged and closure_unchanged and guard_verified and scenario_ok)
result = {'status': 'passed' if passed else 'failed', 'exit_code': completed.returncode, 'counts': counts,
          'tested_sources': len(sources), 'dependency_closure_files': len(execution_manifest['files']),
          'sources_unchanged_during_test': own_unchanged, 'dependency_closure_unchanged_during_test': closure_unchanged,
          'guard_verified_no_attempts': guard_verified, 'command': command,
          'stdout': desc(directory / 'stdout.txt'), 'stderr': desc(directory / 'stderr.txt'),
          'source_manifest': desc(H / ('source-manifest-' + version + '.json')), 'execution_source_manifest': execution_ref,
          'full_scenario': scenario, 'full_scenario_verified': scenario_ok,
          'actual_model_evaluation': 'not_run', 'actual_model_calls': 0, 'actual_probe_calls': 0,
          'semantic_accuracy': 'not_evaluated',
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}
save('source-verification-' + version + '.json', result)
print(json.dumps({'status': result['status'], 'counts': counts, 'tested_sources': len(sources),
                  'dependency_closure_files': result['dependency_closure_files'], 'unchanged': own_unchanged and closure_unchanged}))
sys.exit(0 if passed else 1)

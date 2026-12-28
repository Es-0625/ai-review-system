"""Freeze reviewed sources, run local tests once, retain output, and verify identity."""
from pathlib import Path
import hashlib, json, re, subprocess, sys

H = Path(__file__).resolve().parent
W = H.parents[2]
N = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-local-v01'
G = N.parent / 'wholeflow-attribution-preflight-v01/tests/no-model.mjs'
assert len(sys.argv) == 2 and re.fullmatch('v[0-9]{2}', sys.argv[1]), 'Supply a new result version'
version = sys.argv[1]
assert not (H / ('source-manifest-' + version + '.json')).exists()

def desc(p):
    raw = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

sources = sorted(p for p in N.rglob('*') if p.is_file() and 'local-checks' not in p.relative_to(N).parts and '__pycache__' not in p.parts)
assert sources and G.is_file()
manifest = {'schema_version': 'ATTRIBUTION-REGRESSION-LOCAL-SOURCES-0.1', 'files': [desc(p) for p in sources], 'guard': desc(G)}

def save(name, value):
    with (H / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

save('source-manifest-' + version + '.json', manifest)
tests = sorted((N / 'tests').glob('*.test.mjs'))
assert tests, 'No designated test files'
before_scenarios = set((N / 'local-checks').glob('test-full-*/report.json'))
directory = H / ('local-test-' + version)
directory.mkdir()
command = ['node', '--import', G.as_uri(), '--test', '--test-isolation=none', '--test-reporter=tap', *map(str, tests)]
with (directory / 'stdout.txt').open('xb') as stdout, (directory / 'stderr.txt').open('xb') as stderr:
    completed = subprocess.run(command, cwd=W, stdout=stdout, stderr=stderr, check=False)
text = (directory / 'stdout.txt').read_text(encoding='utf-8')
counts = {}
for key in ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo']:
    matches = re.findall(r'^# ' + key + r' ([0-9]+)\s*$', text, re.M)
    counts[key] = int(matches[-1]) if matches else None
unchanged = all(desc(Path(item['record_ref'])) == item for item in [*manifest['files'], manifest['guard']])
scenarios = sorted(set((N / 'local-checks').glob('test-full-*/report.json')) - before_scenarios)
scenario = None
scenario_ok = False
if len(scenarios) == 1:
    full = json.loads(scenarios[0].read_text(encoding='utf-8'))
    scenario = {'record': desc(scenarios[0]), 'status': full['status'], 'observations': len(full['rows']),
                'valid': sum(row['status'] == 'valid' for row in full['rows']),
                'accounting': full['accounting'], 'calibration': full['calibration'],
                'generation': full['generation'], 'repeat_consistency': full['repeat_consistency'],
                'complete_passing_contrasts': sum(item['complete'] and item['passed'] for item in full['contrasts'])}
    scenario_ok = (scenario['status'] == 'finished_local_simulation' and scenario['observations'] == scenario['valid'] == 57
                   and scenario['accounting']['simulated_dispatch_count'] == 84
                   and all(scenario['accounting'][key] == 0 for key in ['actual_model_calls', 'actual_probe_calls', 'actual_turn_start_count'])
                   and scenario['complete_passing_contrasts'] == 6)
passed = completed.returncode == 0 and counts['tests'] is not None and counts['tests'] > 0 and counts['pass'] == counts['tests'] and all(counts[k] == 0 for k in ['fail', 'cancelled', 'skipped', 'todo']) and unchanged and scenario_ok
result = {'status': 'passed' if passed else 'failed', 'exit_code': completed.returncode, 'counts': counts,
          'tested_sources': len(sources), 'sources_unchanged_during_test': unchanged,
          'command': command, 'stdout': desc(directory / 'stdout.txt'), 'stderr': desc(directory / 'stderr.txt'),
          'full_scenario': scenario, 'full_scenario_verified': scenario_ok,
          'actual_model_evaluation': 'not_run', 'semantic_accuracy': 'not_evaluated',
          'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False}
save('source-verification-' + version + '.json', result)
print(json.dumps({'status': result['status'], 'counts': counts, 'tested_sources': len(sources), 'unchanged': unchanged}))
sys.exit(0 if passed else 1)

"""Read installed-runtime file identity only; never launch CLI or read credentials."""
from pathlib import Path
import hashlib, json

H = Path(__file__).resolve().parent
W = H.parents[2]
source = W / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/runtime-selection.json'
raw = source.read_bytes()
previous = json.loads(raw)
path = Path(previous['executable'])
exists = path.is_file()
observed = None
if exists:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    observed = {'record_ref': str(path), 'bytes': path.stat().st_size, 'sha256': digest.hexdigest()}
result = {
    'schema_version': 'ATTRIBUTION-RUNTIME-FILE-OBSERVATION-0.1',
    'status': 'file_identity_matches_prior_selection' if observed and observed['sha256'] == previous['sha256'] else 'unavailable_or_changed',
    'selection_reference': {'record_ref': str(source), 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)},
    'previous_selection': previous, 'observed_file': observed,
    'cli_version_executed': False, 'authentication_read': False,
    'environment_verified': False, 'transport_verified': False,
    'actual_model_calls': 0, 'actual_probe_calls': 0,
    'live_evaluation_authorized': False,
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'M1_complete': False, 'closed_trial_resume': False
}
with (H / 'runtime-file-observation-v01.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({k: result[k] for k in ['status', 'cli_version_executed', 'authentication_read', 'environment_verified', 'transport_verified', 'actual_model_calls', 'actual_probe_calls']}))

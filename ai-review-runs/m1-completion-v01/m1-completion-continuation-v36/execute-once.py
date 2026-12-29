"""Preserve the only live controller invocation and output, without automatic retry."""
from pathlib import Path
import hashlib, json, os, subprocess
H = Path(__file__).resolve().parent
W = H.parents[2]
def pin(p):
    b = p.read_bytes()
    return {'record_ref': str(p.resolve()), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}
command = ['node', str(H / 'run-evaluation.mjs')]
with (H / 'process-command-v01.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump({'command': command, 'entrypoint': pin(H / 'run-evaluation.mjs'), 'automatic_retries': 0}, f, indent=2)
    f.write('\n')
with (H / 'process-stdout-v01.txt').open('xb') as out, (H / 'process-stderr-v01.txt').open('xb') as err:
    result = subprocess.run(command, cwd=W, stdout=out, stderr=err,
                            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
receipt = {'exit_code': result.returncode, 'stdout': pin(H / 'process-stdout-v01.txt'),
           'stderr': pin(H / 'process-stderr-v01.txt'), 'entrypoint_unchanged': pin(H / 'run-evaluation.mjs'), 'automatic_retries': 0}
with (H / 'process-result-v01.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(receipt, f, indent=2)
    f.write('\n')
print(json.dumps({'exit_code': result.returncode, 'logs_preserved': True, 'automatic_retries': 0}))

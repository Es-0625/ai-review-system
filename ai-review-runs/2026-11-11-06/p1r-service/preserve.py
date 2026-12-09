"""Hash prior review artifacts without writing to any prior folder."""
from pathlib import Path
import hashlib
import json
import sys

SERVICE = Path(__file__).resolve().parent
MAIN = SERVICE.parents[2]
LEDGER = SERVICE / 'reports/prior-artifact-ledger.json'

def sha(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()

if __name__ == '__main__':
    if sys.argv[1:] == ['capture']:
        if LEDGER.exists():
            raise SystemExit('Ledger already exists')
        rows = []
        for path in sorted((MAIN / 'ai-review-runs').rglob('*')):
            if path.is_file() and not path.is_relative_to(SERVICE):
                rows.append({'path': str(path.relative_to(MAIN)), 'bytes': path.stat().st_size, 'sha256': sha(path)})
        LEDGER.write_text(json.dumps({'files': rows}, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps({'captured': len(rows)}))
    else:
        rows = json.loads(LEDGER.read_text(encoding='utf-8'))['files']
        failures = [r['path'] for r in rows if not (MAIN / r['path']).is_file() or sha(MAIN / r['path']) != r['sha256']]
        result = {'checked': len(rows), 'unchanged': len(rows) - len(failures), 'failures': failures}
        (SERVICE / 'reports/preservation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(result)); raise SystemExit(bool(failures))

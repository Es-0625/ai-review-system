"""Preserve and isolate the reviewer probe's unsupported approval suffix."""
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import subprocess
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CHILD = r'''
from pathlib import Path
import json, sys
sys.path.insert(0, str(Path(sys.argv[1]) / 'service'))
from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions
cases = [
 ('original', '해뜰 안내문 배포는 승인됐지만 바람 목록을 참고하여 승인됐다.'),
 ('supported-approval-control', '해뜰 안내문 배포는 승인했지만 바람 목록을 참고하여 승인됐다.'),
]
rows = []
for name, body in cases:
    expressions = state_expressions(body)
    evidence = target_evidence(query_constraints('해뜰 안내문 배포 승인 여부'), body)
    rows.append({'id': name, 'body': body,
                 'assertions': [{'expression': e, 'asserted': asserted_state(e)} for e in expressions],
                 'evidence': evidence})
print(json.dumps(rows, ensure_ascii=False))
'''
rows = {}
env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
for label, path in (('BASE', ROOT.parent / '2026-11-13-02'), ('NEW', ROOT)):
    process = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', CHILD, str(path)],
                             capture_output=True, text=True, encoding='utf8', env=env, check=False)
    rows[label] = {'exit_code': process.returncode, 'stderr': process.stderr,
                   'raw_stdout': process.stdout,
                   'result': json.loads(process.stdout) if process.returncode == 0 else None}
assert all(row['exit_code'] == 0 for row in rows.values())
original_unchanged = rows['BASE']['result'][0] == rows['NEW']['result'][0]
corrected = rows['NEW']['result'][1]['evidence']
control_passed = ([e['observed_state'] for e in corrected['observations']] == ['approved']
                  and len(corrected['excluded_evidence']) == 1)
report = {'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
          'source_failure': str(OUT / 'independent-probes.json'),
          'original_case_unchanged_vs_base': original_unchanged,
          'supported_approval_control_passed': control_passed,
          'results': rows,
          'classification': 'Pre-existing unsupported passive approval contrast suffix; not a change regression.',
          'reason': 'The unchanged affirmative approval regex accepts 승인했지만 but not 승인됐지만. The new reference path excludes the second unresolved subject in both samples.',
          'preservation': 'The original24-case result remains23/24 and is not relabeled as a full pass. The control is a separate new probe.',
          'production_changes': False, 'search_calls': 0, 'holdout_reads': 0}
with (OUT / 'failure-analysis.json').open('x', encoding='utf8') as stream:
    json.dump(report, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({key: report[key] for key in ('original_case_unchanged_vs_base', 'supported_approval_control_passed', 'classification')}, ensure_ascii=False))
raise SystemExit(0 if original_unchanged and control_passed else 1)

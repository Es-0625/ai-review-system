"""Quality re-review: shared donor wiring and complete-subject eligibility."""
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
prior = json.loads((ROOT / 'reports/quality-review-02/probe-results.json').read_text(encoding='utf8'))
CASES = [{key: row[key] for key in ('name', 'query', 'text', 'expected', 'expected_quantities') if key in row}
         for row in prior['cases']]
QUERY = '은하 표찰 대조를 완료한 문서'
for particle in ('도', '만'):
    CASES.append({
        'name': 'initial_alternate_subject_' + particle,
        'query': QUERY,
        'text': f'은하 표찰 대조는 열 묶음을 다루며 달빛 목록{particle} 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'no_observation',
    })
    CASES.append({
        'name': 'carried_alternate_subject_' + particle,
        'query': QUERY,
        'text': f'은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했고 달빛 목록{particle} 다섯 묶음을 다룬다. 뒤 두 묶음의 대조를 완료했다.',
        'expected': 'only_valid_first_part', 'expected_quantities': [3],
    })
    CASES.append({
        'name': 'single_subject_particle_control_' + particle,
        'query': QUERY,
        'text': f'은하 표찰 대조{particle} 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'quantities', 'expected_quantities': [3],
    })

if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
    from doc_service.search_intent import explain
    print(json.dumps([explain(row['query'], {'text': row['text'],
                                           'metadata': {'title': '', 'category': '', 'tags': []}})
                      for row in CASES], ensure_ascii=False))
    raise SystemExit(0)

outputs = {}
for label, service in [('current', ROOT / 'service'),
                       ('previous', ROOT.parent / '2026-11-13-01/service')]:
    run = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), str(service)],
                         cwd=ROOT, capture_output=True, text=True, encoding='utf8', check=True)
    outputs[label] = json.loads(run.stdout)
rows = []
for index, case in enumerate(CASES):
    value = outputs['current'][index]
    observations = value['target_evidence']['observations']
    if 'expected_quantities' in case:
        passed = [item['claim_scope']['quantity'] for item in observations] == case['expected_quantities']
    elif case['expected'] == 'no_observation':
        passed = not observations
    else:
        passed = bool(observations) and {item['observed_state'] for item in observations} == {case['expected']}
    rows.append({**case, 'passed': passed, 'current': value, 'previous': outputs['previous'][index]})
result = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
          'cases': rows, 'checks': len(rows), 'passed': sum(row['passed'] for row in rows),
          'failures': [row['name'] for row in rows if not row['passed']],
          'holdout_content_reads': 0, 'search_dispatch_calls': 0}
with (OUT / 'probe-results.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')
print(json.dumps({key: result[key] for key in ('checks', 'passed', 'failures')}, ensure_ascii=False))
for row in rows:
    if not row['passed']:
        print(json.dumps({'name': row['name'], 'source': row['text'],
                          'current': [(item['claim_scope']['quantity'], item['observed_state'], item['scope']['reason'])
                                      for item in row['current']['target_evidence']['observations']],
                          'previous': row['previous']['target_evidence']['observations']}, ensure_ascii=False))

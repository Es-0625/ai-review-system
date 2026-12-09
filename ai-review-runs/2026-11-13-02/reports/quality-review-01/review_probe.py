"""Independent code-quality probes: synthetic text, no held-out input/search."""
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
CASES = [
    {
        'name': 'later_distinct_subject_same_sentence',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰 대조는 열 묶음을 다루며 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'later_distinct_subject_reported_clause',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰 대조는 열 묶음을 다룬다고 적혔고 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'later_distinct_subject_comma',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰 대조는 열 묶음을 다루고, 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'direct_subject_control',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'done',
    },
    {
        'name': 'separate_sentence_switch_control',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰 대조는 열 묶음을 다룬다. 달빛 목록 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'genitive_different_nominal_head',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰의 부속 문서인 달빛 목록은 열 묶음이다. 앞 세 묶음을 대조 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'genitive_relative_clause',
        'query': '은하 표찰 대조를 완료한 문서',
        'text': '은하 표찰의 문구를 인용하는 달빛 목록은 열 묶음이다. 앞 세 묶음을 대조 완료했다.',
        'expected': 'no_observation',
    },
    {
        'name': 'accepted_genitive_control',
        'query': '은하봉투 대조를 완료한 기록',
        'text': '은하봉투의 표기 기준은 보관 목록과 같다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'done',
    },
]

if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
    from doc_service.search_intent import explain
    observations = []
    for case in CASES:
        value = explain(case['query'], {
            'text': case['text'],
            'metadata': {'title': '', 'category': '', 'tags': []},
        })
        observations.append(value)
    print(json.dumps(observations, ensure_ascii=False))
    raise SystemExit(0)

outputs = {}
for label, service in [('current', ROOT / 'service'),
                       ('previous', ROOT.parent / '2026-11-13-01' / 'service')]:
    run = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(Path(__file__).resolve()), str(service)],
                         cwd=ROOT, capture_output=True, text=True, encoding='utf8', check=True)
    outputs[label] = json.loads(run.stdout)

rows = []
for index, case in enumerate(CASES):
    actual = outputs['current'][index]
    observed = actual['target_evidence']['observations']
    good = not observed if case['expected'] == 'no_observation' else bool(observed) and {
        item['observed_state'] for item in observed} == {case['expected']}
    rows.append({**case, 'passed': good, 'current': actual, 'previous': outputs['previous'][index]})

result = {
    'created_at_utc': datetime.now(timezone.utc).isoformat(),
    'boundary': 'Synthetic text only; imports previous service code read-only for differential comparison.',
    'holdout_content_reads': 0,
    'search_dispatch_calls': 0,
    'cases': rows,
    'checks': len(rows),
    'passed': sum(row['passed'] for row in rows),
    'failures': [row['name'] for row in rows if not row['passed']],
}
with (OUT / 'probe-results.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')
print(json.dumps({key: result[key] for key in ('checks', 'passed', 'failures')}, ensure_ascii=False))
for row in rows:
    print(json.dumps({
        'name': row['name'], 'passed': row['passed'],
        'current': [(item['observed_state'], item['scope']['reason']) for item in row['current']['target_evidence']['observations']],
        'previous': [(item['observed_state'], item['scope']['reason']) for item in row['previous']['target_evidence']['observations']],
    }, ensure_ascii=False))

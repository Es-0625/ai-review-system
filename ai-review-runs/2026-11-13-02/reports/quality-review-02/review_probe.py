"""Independent re-review of original blockers and adjacent carry boundaries."""
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
OLD_REVIEW = ROOT / 'reports/quality-review-01'
old = json.loads((OLD_REVIEW / 'probe-results.json').read_text(encoding='utf8'))
CASES = [{key: row[key] for key in ('name', 'query', 'text', 'expected')} for row in old['cases']]
nominals = json.loads((OLD_REVIEW / 'nominal-followup-results.json').read_text(encoding='utf8'))
CASES.extend({'name': f'original_B8_extra_{index}', 'query': row['query'], 'text': row['source'],
              'expected': 'no_observation'} for index, row in enumerate(nominals, 1))
QUERY = '은하 표찰 대조를 완료한 문서'
PREFIX = '은하 표찰 대조는 열 묶음을 다룬다. '
TAIL = ' 뒤 두 묶음의 대조를 완료했다.'
for name, middle in [
    ('carry_after_new_action_and_subject', '앞 세 묶음의 대조를 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다.'),
    ('carry_after_new_subject_only', '앞 세 묶음의 대조를 완료했고 달빛 목록은 다섯 묶음을 다룬다.'),
    ('carry_after_new_subject_comma', '앞 세 묶음의 대조를 완료했다, 달빛 목록은 다섯 묶음을 다룬다.'),
    ('carry_after_excluded_other_completion', '앞 세 묶음의 대조를 완료했고 달빛 목록 다섯 묶음의 대조도 완료했다.'),
]:
    CASES.append({'name': name, 'query': QUERY, 'text': PREFIX + middle + TAIL,
                  'expected': 'only_valid_first_part', 'expected_quantities': [3]})
CASES.extend([
    {'name': 'two_adjacent_parts_control', 'query': QUERY,
     'text': PREFIX + '앞 세 묶음의 대조를 완료했다.' + TAIL,
     'expected': 'quantities', 'expected_quantities': [3, 2]},
    {'name': 'third_link_depth_limit_control', 'query': QUERY,
     'text': PREFIX + '앞 세 묶음의 대조를 완료했다.' + TAIL + ' 나머지 한 묶음의 대조를 완료했다.',
     'expected': 'quantities', 'expected_quantities': [3, 2]},
    {'name': 'separate_intervening_subject_control', 'query': QUERY,
     'text': PREFIX + '앞 세 묶음의 대조를 완료했다. 달빛 목록 대조는 다섯 묶음을 다룬다.' + TAIL,
     'expected': 'quantities', 'expected_quantities': [3]},
    {'name': 'unrelated_intervening_sentence_control', 'query': QUERY,
     'text': PREFIX + '앞 세 묶음의 대조를 완료했다. 담당자는 휴가 일정을 공지했다.' + TAIL,
     'expected': 'quantities', 'expected_quantities': [3]},
])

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

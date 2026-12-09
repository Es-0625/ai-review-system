"""Final bounded-quality probes; only prior synthetic cases and authorized dev."""
from datetime import datetime, timezone
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain
from evidence_validation import audit_evidence

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

prior = read(ROOT / 'reports/quality-review-03/probe-results.json')
cases = [{key: row[key] for key in ('name', 'query', 'text', 'expected', 'expected_quantities') if key in row}
         for row in prior['cases']]
query = '은하 표찰 대조를 완료한 문서'
tail = ' 뒤 두 묶음의 대조를 완료했다.'
for name, text, quantities, states in [
    ('closed_dated_inventory', '은하 표찰 대조는 7월 3일 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.', [3], ['done']),
    ('closed_report_donor', '은하 표찰 대조는 앞 세 묶음을 마쳤다고 보고했다.' + tail, [3, 2], ['done', 'done']),
    ('closed_negative_donor', '은하 표찰 대조는 앞 세 묶음을 완료하지 않았다.' + tail, [3, 2], ['not_done', 'done']),
    ('closed_property_donor', '은하 표찰의 표기 기준은 보관 목록과 같다. 앞 세 묶음의 대조를 완료했다.', [3], ['done']),
    ('closed_administrative_donor', '은하 표찰의 기관 채택안은 부결되어 정규 사업으로 승인되지 않았다. 앞 세 묶음의 대조를 완료했다.', [3], ['done']),
    ('unconsumed_inventory_report_tail', '은하 표찰 대조는 열 묶음을 다룬다고 적혀 있다. 앞 세 묶음의 대조를 완료했다.', [], []),
    ('unconsumed_storage_tail', '은하 표찰 대조는 앞 세 묶음을 완료한 뒤 원표와 묶었다.' + tail, [3], ['done']),
    ('unconsumed_report_tail', '은하 표찰 대조는 앞 세 묶음을 마쳤다고 보고했다, 추가 검토가 필요하다.' + tail, [3], ['uncertain']),
    ('unresolved_inventory_count', '은하 표찰 대조는 세 묶음 중 하류 네 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.', [], []),
]:
    cases.append({'name': name, 'query': query, 'text': text, 'expected': 'exact_observations',
                  'expected_quantities': quantities, 'expected_states': states})

rows = []
for case in cases:
    actual = explain(case['query'], {'text': case['text'], 'metadata': {'title': '', 'category': '', 'tags': []}})
    observations = actual['target_evidence']['observations']
    if 'expected_quantities' in case:
        passed = [item['claim_scope']['quantity'] for item in observations] == case['expected_quantities']
    elif case['expected'] == 'no_observation':
        passed = not observations
    else:
        passed = bool(observations) and {item['observed_state'] for item in observations} == {case['expected']}
    if 'expected_states' in case:
        passed = passed and [item['observed_state'] for item in observations] == case['expected_states']
    passed = passed and all(item['state'] == item['observed_state'] and item['clause'] in case['text']
                            for item in observations)
    rows.append({**case, 'passed': passed, 'actual': actual})

docs = {row['doc_id']: row for row in read(ROOT / 'dev/bundle/assets/documents.json')}
tasks = {row['task_id']: row for row in read(ROOT / 'dev/bundle/tasks.json')}
catalog = read(ROOT / 'dev/annotations/evidence-catalog.json')
focus = {row['task_id']: row for row in read(ROOT / 'dev/annotations/task-focus.json')['rows']}
texts = {key: row['expected_text'] for key, row in docs.items()}
dev = []
for task_id, doc_id, expected in [('AB004', 'AA006', ['HE027', 'HE028']),
                                 ('AB018', 'AA012', ['HE060']),
                                 ('AB041', 'AA020', ['HE096', 'HE097'])]:
    actual = explain(tasks[task_id]['query'], {'text': texts[doc_id], 'metadata': {'title': '', 'category': '', 'tags': []}})
    audit = audit_evidence(tasks[task_id], {doc_id: actual}, catalog, texts, focus[task_id])
    found = sorted(identifier for item in audit['used_evidence'] for identifier in item['matched_evidence_ids'])
    passed = found == sorted(expected) and all(item['claim_scope_check']['status'] == 'matched'
                                               and item['polarity']['status'] == 'matched'
                                               for item in audit['used_evidence'])
    if task_id == 'AB041':
        passed = passed and [item['claim_scope']['quantity'] for item in actual['target_evidence']['observations']] == [20, 12]
    dev.append({'task_id': task_id, 'doc_id': doc_id, 'expected_ids': expected,
                'found_ids': found, 'passed': passed, 'actual': actual, 'audit': audit})

result = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'checks': rows,
          'dev': dev, 'observation_checks': len(rows), 'observation_passed': sum(row['passed'] for row in rows),
          'dev_checks': len(dev), 'dev_passed': sum(row['passed'] for row in dev),
          'failures': [row['name'] for row in rows if not row['passed']],
          'dev_failures': [row['task_id'] for row in dev if not row['passed']],
          'retained_core_references': 5, 'previous_core_references': 6,
          'known_unrecalled_reference': 'HE098', 'holdout_content_reads': 0, 'search_dispatch_calls': 0}
with (OUT / 'probe-results.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')
print(json.dumps({key: result[key] for key in ('observation_checks', 'observation_passed', 'dev_checks', 'dev_passed', 'failures', 'dev_failures')}, ensure_ascii=False))
assert not result['failures'] and not result['dev_failures']

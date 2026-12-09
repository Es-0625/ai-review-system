"""Independent, bounded public-function probes; no suite/search/held-out input."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import query_constraints, target_evidence, time_fit

OUT = Path(__file__).resolve().parent
BASE_QUERY = '가온 보존함 이관을 완료한 자료'
TASK = '가온 보존함 이관'
APPROVAL_QUERY = TASK + ' 승인 여부'
cases = []


def add(name, text, states, query=BASE_QUERY, fits=None, terms=None, time_status=None):
    cases.append(dict(name=name, text=text, query=query, expected_states=states,
                      expected_fits=fits, expected_terms=terms, expected_time=time_status))


add('atomic_actor_dated', TASK + '을 마쳤다고 배하린이 9월 12일 보고했다.', ['done'], fits=['supported'])
add('actual_assignment', TASK + '을 마쳤다고 물품 인수를 담당한 배하린이 9월 12일 적었다.', ['done'])
add('owner_receipt', TASK + '을 마쳤다는 배하린의 완료보고가 단풍문화관에 9월 13일 접수됐다.', ['done'])
add('receipt_date_before_place', TASK + '을 마쳤다는 보고가 9월 13일 단풍문화관에 실제로 들어왔다.', ['done'])
add('receipt_place_before_date', TASK + '을 마쳤다는 보고가 단풍문화관에 9월 13일 실제로 들어왔다.', ['done'])
add('negative_reported_completion', TASK + '이 끝나지 않았다고 배하린이 9월 12일 보고했다.', ['not_done'], fits=['contradicted'])
add('negative_reporter_assignment', TASK + '을 마쳤다고 물품 인수를 맡지 않은 배하린이 보고했다.', ['uncertain'], fits=['unknown'])
add('future_reporter_assignment', TASK + '을 마쳤다고 물품 인수를 맡을 배하린이 보고했다.', ['uncertain'])
add('unverified_reporter', TASK + '을 마쳤다고 미확인 배하린이 보고했다.', ['uncertain'])
add('joined_conditional_reporter', TASK + '을 마쳤다고 가정하니배하린이 보고했다.', ['uncertain'])
add('hypothesis_prefix', '만약 ' + TASK + '을 마쳤다고 배하린이 9월 12일 보고했다.', ['uncertain'])
add('unverified_prefix', '확인되지 않은 주장에 따르면 ' + TASK + '을 마쳤다고 배하린이 보고했다.', ['uncertain'])
add('denied_reporting', TASK + '을 마쳤다고 배하린이 9월 12일 보고하지 않았다.', ['uncertain'])
add('future_reporting', TASK + '을 마쳤다고 배하린이 9월 12일 보고할 예정이다.', ['uncertain'])
add('comma_unverified_tail', TASK + '을 마쳤다고 배하린이 보고했다, 사실로 확인되지 않았다.', ['uncertain'])
add('denied_receipt', TASK + '을 마쳤다는 보고가 단풍문화관에 9월 13일 접수되지 않았다.', ['uncertain'])
add('hypothetical_arrival', TASK + '을 마쳤다는 보고가 9월 13일 실제로 들어왔다고 가정한다.', ['uncertain'])
add('other_task_excluded', '다홍 문서함 이관을 마쳤다고 배하린이 9월 12일 보고했다.', [])
add('finite_approval', TASK + '의 시행 승인이 내려졌다.', ['approved'], query=APPROVAL_QUERY)
add('finite_nonapproval', TASK + '의 시행 승인이 나지 않은 상태였다.', ['not_approved'], query=APPROVAL_QUERY)
add('dated_recorded_nonapproval', TASK + '의 시행 승인이 9월 2일 없었다고 배하린이 9월 3일 적었다.', ['not_approved'], query=APPROVAL_QUERY)
add('hypothetical_nonapproval', TASK + '의 시행 승인이 없었다고 가정한다.', ['uncertain'], query=APPROVAL_QUERY)
add('comma_unverified_approval', TASK + '의 시행 승인이 있었다고 적었다, 사실로 확인되지 않았다.', ['uncertain'], query=APPROVAL_QUERY)
add('whole_does_not_prove_part', '가온 보존함 열 개 전체 이관을 마쳤다고 배하린이 보고했다.', ['done'],
    query='가온 보존함 열 개 중 첫 두 개 이관을 완료한 자료', fits=['unknown'])
add('date_does_not_rewrite_state', TASK + '을 9월 11일 마쳤다고 배하린이 9월 12일 보고했다.', ['done'],
    query='9월 2일 가온 보존함 이관을 완료한 자료', fits=['supported'], time_status='contradicted')
add('execution_target_correct_source', TASK + '에는 시행 승인이 내려졌다.', ['approved'],
    query='9월 2일 시행 승인을 받은 가온 보존함 이관 기록을 찾아줘.', terms=['가온', '보존함', '이관'], fits=['supported'])
add('execution_target_other_source', '다홍 문서함 이관에는 시행 승인이 내려졌다.', [],
    query='시행 승인을 받은 가온 보존함 이관 기록을 찾아줘.', terms=['가온', '보존함', '이관'])
add('execution_within_name', '가온 시행 보존함 이관은 승인을 받았다.', ['approved'],
    query='승인된 가온 시행 보존함 이관 자료를 찾아줘.', terms=['가온', '시행', '보존함', '이관'])

rows = []
for case in cases:
    requirements = query_constraints(case['query'])
    evidence = target_evidence(requirements, case['text'])
    actual_states = [row['state'] for row in evidence['observations']]
    actual_fits = [row['fit']['status'] for row in evidence['observations']]
    timing = time_fit(requirements, case['text'])
    checks = {'states': actual_states == case['expected_states']}
    if case['expected_fits'] is not None:
        checks['fits'] = actual_fits == case['expected_fits']
    if case['expected_terms'] is not None:
        checks['terms'] = requirements['target_terms'] == case['expected_terms']
    if case['expected_time'] is not None:
        checks['time'] = timing['status'] == case['expected_time']
    rows.append({**case, 'requirements': requirements, 'evidence': evidence,
                 'time_fit': timing, 'checks': checks, 'passed': all(checks.values())})

previous = json.loads((ROOT / 'reports/quality-review-01/probe-query-prefix-01.json').read_text(encoding='utf8'))
restored = []
for prior in previous['BASE']:
    requirements = query_constraints(prior['query'])
    evidence = target_evidence(requirements, prior['text'])
    restored.append({'query': prior['query'], 'text': prior['text'], 'requirements': requirements,
                     'evidence': evidence, 'constraints_exact_BASE': requirements == prior['constraints'],
                     'evidence_exact_BASE': evidence == prior['evidence']})
result = {'synthetic_names': True, 'scope': '28 bounded public-function probes plus exact Q01 5-input replay; no search or test suite execution',
          'passed': all(r['passed'] for r in rows) and all(r['constraints_exact_BASE'] and r['evidence_exact_BASE'] for r in restored),
          'cases': rows, 'q01_exact_replay': restored, 'holdout_read': False,
          'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (OUT / 'bounded-probes.json').open('x', encoding='utf8') as handle:
    json.dump(result, handle, ensure_ascii=False, indent=2)
    handle.write('\n')
print(json.dumps({'passed': result['passed'], 'probe_cases': len(rows), 'q01_cases': len(restored),
                  'failed': [{'name': r['name'], 'checks': r['checks'],
                              'states': [x['state'] for x in r['evidence']['observations']]}
                             for r in rows if not r['passed']]}, ensure_ascii=False, indent=2))

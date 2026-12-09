"""Independent quality probes. Only promoted development data and saved runs."""
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path
from unicodedata import normalize

D = Path(__file__).resolve().parent
R = D.parents[1]
O = R.parent / '2026-11-18-03'
sys.path[:0] = list(map(str, (R / 'service', R / 'tests', R)))
from doc_service.search_intent import query_constraints, scoped_state_fit, target_evidence
from run_comparison import protected_code_files


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def evidence(query, body):
    req = query_constraints(query)
    output = target_evidence(req, body)
    flat = ' '.join(x.strip() for x in normalize('NFKC', body).lower().splitlines() if x.strip())
    rows = []
    for field in ('observations', 'excluded_evidence'):
        for item in output[field]:
            if 'source_approval' not in item:
                continue
            fact = item['source_approval']
            s = fact['normalized_source_span']
            clause = item['clause']
            rows.append(dict(bound=field == 'observations', clause=clause, fact=fact,
                             slice_ok=flat[s['start']:s['end']] == clause and
                             flat[s['end']:s['end'] + len(s['terminator'])] == s['terminator']))
    return rows, scoped_state_fit(req, body, output)['status']


cases = []
def check(label, query, body, states, fit, *, total=None, exact_quote=None, group='required'):
    rows, got = evidence(query, body)
    actual = [r['fact']['state'] for r in rows if r['bound']]
    ok = (actual == states and fit == got and all(r['slice_ok'] for r in rows)
          and (total is None or len(rows) == total)
          and (exact_quote is None or [r['clause'] for r in rows].count(exact_quote) == 1))
    cases.append(dict(label=label, group=group, passed=ok, query=query, body=body, expected_bound=states,
                      expected_fit=fit, expected_total=total, expected_exact_quote=exact_quote,
                      actual_bound=actual, actual_fit=got, rows=rows))


q = '연극 교실이 중앙 마당을 써도 된다고 허가받은 자료를 보내 주세요.'
exact = q.replace('연극 교실이', '아람 연극 교실이')
grant = '아람 연극 교실에게 8월 12일자로 중앙 마당 사용 허가를 내줬습니다.'
obj = '시설위원회에서 아람 연극 교실의 중앙 마당 사용을 8월 12일에 허가했다.'
heading = '가상 결정 통보 · 시행일 2026년 8월 12일'
denied = grant.replace('내줬습니다', '내주지 않았다')
pending = '연극 교실 여름 공연은 아직 허가 여부가 정해지지 않았습니다.'
pq = '연극 교실 여름 공연을 허가받은 자료를 보내 주세요.'
other = '별빛 연극 교실에게만 공지를 보냈다.'
check('honorific + dated recipient', q, grant, ['approved'], 'supported', total=1)
check('object + named committee + date', q, obj, ['approved'], 'supported', total=1)
check('header/blank lines + wrapped noun; exact quote and full-source coordinates', q,
      '\r\n ' + heading + ' \r\n\r\n  ' + obj.replace('중앙 마당', '중앙\r\n  마당'),
      ['approved'], 'supported', total=1, exact_quote=obj[:-1])
check('undated header and qualification are not dropped', q, '가상 결정 통보\n전언상\n' + grant,
      [], 'unknown', total=0)
check('known fictional qualification after the dated header', q, heading+'\n전설 속\r\n'+obj,
      [], 'unknown', total=0)
check('first-line rule does not strip prose sharing a dated label', q, heading+' '+grant, [], 'unknown', total=0)
check('same quote, inquiry first and assertion second', q, grant[:-1]+'? '+grant, ['approved'],
      'supported', total=1, exact_quote=grant[:-1])
check('refusal retains opposite state', q, denied, ['not_approved'], 'contradicted', total=1)
check('reported refusal retains opposite state', q, denied[:-1]+'고 기록돼 있다.',
      ['not_approved'], 'contradicted', total=1)
check('rejected reported grant', q, obj[:-1]+'고 추측했다.', [], 'unknown', total=0)
check('separate opposing facts cannot support a filter', q, obj+' '+denied,
      ['approved','not_approved'], 'unknown', total=2)
check('different explicit place', q, obj.replace('중앙 마당', '큰길 마당'), [], 'unknown', total=1)
check('different explicit recipient', exact, obj.replace('아람','별빛'), [], 'unknown', total=1)
check('short query with independent named applicant later', q, obj+'\r\n'+other, [], 'unknown', total=1)
check('same document exact recipient', exact, obj+'\r\n'+other, ['approved'], 'supported', total=1)
check('same document noncompeting name', q, other.replace('별빛','아람')+' '+grant,
      ['approved'], 'supported', total=1)
check('pending + positive filter', pq, pending, ['uncertain'], 'unknown', total=1)
check('pending question mark', pq, pending[:-1]+'?', [], 'unknown', total=0)
check('permission cannot assert completed use', '중앙 마당 사용을 완료했어?', obj, [], 'unknown', total=0)
check('exploratory: preceding time word on a same-recipient mention', q,
      '오늘 아람 연극 교실에게만 공지를 보냈다. '+grant, ['approved'], 'supported', group='recall_limit')

def by(path, key):
    return {r[key]:r for r in read(path)}

tasks = by(R/'dev/bundle/tasks.json', 'task_id')
docs = by(R/'dev/bundle/assets/documents.json', 'doc_id')
refs = {r['evidence_id']:r for r in read(R/'dev/annotations/evidence-catalog.json')['entries']}
for task, doc, ref_id, states, fit in [('AP047','AO005','E008',['approved'],'supported'),
                                       ('AP047','AO008','E012',['approved'],'supported'),
                                       ('AP064','AO011','E017',[],'unknown')]:
    quote = refs[ref_id]['quote'].rstrip('.')
    check(f'{task}/{doc}/{ref_id}', tasks[task]['query'], docs[doc]['expected_text'], states, fit, exact_quote=quote)
    if task == 'AP064':
        row, = [r for r in cases[-1]['rows'] if r['clause'] == quote]
        cases[-1]['passed'] &= row['fact']['state'] == 'uncertain' and not row['bound']

after = read(R/'reports/candidate-04-after.json')
before = read(R/'reports/candidate-04-before.json')
sources = {p.relative_to(R).as_posix():digest(p) for p in protected_code_files()}
assert len(sources) == 78 and sources == after['source_sha256'] == before['source_sha256']
support = {n:digest(R/n) for n in after['support_source_sha256']}
assert len(support) == 6 and support == before['support_source_sha256'] == after['support_source_sha256']
production = sorted(n for n,h in sources.items() if n.startswith('service/doc_service/') and digest(O/n) != h)
assert production == ['service/doc_service/body_approval.py','service/doc_service/search_intent.py']
provenance = {p:digest(R/p) for p in (
    'reports/candidate-04-before.json','reports/candidate-04-after.json',
    'reports/full-tests-04/result.json','reports/full-tests-04/stdout.txt',
    'reports/regression-04/result.json','reports/regression-04/unittest.log',
    'reports/dev-04/summary.json','reports/dev-04/run-input-manifest.json',
    'reports/dev-04/paired-results.jsonl','reports/dev-04/evidence-audit.json',
    'reports/spec-review-03/review.json','reports/spec-review-04/review.json')}
assert after['result_sha256'] == provenance['reports/full-tests-04/result.json']
assert after['stdout_sha256'] == provenance['reports/full-tests-04/stdout.txt']
full = read(R/'reports/full-tests-04/result.json')
old = read(R/'reports/baseline-02/result.json')
reg = read(R/'reports/regression-04/result.json')
assert set(old['successful_tests']) <= set(full['successful_tests'])
assert full['passed'] == len(set(full['successful_tests'])) == 871 and len(old['successful_tests']) == 853
assert reg['passed'] == len(set(reg['successful_tests'])) == 61
assert all(not data['failures'] and not data['errors'] for data in (full, reg))
saved = read(R/'reports/dev-04/summary.json')
hits = {a:(v['hit1_correct'],v['hit3_correct']) for a,v in saved['arms'].items()}
baseline_queries = read(R/'reports/approval-detail-before.json')['constraints_by_task']
assert len(tasks) == 72 and all(query_constraints(t['query']) == baseline_queries[k]['constraints'] for k,t in tasks.items())
with (D/'control-tests.txt').open('x', encoding='utf8') as log:
    suite = unittest.defaultTestLoader.loadTestsFromName('test_approval_detail')
    ran = unittest.TextTestRunner(stream=log,verbosity=2).run(suite)
assert ran.testsRun == 18 and ran.wasSuccessful()
with (D/'raw-controls.json').open('x',encoding='utf8') as out:
    json.dump(dict(probes=cases, production_diff=production, reviewed_source_sha256=sources,
                   support_sha256=support, provenance=provenance, hits=hits, touched_tests=ran.testsRun),
              out, ensure_ascii=False, indent=2)
print([(c['label'],c['actual_bound'],c['actual_fit']) for c in cases if not c['passed']])

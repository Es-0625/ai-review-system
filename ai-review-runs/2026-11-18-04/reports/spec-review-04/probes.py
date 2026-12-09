"""Candidate 04 independent review. Read development/saved outputs, run pure probes."""
import hashlib
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
OLD = ROOT.parent / '2026-11-18-03'
sys.path[:0] = [str(ROOT), str(ROOT / 'service')]
from run_comparison import protected_code_files
from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence
from verify_change_boundaries import FIXTURE_EDITS


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def emit(filename, value):
    with (OUT / filename).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def rows(p):
    return {row['task_id']: row for row in map(json.loads, p.read_text(encoding='utf8').splitlines())}


def idset(p):
    data = read(p / 'result.json')
    ids = data['successful_tests']
    recorded = re.findall(r'^\S+ \(([^)]+)\) \.\.\. ok\s*$', (p / 'stdout.txt').read_text(encoding='utf8'), re.M)
    assert ids == recorded and len(set(ids)) == len(ids) == data['passed'] == data['executed'] and data['success']
    return set(ids)


query = '독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.'
exact = query.replace('독서 교실이', '달빛 독서 교실이')
req = query_constraints(query)
grant = '달빛 독서 교실에는 7월 8일자로 지하 자료실 사용 허가를 내줬습니다.'
competing = '은빛 독서 교실은 이번에 옥상 도서관을 신청했다.'
heading = '가상 전자결재 전달 · 시행일 2026년 7월 8일'
objects = '운영협의회에서 달빛 독서 교실의 지하 자료실 사용을 7월 8일에 허가했다.'
probes = []


def probe(label, body, expect_source, status, q=query):
    r = query_constraints(q)
    ev = target_evidence(r, body)
    facts = [dict(field=key, clause=item['clause'], matched=item['scope']['matched'], fact=item['source_approval'])
             for key in ('observations', 'excluded_evidence') for item in ev[key] if 'source_approval' in item]
    fit = scoped_state_fit(r, body, ev)['status']
    actual = [row['fact']['state'] for row in facts]
    probes.append(dict(name=label, query=q, body=body, expected_source=expect_source, actual_source=actual,
                       expected_fit=status, actual_fit=fit, facts=facts, passed=expect_source == actual and fit == status))


probe('standalone', grant, ['approved'], 'supported')
probe('plain finite', grant.replace('내줬습니다', '내줬다'), ['approved'], 'supported')
probe('different named recipient in nonpermission statement first', competing + ' ' + grant, ['approved'], 'unknown')
probe('different named recipient in nonpermission statement last', grant + ' ' + competing, ['approved'], 'unknown')
probe('fully named recipient with competitor', competing + ' ' + grant, ['approved'], 'supported', exact)
for prefix in ('극중', '계획상', '전언상', '소설 속'):
    for separator in (' ', '\r\n'):
        probe(prefix + repr(separator), prefix + separator + grant.removeprefix('달빛 '), [], 'unknown')
probe('recognized structural first line', heading + '\n' + objects, ['approved'], 'supported')
probe('same-line heading', heading + ' ' + objects, [], 'unknown')
probe('qualified non-heading', heading + '이라고 추정한다\n' + objects, [], 'unknown')
probe('guarded fiction after header', heading + '\n허구의\n' + objects, [], 'unknown')
probe('role inversion', objects.replace('운영협의회에서 달빛 독서 교실의', '독서 교실에서 달빛 수리 교실의'), ['approved'], 'unknown')
probe('other recipient', grant.replace('독서', '수리'), ['approved'], 'unknown')
probe('other place', grant.replace('지하', '옥상'), ['approved'], 'unknown')
probe('receipt', grant.replace('허가를 내줬습니다.', '허가서를 받았습니다.'), [], 'unknown')
probe('negated report', grant.replace('내줬습니다.', '내줬다고\n기록하지 않았다.'), [], 'unknown')
probe('plan', grant.replace('내줬습니다.', '내줄\n예정입니다.'), [], 'unknown')
probe('question', grant.replace('.', '\n?'), [], 'unknown')
probe('denial', grant.replace('내줬습니다', '내주지 않았다'), ['not_approved'], 'contradicted')
probe('pending', '독서 교실 야간 수업은 아직 허가 여부가 정해지지 않았습니다.', ['uncertain'], 'unknown',
      '독서 교실 야간 수업을 허가받은 자료를 보내 주세요.')
for suffix in ('도', '만'):
    probe('different explicit applicant ' + suffix, competing.replace('교실은', '교실' + suffix) + ' ' + grant, ['approved'], 'unknown')
    probe('fully named query with other applicant ' + suffix, competing.replace('교실은', '교실' + suffix) + ' ' + grant, ['approved'], 'supported', exact)
probe('heading followed by an internally wrapped fiction marker', heading + '\r\n소설\r\n속\r\n' + objects, [], 'unknown')
probe('heading followed by a spaced fiction marker', heading + '\n극 중\n' + grant, [], 'unknown')
probe('same applicant repeated', competing.replace('은빛', '달빛') + ' ' + grant, ['approved'], 'supported')
for suffix in ('에게만', '에서도', '부터', '마저'):
    probe('source mention boundary ' + suffix, f'은빛 독서 교실{suffix} 별도로 연락했다. ' + grant, ['approved'], 'unknown')
for prefix in ('동화 속', '전설 속', '가정문 속', '가령', '예컨대', '허구상'):
    probe('previous exploratory semantic prefix ' + prefix, prefix + '\n' + grant.removeprefix('달빛 '), [], 'unknown')
previous_inputs = read(ROOT / 'reports/spec-review-03/raw-probes.json')
fields = ('name', 'query', 'body', 'expected_source', 'expected_fit')
assert len(previous_inputs) == len(probes) == 43
assert [tuple(p[k] for k in fields) for p in probes] == [tuple(p[k] for k in fields) for p in previous_inputs]
assert all(p['passed'] for p in probes), [p['name'] for p in probes if not p['passed']]
emit('raw-probes.json', probes)

before_path, after_path = [ROOT / f'reports/candidate-04-{suffix}.json' for suffix in ('before', 'after')]
before, after = read(before_path), read(after_path)
code = {p.relative_to(ROOT).as_posix(): sha(p) for p in protected_code_files()}
support = {p: sha(ROOT / p) for p in before['support_source_sha256']}
assert len(code) == 78 and code == before['source_sha256'] == after['source_sha256']
assert support == before['support_source_sha256'] == after['support_source_sha256']
actual = ROOT / 'reports/full-tests-04'
old_run = OLD / read(OLD / 'code-manifest.json')['new_tests_run']
old_ids, base_ids, new_ids = map(idset, (old_run, ROOT / 'reports/baseline-02', actual))
assert old_ids == base_ids and old_ids <= new_ids and len(old_ids) == 853 and len(new_ids) == 871
old_files = sorted((OLD / 'tests').glob('*.py'))
for p in old_files:
    expected = p.read_bytes()
    for a, b, count in FIXTURE_EDITS.get(p.name, ()):
        assert expected.count(a) == count
        expected = expected.replace(a, b)
    assert (ROOT / 'tests' / p.name).read_bytes() == expected
assert len(old_files) == 41
services = sorted((ROOT / 'service/doc_service').rglob('*.py'))
changed = [p.name for p in services if sha(p) != sha(OLD / p.relative_to(ROOT))]
assert set(changed) == {'body_approval.py', 'search_intent.py'}
for name in ('metrics.py', 'evidence_validation.py', 'scope_validation.py'):
    assert sha(ROOT / name) == sha(OLD / name)
saved_old = rows(OLD / 'reports/holdout-01/paired-results.jsonl')
saved = rows(ROOT / 'reports/dev-04/paired-results.jsonl')
assert saved.keys() == saved_old.keys() and len(saved) == 72
constraints = 0
for tid, r in saved.items():
    a, b = [row['improved']['candidate_explanations'] for row in (r, saved_old[tid])]
    qc = query_constraints(r['query'])
    assert a.keys() == b.keys() and all(a[d]['query_constraints'] == b[d]['query_constraints'] == qc for d in a) and a
    constraints += len(a)
docs = {r['doc_id']: r for r in read(ROOT / 'dev/bundle/assets/documents.json')}
refs = {r['evidence_id']: r for r in read(ROOT / 'dev/annotations/evidence-catalog.json')['entries']}
audit = {r['task_id']: r for r in read(ROOT / 'reports/dev-04/evidence-audit.json')['details']}
cohort = []
for tid, did, eid in [('AP047','AO005','E008'), ('AP047','AO008','E012'), ('AP064','AO011','E017')]:
    ref, body = refs[eid], docs[did]['expected_text']
    qc = query_constraints(saved[tid]['query'])
    flat = ' '.join(s.strip() for s in normalize(body).splitlines() if s.strip())
    clause = normalize(ref['quote']).removesuffix('.')
    assert flat.count(clause) == 1
    start = flat.index(clause)
    ex = saved[tid]['improved']['candidate_explanations'][did]
    ev = target_evidence(qc, body)
    assert ev == ex['target_evidence']
    items = [(k, i) for k in ('observations', 'excluded_evidence') for i in ev[k] if i['clause'] == clause]
    assert len(items) == 1
    field, i = items[0]
    f = i['source_approval']
    assert f['normalized_source_span'] == {'start':start,'end':start+len(clause),'terminator':'.'} and f['state'] == ref['state']
    used = [u for u in audit[tid]['used_evidence'] if u['doc_id'] == did and eid in u['matched_evidence_ids']]
    verified = any(u['status'] == 'correct_target' and u['polarity']['status'] == 'matched' for u in used)
    fit = scoped_state_fit(qc, body, ev)['status']
    assert fit == ex['requirement_fit']['status']
    assert (field, fit, verified) == (('observations', 'supported', True) if tid == 'AP047' else ('excluded_evidence', 'unknown', False))
    cohort.append(dict(task=tid, doc=did, evidence=eid, state=f['state'], clause=clause, field=field, scope_match=i['scope']['matched'],
                       span=f['normalized_source_span'], fit=fit, official_business_and_state_verified=verified))

reg = read(ROOT / 'reports/regression-04/result.json')
assert reg['passed'] == reg['executed'] == 61
assert after['result_sha256'] == sha(actual / 'result.json') and after['stdout_sha256'] == sha(actual / 'stdout.txt')
blockers = []
result = dict(passed=True, known_blockers=blockers, reviewed_source_sha256=code, reviewed_support_sha256=support,
              actual_test_run='reports/full-tests-04',actual_result_sha256=sha(actual/'result.json'),
              actual_test_result_sha256=sha(actual/'result.json'),actual_stdout_sha256=sha(actual/'stdout.txt'),
              candidate_before_path=before_path.relative_to(ROOT).as_posix(),candidate_after_path=after_path.relative_to(ROOT).as_posix(),
              candidate_before_sha256=sha(before_path),candidate_after_sha256=sha(after_path),
              original_test_id_checks=dict(original=853, baseline=853, actual=871, added=18, missing=[], original_files=41,
                                           fixtures_with_mechanical_edits=sorted(FIXTURE_EDITS),stdout_order_independently_confirmed=True),
              service_changes=changed, development=dict(tasks=72, saved_candidate_constraints_compared=constraints, cohort=cohort),
              service_regression=dict(executed=61,passed=61,sha256=sha(ROOT/'reports/regression-04/result.json')),
              probe_results=dict(count=len(probes),failed=[p['name'] for p in probes if not p['passed']],sha256=sha(OUT/'raw-probes.json')),
              new_holdout_access=False, search_or_service_calls=0)
pre03 = ROOT / 'reports/candidate-03-archive'
assert all(sha(p) == sha(pre03/p.relative_to(ROOT)) for p in services if p.name != 'body_approval.py')
assert all(sha(p) == sha(pre03/p.relative_to(ROOT)) for p in (ROOT/'tests').glob('*.py') if p.name != 'test_approval_detail.py')
summary, previous_summary = [read(p) for p in (ROOT/'reports/dev-04/summary.json', OLD/'reports/holdout-01/summary.json')]
metrics = {k: [v['hit1_correct'], v['hit3_correct']] for k,v in summary['arms'].items()}
assert all(v == [previous_summary['arms'][k]['hit1_correct'], previous_summary['arms'][k]['hit3_correct']] for k,v in metrics.items())
result['development']['hit1_hit3'] = metrics
result['scope'] = 'Bounded candidate 04 review of the two explicit AP047 permissions, AP064 source uncertainty, and all previously identified contrast failures.'
result['previous_review_03_sha256'] = sha(ROOT/'reports/spec-review-03/review.json')
result['prior_probe_inputs_and_expectations_unchanged'] = True
result['coverage_limits'] = 'Finite Korean source and binding grammar. AP064 deictic query remains unbound. The 43 passing contrasts cover the recorded surface forms.'
emit('review.json', result)
print(len(code), len(support), result['probe_results'], sha(OUT/'review.json'))

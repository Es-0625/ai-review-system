"""Bounded independent CQ-01 re-review; no current holdout content access."""
import ast
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('quality_review_helpers', ROOT / 'reports/code-quality-verify.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
read, sha, save = helper.read, helper.digest, helper.write_new
before = helper.inventory()
save('code-quality-source-before-02.json', {'captured_at_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': before})
checks = []
def check(name, condition, details=None):
    checks.append({'name': name, 'passed': bool(condition), 'details': details})

first = read(ROOT / 'reports/code-quality-review-01.json')
preserved = {
    'code-quality-review-01.json': 'e891a6d6495b3370ff9eb7119380d2309193cf501972714458348c02a92eb8c5',
    'code-quality-review-01.md': 'd6eca70911560c23eb97d76ee8cfda9b7569ca4adc57df74bdb75e2e066d767e',
    **first['evidence_sha256'],
}
check('first failed quality review and all its evidence unchanged', all(sha(ROOT / 'reports' / name) == digest for name, digest in preserved.items()))
review = read(ROOT / 'reports/spec-review-02/review.json')
check('passed spec-review-02 exact supplied hash and current map',
      sha(ROOT / 'reports/spec-review-02/review.json') == 'c5fe4daa8f8af8d64e4c162081d5b106ccdc1190cbf1d920be11eb8468f5e236'
      and review['passed'] is True and review['known_blockers'] == [] and review['reviewed_source_sha256'] == before)
changed = sorted(name for name in before if before[name] != first['reviewed_source_sha256'][name])
check('only three declared protected files changed', changed == ['EVIDENCE-CONTRACT.md', 'service/doc_service/search_scope.py', 'tests/test_recall_report_guards.py'], changed)
scope_snapshot = ROOT / 'reports/dev-01/code-snapshot/service/doc_service/search_scope.py'
check('first reviewed production snapshot has original reviewed hash', sha(scope_snapshot) == first['reviewed_source_sha256']['service/doc_service/search_scope.py'])
old_tree = ast.parse(scope_snapshot.read_text('utf8'))
new_tree = ast.parse((ROOT / 'service/doc_service/search_scope.py').read_text('utf8'))
def functions(tree):
    return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.FunctionDef)}
def assignments(tree):
    return {ast.dump(n.targets[0], include_attributes=False): ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.Assign)}
check('every production function including whole-prefix and tail validation unchanged', functions(old_tree) == functions(new_tree))
a, b = assignments(old_tree), assignments(new_tree)
check('sole production assignment change is REPORT_PREFIX_ROLE', set(a) == set(b) and [key for key in a if a[key] != b[key]] == ["Name(id='REPORT_PREFIX_ROLE', ctx=Store())"])
audit = helper.load_module('quality_final_audit', ROOT / 'post_run_audit.py')
check('complete 63-file inventory matches auditor inventory', len(before) == 63 and set(before) == audit.protected_paths(ROOT))
cb, ca = (read(ROOT / 'reports' / name) for name in ('candidate-02-before.json', 'candidate-02-after.json'))
check('current map equals actual full-run before and after maps', before == cb['source_sha256'] == ca['source_sha256'])
full = read(ROOT / 'reports/full-tests-02/result.json')
stdout = (ROOT / 'reports/full-tests-02/stdout.txt').read_text('utf8')
ids = re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$', stdout, re.M)
prior_ids = set(read(ROOT / 'reports/full-tests-01/result.json')['successful_tests'])
baseline_ids = set(read(ROOT / 'reports/baseline-01/result.json')['successful_tests'])
check('actual 720 result/stdout IDs agree; all prior 718 and baseline 663 retained',
      full['success'] is True and full['executed'] == full['passed'] == len(ids) == len(set(ids)) == 720
      and ids == full['successful_tests'] and not any(full[k] for k in ('errors', 'failures', 'skipped'))
      and prior_ids <= set(ids) and baseline_ids <= set(ids) and len(set(ids) - prior_ids) == 2)
check('full-run candidate provenance and chronology match actual artifacts',
      ca['before_sha256'] == sha(ROOT / 'reports/candidate-02-before.json')
      and ca['result_sha256'] == sha(ROOT / 'reports/full-tests-02/result.json')
      and ca['stdout_sha256'] == sha(ROOT / 'reports/full-tests-02/stdout.txt')
      and datetime.fromisoformat(cb['captured_at_utc']) < datetime.fromisoformat(full['finished_at_utc']) < datetime.fromisoformat(ca['captured_at_utc']))
red, green = (read(ROOT / 'reports' / folder / 'result.json') for folder in ('prefix-red-01', 'prefix-green-01'))
check('recorded RED 19 failed assertions and GREEN 9/9 preserved', len(red['failures']) == 19 and not red['errors']
      and green['executed'] == green['passed'] == 9 and green['success'] and not green['failures'] and not green['errors'])
dev = read(ROOT / 'reports/dev-02/summary.json')
dev_manifest = {item['path']: item['sha256'] for item in read(ROOT / 'reports/dev-02/run-input-manifest.json')['files']}
code_names = [name for name in before if name.startswith(('service/', 'tests/')) or name in ('metrics.py', 'run_comparison.py', 'evidence_validation.py', 'scope_validation.py')]
check('dev-02 consumes current code and retains reported three-arm metrics',
      all(dev_manifest.get(name) == before[name] for name in code_names) and dev['status'] == 'completed'
      and dev['old_baselines_exact_response_match'] is True
      and [(dev['arms'][arm]['hit1_correct'], dev['arms'][arm]['hit3_correct']) for arm in ('body', 'metadata', 'improved')] == [(43, 55), (40, 56), (55, 60)])
reg = read(ROOT / 'reports/regression-02/result.json')
reglog = (ROOT / 'reports/regression-02/unittest.log').read_text('utf8')
regids = re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$', reglog, re.M)
check('stored service regression actual 61/61 IDs and exit zero', reg['passed'] == reg['executed'] == len(regids) == 61
      and reg['exit_code'] == 0 and set(regids) == set(reg['successful_tests']) and not reg['errors'] and not reg['failures'])
helper.load_module('quality_final', ROOT / 'service/doc_service/__init__.py', package=True)
import quality_final.search_intent as intent

probes = []
def probe(name, query, text, expected, fit=None):
    result = intent.target_evidence(intent.query_constraints(query), text)
    states = [item['state'] for item in result['observations']]
    fits = [item['fit']['status'] for item in result['observations']]
    passed = states == expected and (fit is None or fits == fit)
    probes.append({'name': name, 'query': query, 'text': text, 'expected_states': expected, 'expected_fit': fit, 'passed': passed, 'result': result})

for record in read(ROOT / 'reports/code-quality-initial-verification.json')['initial_probes']:
    probe('CQ-01 original subject reproduction', record['query'], record['text'], [item['state'] for item in record['base']['evidence']['observations']], ['supported'])
for record in read(ROOT / 'reports/code-quality-possessive-probes.json')['probes']:
    probe('CQ-01 natural possessive reproduction', record['query'], record['text'], ['done'], ['supported'])
query = '푸른 선반 배포를 완료한 자료'
for prefix, expected in (
    ('안전점검반은 ', ['done']),
    ('가정한 안전점검반은 ', ['uncertain']),
    ('가정하니안전점검반은 ', ['uncertain']),
    ('상상 속 시설지원실은 ', ['uncertain']),
    ('확인되지 않은 보고에 따르면 ', ['uncertain']),
):
    probe('complete supported actor/prefix gate', query, prefix + '푸른 선반의 배포를 마쳤다고 보고했다.', expected)
for tail, expected in (
    ('안전점검반의 완료 보고가 접수되었다', ['done']),
    ('안전점검반의 완료 보고가 접수되지 않았다', ['uncertain']),
    ('안전점검반의 완료 보고가 접수될 예정이다', ['uncertain']),
    ('안전점검반의 완료 보고가 접수됐다는 주장은 미확인이다', ['uncertain']),
):
    probe('whole receipt tail qualification', query, '푸른 선반의 배포를 마쳤다는 ' + tail + '.', expected)
probe('different target reference is not borrowed', query,
      '푸른 선반 배포를 참고한 붉은 상자 배포를 마쳤다고 보고했다.', [])
probe('explicit negative completion survives', '푸른 선반 배포 완료 여부', '푸른 선반의 배포는 끝나지 않았다.', ['not_done'])
probe('hypothetical negative completion remains uncertain', '푸른 선반 배포 완료 여부',
      '가정한 시설지원실은 푸른 선반의 배포는 끝나지 않았다.', ['uncertain'])
probe('partial report cannot establish whole fit', '푸른 선반 열 개 전체 정비를 완료한 자료',
      '자료운영반은 푸른 선반 열 개 중 앞 세 개를 정비했다고 보고했다.', ['done'], ['unknown'])
save('code-quality-probes-02.json', {'passed': all(row['passed'] for row in probes), 'executed': len(probes), 'probes': probes,
                                  'new_holdout_content_read': False, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0})
with (ROOT / 'reports/code-quality-probes-02.log').open('x', encoding='utf8') as log:
    for i, row in enumerate(probes, 1):
        log.write(f"{i:02d} {'PASS' if row['passed'] else 'FAIL'} {row['name']}: {row['text']}\n")
    log.write(f"{sum(row['passed'] for row in probes)}/{len(probes)} independent function probes passed. No whole service, search, scoring, audit or seal calls.\n")
check('all independent CQ-01 and modality/source controls passed', all(row['passed'] for row in probes), {'executed': len(probes)})
after = helper.inventory()
check('protected source unchanged throughout re-review', after == before)
check('all first failed artifacts still unchanged', all(sha(ROOT / 'reports' / name) == digest for name, digest in preserved.items()))
save('code-quality-source-after-02.json', {'captured_at_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': after})
save('code-quality-verification-02.json', {'passed': all(row['passed'] for row in checks), 'checks': checks,
                                        'preserved_first_review_sha256': preserved, 'changed_protected_paths': changed,
                                        'independent_probes': len(probes), 'full_suite_reexecutions': 0,
                                        'new_holdout_content_read': False, 'actual_audit_executions': 0})
print(json.dumps({'passed': all(row['passed'] for row in checks), 'checks': len(checks),
                  'failed_checks': [row for row in checks if not row['passed']],
                  'independent_probes': len(probes), 'probe_failures': [row for row in probes if not row['passed']],
                  'source_unchanged': before == after}, ensure_ascii=False, indent=2))

"""Independent bounded specification checks. Never opens NEW holdout content."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import contextlib
import hashlib
import json
import re
import sys
import unittest

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BASE = ROOT.parent / '2026-11-14-01'
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT), str(ROOT / 'service'), str(ROOT / 'tests')]
import post_run_audit as audit
from run_comparison import protected_code_files, code_files
from run_search_tests import RecordingResult
from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_focus import question_focus
from doc_service.search_scope import reporting_actor, closed_report_tail


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def source_map():
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(protected_code_files())}


CHECKS = []


def check(name, passed, evidence=None):
    CHECKS.append({'name': name, 'passed': bool(passed), 'evidence': evidence})


before = source_map()
save('source-before.json', {'captured_at_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': before})
check('complete protected inventories agree and count 63', set(before) == audit.protected_paths(ROOT) and len(before) == 63)
candidate_before = read(ROOT / 'reports/candidate-01-before.json')
candidate_after = read(ROOT / 'reports/candidate-01-after.json')
check('actual full-run before/after/current source maps match', before == candidate_before['source_sha256'] == candidate_after['source_sha256'])
check('full-run candidate record hashes real source/result/stdout files',
      candidate_after['before_sha256'] == sha(ROOT / 'reports/candidate-01-before.json')
      and candidate_after['result_sha256'] == sha(ROOT / 'reports/full-tests-01/result.json')
      and candidate_after['stdout_sha256'] == sha(ROOT / 'reports/full-tests-01/stdout.txt'))

results = {}
for name, expected in [('baseline-01', 663), ('full-tests-01', 718)]:
    directory = ROOT / 'reports' / name
    result, log = read(directory / 'result.json'), (directory / 'stdout.txt').read_text('utf-8')
    logged = re.findall(r'^test\S+ \(([^)]+)\) \.\.\. ok$', log, re.M)
    ids = result['successful_tests']
    check(name + ' actual JSON and stdout agree',
          result['executed'] == result['passed'] == len(ids) == len(set(ids)) == expected
          and result['success'] is True and not result['failures'] and not result['errors'] and not result['skipped']
          and ids == logged and re.search(r'Ran ' + str(expected) + r' tests in .*\n\nOK\s*$', log) is not None,
          {'executed': result['executed'], 'logged': len(logged), 'result_sha256': sha(directory/'result.json'), 'stdout_sha256': sha(directory/'stdout.txt')})
    results[name] = result
baseline_ids = set(results['baseline-01']['successful_tests'])
final_ids = set(results['full-tests-01']['successful_tests'])
new_ids = final_ids - baseline_ids
check('all original 663 IDs preserved; exactly 25 service and 30 audit tests added',
      baseline_ids <= final_ids and len(new_ids) == 55
      and sum(i.startswith('test_recall_report_') for i in new_ids) == 25
      and sum(i.startswith('test_audit_review_reference.') for i in new_ids) == 30)
check('baseline IDs equal immutable previous selected run',
      baseline_ids == set(read(BASE/'reports/new-tests-final/result.json')['successful_tests']))
times = [candidate_before['captured_at_utc'], results['full-tests-01']['finished_at_utc'], candidate_after['captured_at_utc']]
check('full-run chronology is bracketed by matching source snapshots',
      all(datetime.fromisoformat(a) < datetime.fromisoformat(b) for a,b in zip(times,times[1:])), times)
old_tests = list((BASE/'tests').glob('*.py'))
test_differences = []
for path in old_tests:
    old, new = path.read_text('utf-8'), (ROOT/'tests'/path.name).read_text('utf-8')
    if old != new:
        test_differences.append(path.name)
        check('original expectation preservation ' + path.name,
              path.name in {'test_target_report_assertions.py','test_target_report_focus.py'}
              and old.replace("'dev/", "'report-dev/") == new)
check('27 original test files preserved with only two declared fixture relocations',
      len(old_tests) == 27 and set(test_differences) == {'test_target_report_assertions.py','test_target_report_focus.py'})
service_changed = [p.relative_to(BASE).as_posix() for p in (BASE/'service/doc_service').rglob('*.py')
                   if p.read_bytes() != (ROOT/p.relative_to(BASE)).read_bytes()]
check('only requested service files changed', set(service_changed) == {'service/doc_service/search_focus.py','service/doc_service/search_scope.py'}, service_changed)
for name in ['metrics.py','evidence_validation.py','scope_validation.py']:
    check('independent semantic criteria unchanged: '+name, sha(ROOT/name)==sha(BASE/name))
protected_service = '\n'.join((ROOT/p).read_text('utf-8') for p in service_changed)
check('no corpus IDs or gold-input fields embedded in service patch',
      re.search(r'\b(?:AE|AF|AG|AH)\d{3}\b|business_id|accepted_document_ids|evidence-catalog|queries-reviewed', protected_service) is None)
for source, destination in [('holdout/bundle','dev/bundle'),('holdout/annotations','dev/annotations'),('dev','report-dev')]:
    old_paths = {p.relative_to(BASE/source).as_posix(): sha(p) for p in (BASE/source).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    new_paths = {p.relative_to(ROOT/destination).as_posix(): sha(p) for p in (ROOT/destination).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    check('byte-preserved promotion '+source+' to '+destination, old_paths==new_paths, {'files': len(old_paths)})
manifest = {r['path']:r['sha256'] for r in read(ROOT/'reports/dev-01/run-input-manifest.json')['files']}
check('actual dev run source snapshot matches reviewed code', all(manifest[p.relative_to(ROOT).as_posix()]==sha(p) for p in code_files()))
dev = read(ROOT/'reports/dev-01/summary.json')
check('dev completed once with reported 60-answerable metrics and preserved baseline responses',
      dev['status']=='completed' and dev['answerable_total']==60 and dev['unanswerable_total']==12
      and dev['old_baselines_exact_response_match'] is True
      and [(dev['arms'][a]['hit1_correct'],dev['arms'][a]['hit3_correct']) for a in ['body','metadata','improved']]==[(43,55),(40,56),(55,60)],
      {a:dev['arms'][a] for a in ['body','metadata','improved']})
regression = read(ROOT/'reports/regression-01/result.json')
check('stored service regression is actual 61/61', regression['executed']==regression['passed']==61 and regression['exit_code']==0
      and len(set(regression['successful_tests']))==61 and not regression['errors'] and not regression['failures'])
preparation = read(ROOT/'reports/post-run-audit-preparation-01.json')
check('auditor preparation hash and 55 selftests match current code', preparation['passed'] is True
      and preparation['auditor_script_sha256']==sha(ROOT/'post_run_audit.py') and preparation['selftests_executed']==55
      and all(sha(ROOT/name)==digest for name,digest in preparation['selftest_sources_sha256'].items()))
check('actual NEW holdout/audit not executed at review', not (ROOT/'reports/holdout-attempt.json').exists()
      and not (ROOT/'reports/post-run-audit-started-01.json').exists() and not (ROOT/'reports/post-run-audit-01.json').exists())
save('artifact-verification.json', {'checks':CHECKS, 'passed':all(c['passed'] for c in CHECKS), 'new_test_ids':sorted(new_ids), 'new_holdout_content_read':False})

suite = unittest.TestSuite()
loader = unittest.defaultTestLoader
for name in ['test_recall_report_target','test_recall_report_facts','test_recall_report_guards','test_audit_review_reference']:
    suite.addTests(loader.loadTestsFromName(name))
with (OUT/'targeted-stdout.txt').open('x',encoding='utf-8') as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
    tested = unittest.TextTestRunner(stream=stream,verbosity=2,resultclass=RecordingResult).run(suite)
save('targeted-result.json', {'executed':tested.testsRun,'passed':len(tested.successful_tests),'successful_tests':tested.successful_tests,
                            'failures':[(str(t),s) for t,s in tested.failures],'errors':[(str(t),s) for t,s in tested.errors],
                            'skipped':[(str(t),s) for t,s in tested.skipped],'success':tested.wasSuccessful()})
print(json.dumps({'artifact_checks':len(CHECKS),'artifact_failures':[c['name'] for c in CHECKS if not c['passed']],
                  'targeted_executed':tested.testsRun,'targeted_passed':len(tested.successful_tests)},ensure_ascii=False))

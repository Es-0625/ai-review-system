"""Check unchanged baselines and original test expectations, without executing service."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json
from post_run_audit import BASELINE_RUN, BASELINE_TEST_FLOOR
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-14-03'

# Exact byte substitutions only. All bytes outside these fixture migrations
# must match the previous execution, including every semantic assertion.
FIXTURE_EDITS={
    'test_execution_fact_reports.py': (
        (b"'dev/bundle/tasks.json'", b"'execution-fact-dev/bundle/tasks.json'", 1),
        (b"'dev/bundle/assets/documents.json'", b"'execution-fact-dev/bundle/assets/documents.json'", 1),
        (b"'dev/annotations/evidence-catalog.json'", b"'execution-fact-dev/annotations/evidence-catalog.json'", 1),
    ),
    'test_execution_fact_target.py': (
        (b"'dev/bundle/tasks.json'", b"'execution-fact-dev/bundle/tasks.json'", 1),
        (b"'dev/bundle/assets/documents.json'", b"'execution-fact-dev/bundle/assets/documents.json'", 1),
        (b"'dev/annotations/evidence-catalog.json'", b"'execution-fact-dev/annotations/evidence-catalog.json'", 1),
    ),
    'test_audit_review_reference.py': (
        (b'fixture = self.fixture(counts=(720, 721))', b'fixture = self.fixture(counts=(765, 766))', 2),
    ),
    'test_audit_baseline_selection.py': (
        (b"old, current = parent / '2026-11-14-02', parent / '2026-11-14-03'", b"old, current = parent / '2026-11-14-03', parent / '2026-11-18-01'", 1),
        (b"'test_recall_report_facts.py'", b"'test_execution_fact_reports.py'", 2),
        (b"'test_recall_report_target.py'", b"'test_execution_fact_target.py'", 1),
        (b'b"(ROOT / \'dev/bundle/tasks.json\')\\n(ROOT / \'dev/bundle/assets/documents.json\')\\n"', b'b"(ROOT / \'dev/bundle/tasks.json\')\\n(ROOT / \'dev/bundle/assets/documents.json\')\\n(ROOT / \'dev/annotations/evidence-catalog.json\')\\n"', 2),
        (b'b"        for folder, count, second in ((\'baseline-01\', counts[0], 1), (\'actual-final\', counts[1], 2)):\\n"', b'b"        for folder, count, second in ((getattr(module, \'BASELINE_RUN\', \'baseline-01\'), counts[0], 1), (\'actual-final\', counts[1], 2)):\\n"', 1),
        (b'b"        fixture = self.fixture(counts=(663, 664))\\n"', b'b"        fixture = self.fixture(counts=(720, 721))\\n"', 2),
        (b"if name.startswith('test_recall_report_'):", b"if name.startswith('test_execution_fact_'):", 1),
        (b'expected = expected.replace(b"\'dev/bundle/", b"\'recall-report-dev/bundle/")', b'expected = expected.replace(b"\'dev/", b"\'execution-fact-dev/")', 1),
        (b'                expected = expected.replace(b"((\'baseline-01\', counts[0], 1)", b"((getattr(module, \'BASELINE_RUN\', \'baseline-01\'), counts[0], 1)")\n', b'', 1),
        (b"expected = expected.replace(b'counts=(663, 664)', b'counts=(720, 721)')", b"expected = expected.replace(b'counts=(720, 721)', b'counts=(765, 766)')", 1),
        (b'range(720)', b'range(765)', 1),
        (b'executed=720, passed=720', b'executed=765, passed=765', 1),
        (b"self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 720)", b"self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 765)", 1),
    ),
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    out=(ROOT/a.output).resolve();assert out.is_relative_to(ROOT/'reports') and not out.exists()
    failures=[];test_files=[]
    for old in sorted((OLD/'tests').glob('*.py')):
        new=ROOT/'tests'/old.name;expected=old.read_bytes()
        edits=[]
        for before,after,count in FIXTURE_EDITS.get(old.name,()):
            matches=expected.count(before)
            if matches!=count:failures.append('Fixture source occurrence count differs: '+old.name)
            expected=expected.replace(before,after)
            edits.append({'before':before.decode('utf8'),'after':after.decode('utf8'),
                          'expected_occurrences':count,'actual_occurrences':matches})
        okay=new.is_file() and new.read_bytes()==expected
        if not okay:failures.append('Original test expectation changed: '+old.name)
        test_files.append({'path':new.relative_to(ROOT).as_posix(),'mechanical_fixture_edits':edits,'preserved':okay,
                           'original_sha256':sha(old),'expected_migrated_sha256':hashlib.sha256(expected).hexdigest(),
                           'actual_sha256':sha(new) if new.is_file() else None})
    previous_seal=json.loads((OLD/'code-manifest.json').read_text(encoding='utf8'))
    previous_run=(OLD/previous_seal['new_tests_run']).resolve()
    assert previous_run.is_relative_to((OLD/'reports').resolve()),'Previous baseline reference must remain under reports'
    baseline_run=ROOT/'reports'/BASELINE_RUN
    previous_path,baseline_path=previous_run/'result.json',baseline_run/'result.json'
    previous,baseline=(json.loads(path.read_text(encoding='utf8')) for path in (previous_path,baseline_path))
    for label,value in (('previous sealed tests',previous),('baseline',baseline)):
        identifiers=value.get('successful_tests',[])
        valid=(value.get('success') is True and all(value.get(key)==[] for key in ('failures','errors','skipped'))
               and type(value.get('executed')) is int and value['executed']>=BASELINE_TEST_FLOOR
               and value.get('passed')==value['executed']==len(identifiers)==len(set(identifiers)))
        if not valid:failures.append('Invalid '+label+' successful test record')
    previous_ids,baseline_ids=set(previous.get('successful_tests',[])),set(baseline.get('successful_tests',[]))
    missing_ids,extra_ids=sorted(previous_ids-baseline_ids),sorted(baseline_ids-previous_ids)
    if missing_ids or extra_ids:failures.append('Original baseline test identifiers changed')
    baseline_check={'baseline_run':baseline_run.relative_to(ROOT).as_posix(),
                    'reference_run':'../'+OLD.name+'/'+previous_run.relative_to(OLD).as_posix(),
                    'baseline_result_sha256':sha(baseline_path),'reference_result_sha256':sha(previous_path),
                    'original':len(previous_ids),'actual':len(baseline_ids),'preserved':len(previous_ids&baseline_ids),
                    'missing_ids':missing_ids,'extra_ids':extra_ids}
    stable=['service/doc_service/search.py','service/doc_service/completion_scope.py','metrics.py','evidence_validation.py','scope_validation.py']
    stable_checks=[]
    for name in stable:
        same=sha(ROOT/name)==sha(OLD/name)
        if not same:failures.append('Protected semantics changed: '+name)
        stable_checks.append({'path':name,'unchanged':same,'sha256':sha(ROOT/name)})
    service_changes=[]
    for new in sorted((ROOT/'service/doc_service').rglob('*.py')):
        old=OLD/new.relative_to(ROOT)
        if not old.exists() or sha(new)!=sha(old):service_changes.append(new.relative_to(ROOT).as_posix())
    result={'passed':not failures,'verified_at_utc':datetime.now(timezone.utc).isoformat(),'failures':failures,
            'reference_execution':'../'+OLD.name,'original_test_files':test_files,'baseline_ids':baseline_check,
            'unchanged_semantics':stable_checks,'changed_service_files':service_changes,
            'search_calls':0,'service_calls':0}
    with out.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'passed':result['passed'],'original_test_files':len(test_files),'service_changes':service_changes})
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())

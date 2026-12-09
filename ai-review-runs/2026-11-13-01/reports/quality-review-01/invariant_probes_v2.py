"""Independent bounded quality checks. No development/evaluation comparison."""
import ast
from collections import Counter
from copy import deepcopy
import hashlib
import inspect
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-12-02'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
import run_comparison
import seal_inputs
from doc_service import search
from doc_service.dispatcher import Service
from doc_service.repository import Repository
from doc_service.search_intent import explain, query_constraints, target_evidence
from metrics import evaluate, summarize


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def functions(path):
    return {n.name: n for n in ast.parse(path.read_text(encoding='utf-8')).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def static_contracts():
    changed = []
    service_hashes = {}
    for path in sorted((ROOT / 'service/doc_service').glob('*.py')):
        relative = path.relative_to(ROOT).as_posix()
        old = OLD / relative
        same = old.exists() and path.read_bytes() == old.read_bytes()
        service_hashes[relative] = {'new': digest(path), 'old': digest(old) if old.exists() else None, 'byte_identical': same}
        if not same:
            changed.append(relative)
    assert changed == ['service/doc_service/completion_scope.py', 'service/doc_service/search_focus.py', 'service/doc_service/search_intent.py', 'service/doc_service/search_scope.py']
    newer, older = (functions(base / 'service/doc_service/search_intent.py') for base in (ROOT, OLD))
    names = ['normalize', 'terms', 'clauses', 'is_negative', 'action_set', 'primary_role', 'time_fit']
    identical_functions = {name: ast.dump(newer[name]) == ast.dump(older[name]) for name in names}
    assert all(identical_functions.values())
    score_nodes = {}
    for name in ('bands', 'lexical_fraction', 'score'):
        nodes = [next(n for n in ast.walk(funcs['explain']) if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)) for funcs in (newer, older)]
        score_nodes[name] = ast.dump(nodes[0]) == ast.dump(nodes[1])
    assert all(score_nodes.values())
    prior_focus=(OLD/'service/doc_service/search_focus.py').read_text(encoding='utf-8')
    expected_focus=prior_focus.replace('import re\n', 'import re\nfrom .completion_scope import is_count_punctuation\n', 1)
    expected_focus=expected_focus.replace("        elif char in '.!?。':\n", "        elif char in '.!?。':\n            if is_count_punctuation(text, index, index + 1):\n                continue\n", 1)
    assert expected_focus == (ROOT/'service/doc_service/search_focus.py').read_text(encoding='utf-8')
    default = inspect.signature(Service.__init__).parameters['search_mode'].default
    assert default == 'metadata'
    # Baseline source assertions are preserved, with only the approved new
    # partial-scope contract and relocated old development fixtures permitted.
    prior_tests = {}
    for old in sorted((OLD / 'tests').glob('*.py')):
        current = ROOT / 'tests' / old.name
        left, right = old.read_text(encoding='utf-8'), current.read_text(encoding='utf-8')
        if old.name == 'test_focus_polarity.py':
            left = left.replace("ROOT / 'dev/bundle/", "ROOT / 'polarity-dev/bundle/")
        if old.name == 'test_search_improved.py':
            original = "self.assertEqual(self.explain('모란 교육을 모두 완료한 기록',document('모란 교육 기록\\n전체 교육의 일부 과정만 완료했다.'))['state']['status'],'contradicted')"
            assert original in left
            left = left.replace(original, original.replace("'contradicted')", "'unknown')"))
        prior_tests[old.name] = left == right
    assert all(prior_tests.values())
    relocated_fixtures = {}
    for suffix in ('tasks.json', 'assets/documents.json'):
        old, new = OLD/'dev/bundle'/suffix, ROOT/'polarity-dev/bundle'/suffix
        relocated_fixtures[suffix] = digest(old) == digest(new)
    assert all(relocated_fixtures.values())
    return dict(focus_change_only_count_punctuation=True, service_file_comparison=service_hashes, changed_service_paths=changed,
                preserved_function_ast=identical_functions, preserved_score_ast=score_nodes,
                default_search_mode=default, preserved_prior_test_sources=prior_tests,
                relocated_test_fixtures_byte_identical=relocated_fixtures,
                metrics_byte_identical=(ROOT/'metrics.py').read_bytes() == (OLD/'metrics.py').read_bytes())


def pure_function_checks():
    body = '수온 계기 교체는 앞 네 대 모두 완료했다.'
    document = dict(text=body, metadata=dict(title='검토용 수온 계기', category='검토 기록', tags=['교체', '검토']))
    original = deepcopy(document)
    queries = ['수온 계기 교체 열 대 전체를 완료한 기록', '수온 계기 교체 열 대 전체가 미완료인 기록',
               '수온 계기 교체 앞 네 대를 완료한 기록', '수온 계기 교체 앞 네 대가 미완료인 기록',
               '수온 계기 교체 완료 여부']
    observed = []
    results = []
    for query in queries:
        result = explain(query, document)
        results.append(result)
        assert document == original
        items = result['target_evidence']['observations']
        assert len(items) == 1
        assert items[0]['state'] == items[0]['observed_state'] == 'done'
        observed.append((items[0]['state'], items[0]['claim_scope']))
        constraints = query_constraints(query)
        before = deepcopy(constraints)
        target_evidence(constraints, body)
        assert constraints == before
    assert all(item == observed[0] for item in observed)
    expected = ['unknown', 'unknown', 'supported', 'contradicted', 'unknown']
    assert [r['requirement_fit']['status'] for r in results] == expected
    baseline = deepcopy(results[0])
    results[0]['query_constraints']['requested_scope']['quantity'] = 999
    results[0]['target_evidence']['observations'][0]['claim_scope']['quantity'] = 999
    assert explain(queries[0], document) == baseline
    # Scope conflicts, unrelated extents, role and time remain independent.
    conflict = explain('수온 계기 교체 열 대 전체를 완료한 기록',
                       dict(text='수온 계기 교체 열 대 전체는 완료했다. 수온 계기 교체 열 대 전체는 미완료다.', metadata=original['metadata']))
    assert conflict['requirement_fit']['status'] == 'unknown'
    independent = explain('9월 12일 수온 계기 교체 열 대 전체를 완료한 회의록',
                          dict(text='제안 초안\n수온 계기 교체 열 대 전체를 9월 13일 완료했다.', metadata=original['metadata']))
    assert independent['requirement_fit']['status'] == 'supported'
    assert independent['state']['status'] == independent['time']['status'] == 'contradicted'
    return dict(observation_query_invariance=True, request_and_document_inputs_unmodified=True,
                fresh_calls_have_no_shared_mutable_state=True, same_scope_conflict_unknown=True,
                requirement_role_and_time_separate=True, observed=observed, fits=expected)


def repository_checks(destination):
    results = {}
    for mode in ('body', 'metadata', 'improved'):
        repo = Repository(destination / ('state-' + mode), '2026-11-11T00:00:00Z')
        svc = SimpleNamespace(repo=repo, search_mode=mode, quotas={'monthly_queries': 2}, hook=lambda *args: None)
        docs = []
        for ident, owner, state, version in [('LIVE', 'A', 'ready', 1), ('OTHER', 'B', 'ready', 1),
                                               ('DELETED', 'A', 'deleted', 1), ('STALE', 'A', 'ready', 2)]:
            doc = dict(doc_id=ident, owner_id=owner, state=state, version=version,
                       text='수온 계기 교체 앞 네 대는 완료했다.',
                       metadata={'title':'수온 계기 교체', 'category':'기록', 'tags':['교체']},
                       original_sha256=('a' if owner == 'A' else 'b') * 64, size_bytes=123)
            docs.append(doc)
            repo.put('documents', owner, ident, doc)
            search.rebuild(svc, doc)
            if ident == 'STALE':
                stale = repo.get('search_index', owner, ident)
                stale['version'] = 1
                repo.put('search_index', owner, ident, stale)
        before = repo.inspect()
        args = {'query':'수온 계기 교체 앞 네 대를 완료한 기록', 'limit':20}
        request_before = deepcopy(args)
        first = search.search(svc, 'A', args, 'review-query')
        replay = search.search(svc, 'A', args, 'review-query')
        assert args == request_before and first == replay
        assert [r['doc_id'] for r in first['results']] == ['LIVE']
        assert all(r['version'] == r['indexed_version'] == 1 for r in first['results'])
        assert repo.inspect() == before
        assert repo.usage('A')['monthly_queries'] == 1 and repo.usage('B')['monthly_queries'] == 0
        live = next(d for d in docs if d['doc_id'] == 'LIVE')
        expected_score = explain(args['query'], live)['score'] if mode == 'improved' else sum(
            Counter(search.tokens(search.index_content(svc, live))).get(t,0) for t in search.tokens(args['query']))
        assert first['results'][0]['score'] == expected_score
        first['results'][0]['metadata']['title'] = 'tampered response'
        assert repo.get_document('A', 'LIVE')['metadata']['title'] == '수온 계기 교체'
        results[mode] = dict(owner_visibility=True, deleted_and_stale_omitted=True, docs_index_clock_unchanged=True,
                             replay_counted_once=True, response_mutation_cannot_modify_repository=True, expected_score=expected_score)
        repo.close()
    return results


def guard_checks(destination):
    sandbox = destination/'guard-sandbox'
    sandbox.mkdir()
    (sandbox/'reports').mkdir()
    with patch.object(run_comparison, 'ROOT', sandbox):
        run_comparison.claim_holdout_attempt(sandbox/'reports'/'one')
        try:
            run_comparison.claim_holdout_attempt(sandbox/'reports'/'two')
        except FileExistsError:
            second_rejected = True
        else:
            second_rejected = False
        assert second_rejected and not (sandbox/'reports'/'two').exists()
        source = sandbox/'a.py'
        source.write_text('x=1\n', encoding='utf-8')
        missing = sandbox/'b.py'
        missing.write_text('x=2\n', encoding='utf-8')
        manifest = sandbox/'manifest.json'
        write(manifest, {'files':[{'path':'a.py', 'sha256':digest(source)}]})
        run_comparison.check_manifest(manifest,[source])
        try:
            run_comparison.check_manifest(manifest,[source,missing])
        except AssertionError:
            incomplete_rejected=True
        else:
            incomplete_rejected=False
        assert incomplete_rejected
        source.write_text('x=3\n',encoding='utf-8')
        try:
            run_comparison.check_manifest(manifest,[source])
        except AssertionError:
            change_rejected=True
        else:
            change_rejected=False
        assert change_rejected
    with patch.object(seal_inputs, 'ROOT', sandbox):
        seal_inputs.require_complete_review({'a.py':digest(source)},[source])
        try:
            seal_inputs.require_complete_review({'a.py':digest(source)},[source,missing])
        except AssertionError:
            coverage_rejected=True
        else:
            coverage_rejected=False
        assert coverage_rejected
    protected={p.relative_to(ROOT).as_posix() for p in run_comparison.protected_code_files()}
    required={'PLAN.md','EVIDENCE-CONTRACT.md','scope_validation.py','evidence_validation.py','metrics.py',
              'run_comparison.py','build_holdout.py','seal_inputs.py','run_search_tests.py',
              'tests/test_requirement_validation.py','tests/test_completion_scope.py'}
    assert required <= protected
    assert {p.relative_to(ROOT).as_posix() for p in (ROOT/'service/doc_service').glob('*.py')} <= protected
    assert {p.relative_to(ROOT).as_posix() for p in (ROOT/'tests').glob('*.py')} <= protected
    return dict(second_claim_rejected=True, manifest_omission_rejected=True, manifest_change_rejected=True,
                incomplete_review_hashes_rejected=True, protected_coverage_complete=True,
                no_trial_instance_or_comparison_executed=True)


def metric_checks():
    positive=dict(task_id='positive',accepted_document_ids=['B'],answerability='answerable')
    negative=dict(task_id='negative',accepted_document_ids=[],answerability='unanswerable')
    failure={'ok':False, 'data':None}
    good={'ok':True,'data':{'results':[{'doc_id':'B','score':3}]}}
    empty={'ok':True,'data':{'results':[]}}
    rows=[dict(positive, body=evaluate(positive, failure), metadata=evaluate(positive, good), improved=evaluate(positive, good)),
          dict(negative, body=evaluate(negative, failure), metadata=evaluate(negative, empty), improved=evaluate(negative, good))]
    before=deepcopy(rows)
    result=summarize(rows)
    assert rows == before
    assert result['arms']['body']['hit1_rate']==0 and result['arms']['body']['mrr']==0
    assert result['arms']['body']['execution_failures']==2 and result['arms']['body']['correct_empty']==0
    assert result['arms']['metadata']['correct_empty']==1 and result['arms']['improved']['false_positive']==1
    assert result['pairs']['body_to_improved']['gained']==1
    return dict(failed_responses_remain_in_denominators=True, failed_empty_is_not_success=True,
                inputs_unmodified=True, independent_hand_calculation_matched=True)


def main():
    destination=Path(sys.argv[1]).resolve()
    assert destination.is_relative_to(ROOT/'reports/quality-review-01')
    destination.mkdir(exist_ok=False)
    result=dict(static_contracts=static_contracts(), pure_function_checks=pure_function_checks(),
                repository_checks=repository_checks(destination), guard_checks=guard_checks(destination),
                metric_checks=metric_checks(),
                protected_source_sha256={p.relative_to(ROOT).as_posix():digest(p) for p in run_comparison.protected_code_files()})
    result['passed']=True
    write(destination/'result.json',result)
    print(json.dumps({'passed':True, 'checks':list(result), 'protected_files':len(result['protected_source_sha256'])}))


if __name__=='__main__':
    main()

"""Recheck only recorded spec cases, prefix routes, and documented costs."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import normalize, query_constraints, target_evidence
from doc_service.search_scope import asserted_state, evidence_parts, state_expressions


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def actual(query, body):
    requirements = query_constraints(query)
    evidence = target_evidence(requirements, body)
    observations = evidence['observations']
    return requirements, evidence, {
        'states': [row['observed_state'] for row in observations],
        'targets': requirements['target_terms'],
        'ambiguous': requirements.get('focus_ambiguous', False),
        'fit': [row['fit']['status'] for row in observations],
        'extent': [row['claim_scope']['extent'] for row in observations],
    }


def write(name, value):
    with (OUT / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    original = ROOT / 'reports/spec-review-01/independent_probes.py'
    groups = [(original, runpy.run_path(str(original))['cases']())]
    source = ROOT / 'reports/spec-review-02/single-modifier-paths.json'
    cases = []
    for row in read(source)['rows']:
        case = {'query': row['query'], 'body': row['body'], 'expected_states': row['expected_states']}
        if row['expected_unknown_fit']:
            case['expected_fit'] = ['unknown']
        cases.append(case)
    groups.append((source, cases))
    for path, expected in [
        ('reports/spec-review-03/conditional-tail-probes.json',
         ['uncertain', 'uncertain', 'uncertain', 'done', 'uncertain']),
        ('reports/spec-review-04/actor-position-probes.json',
         ['uncertain', 'uncertain', 'uncertain', 'uncertain', 'done', 'done']),
    ]:
        source = ROOT / path
        records = read(source)
        assert len(records) == len(expected)
        groups.append((source, [
            {'query': row['query'], 'body': row['body'], 'expected_states': [state],
             'expected_fit': ['supported' if state == 'done' else 'unknown']}
            for row, state in zip(records, expected)]))
    summaries = []
    for index, (source, cases) in enumerate(groups, 1):
        rows = []
        for case in cases:
            requirements, evidence, values = actual(case['query'], case['body'])
            failures = {key: {'expected': expected, 'actual': values[key[9:]]}
                        for key, expected in case.items()
                        if key.startswith('expected_') and expected != values[key[9:]]}
            rows.append({**case, 'requirements': requirements, 'evidence': evidence,
                         'actual': values, 'passed': not failures, 'failures': failures})
        result = {'source_path': str(source), 'source_sha256': sha(source), 'cases': len(rows),
                  'passed': sum(row['passed'] for row in rows), 'rows': rows,
                  'note': 'Spec03/spec04 expectations are their unchanged review tables; raw inputs are preserved.'}
        write(f'prior-spec{index:02d}-rerun.json', result)
        summaries.append({'group': index, 'cases': result['cases'], 'passed': result['passed']})

    source = ROOT / 'reports/impl-verification-06/prefix-route-results.json'
    routes = []
    for row in read(source)['rows']:
        requirements, evidence, values = actual(row['query'], row['body'])
        _, parts = evidence_parts(normalize(row['body']))
        expressions = [expression for part in parts for expression in state_expressions(part)
                       if expression['kind'] == 'done']
        assertions = [asserted_state(expression) for expression in expressions]
        passed = (values['states'] == row['expected_states']
                  and assertions == row['expected_assertions'] and evidence == row['evidence'])
        routes.append({'actor': row['actor'], 'route': row['route'], 'query': row['query'],
                       'body': row['body'], 'expected_states': row['expected_states'],
                       'actual_states': values['states'], 'expected_assertions': row['expected_assertions'],
                       'actual_assertions': assertions, 'evidence': evidence, 'passed': passed})
    write('prefix-route-recheck.json', {'source_path': str(source), 'source_sha256': sha(source),
          'cases': len(routes), 'passed': sum(row['passed'] for row in routes), 'rows': routes})

    source = ROOT / 'reports/impl-verification-06/medial-role-costs.json'
    costs = []
    for row in read(source)['rows']:
        requirements, evidence, values = actual('푸른 표찰 배포를 완료한 자료', row['body'])
        costs.append({'body': row['body'], 'stored_before': row['before'],
                      'stored_after': row['after'], 'actual_after': evidence,
                      'after_matches_reexecution': evidence == row['after']})
    write('medial-cost-recheck.json', {'source_path': str(source), 'source_sha256': sha(source),
          'cases': len(costs), 'current_result_matches': sum(row['after_matches_reexecution'] for row in costs),
          'before_not_rerun_in_this_review': True, 'rows': costs})
    print(json.dumps({'prior_probes': summaries, 'routes': {'cases': len(routes),
                      'passed': sum(row['passed'] for row in routes)},
                      'medial_after_matches': sum(row['after_matches_reexecution'] for row in costs)}))


if __name__ == '__main__':
    main()

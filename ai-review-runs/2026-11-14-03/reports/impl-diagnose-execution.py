"""Read-only function traces on the promoted development inputs (never holdout)."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import asserted_state, state_expressions


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def normal(text):
    return ' '.join(text.split()).rstrip('.')


def main():
    output = ROOT / sys.argv[1]
    if output.exists():
        raise SystemExit('Refusing to overwrite an existing diagnosis')
    tasks = {x['task_id']: x for x in read('dev/bundle/tasks.json')}
    docs = {x['doc_id']: x for x in read('dev/bundle/assets/documents.json')}
    catalog = read('dev/annotations/evidence-catalog.json')['entries']
    refs = {x['evidence_id']: x for x in catalog}
    focuses = {x['task_id']: x for x in read('dev/annotations/task-focus.json')['rows']}
    target_rows = []
    for task_id in ('AH006', 'AH025', 'AH027', 'AH028'):
        task = tasks[task_id]
        requirements = query_constraints(task['query'])
        results = []
        for doc in docs.values():
            if doc['owner'] != task['actor']:
                continue
            result = target_evidence(requirements, doc['expected_text'])
            for observation in result['observations']:
                quote = normal(observation['clause'])
                matches = [x for x in catalog if x['doc_id'] == doc['doc_id']
                           and (quote in normal(x['quote']) or normal(x['quote']) in quote)]
                observation['diagnostic_references'] = [x['evidence_id'] for x in matches]
                observation['diagnostic_businesses'] = [x['business_id'] for x in matches]
            results.append({'doc_id': doc['doc_id'], 'accepted': doc['doc_id'] in task['accepted_document_ids'],
                            'evidence': result})
        target_rows.append({'task_id': task_id, 'query': task['query'], 'focus_reference': focuses[task_id],
                            'requirements': requirements, 'documents': results})
    official = [('AH004', 'ER105'), ('AH013', 'ER105'), ('AH025', 'ER052'),
                ('AH034', 'ER056'), ('AH034', 'ER074'), ('AH037', 'ER061'),
                ('AH037', 'ER071'), ('AH050', 'ER008'), ('AH057', 'ER044'), ('AH069', 'ER057')]
    supplemental = [('AH019', 'ER081'), ('AH072', 'ER009')]
    fact_rows = []
    for task_id, evidence_id in official + supplemental:
        task, ref = tasks[task_id], refs[evidence_id]
        requirements = query_constraints(task['query'])
        expressions = state_expressions(normal(ref['quote']))
        expressions = [{**x, 'diagnostic_asserted': asserted_state(x)} for x in expressions]
        full_result = target_evidence(requirements, docs[ref['doc_id']]['expected_text'])
        quote_result = target_evidence(requirements, ref['quote'])
        fact_rows.append({'group': 'official' if (task_id, evidence_id) in official else 'scope_gated_supplementary',
                          'task_id': task_id, 'query': task['query'], 'requirements': requirements,
                          'reference': ref, 'expressions': expressions, 'quote_result': quote_result,
                          'document_result': full_result})
    files = ['dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',
             'dev/annotations/evidence-catalog.json', 'dev/annotations/task-focus.json']
    files += [str(p.relative_to(ROOT)).replace('\\', '/') for p in (ROOT / 'service/doc_service').glob('*.py')]
    result = {'kind': 'pure-function-development-diagnosis', 'search_runs': 0,
              'inputs': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files},
              'target_cases': target_rows, 'fact_cases': fact_rows}
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'output': str(output), 'target_queries': len(target_rows), 'fact_observations': len(fact_rows),
                      'official': len(official), 'supplementary': len(supplemental)}, ensure_ascii=False))
    for row in fact_rows:
        print(row['task_id'], row['reference']['evidence_id'], row['reference']['state'],
              [(x['token'], x['negative'], x['diagnostic_asserted']) for x in row['expressions']],
              [(x['state'], x['fit']['status']) for x in row['quote_result']['observations']])


if __name__ == '__main__':
    main()

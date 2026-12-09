"""Store focused dev function outputs; never calls search, score or comparator."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import query_constraints, target_evidence


def main():
    task_path = ROOT / 'dev/bundle/tasks.json'
    doc_path = ROOT / 'dev/bundle/assets/documents.json'
    tasks = {t['task_id']: t for t in json.loads(task_path.read_text(encoding='utf8'))}
    docs = {d['doc_id']: d for d in json.loads(doc_path.read_text(encoding='utf8'))}
    cases = []
    for tid, did in [('AF004', 'AE003'), ('AF016', 'AE011'), ('AF028', 'AE017'),
                     ('AF038', 'AE024'), ('AF024', 'AE010'), ('AF064', 'AE033'),
                     ('AF064', 'AE032'), ('AF064', 'AE034'), ('AF026', 'AE016')]:
        constraints = query_constraints(tasks[tid]['query'])
        cases.append({'task_id': tid, 'doc_id': did, 'query': tasks[tid]['query'],
                      'is_gold_document': did in tasks[tid]['accepted_document_ids'],
                      'constraints': constraints,
                      'evidence': target_evidence(constraints, docs[did]['expected_text'])})
    paths = [task_path, doc_path, ROOT / 'service/doc_service/search_focus.py',
             ROOT / 'service/doc_service/search_scope.py']
    payload = {'scope': 'nine focused dev query/document local function traces, not full dev comparison',
               'search_or_score_calls': 0, 'new_holdout_reads': 0, 'cases': cases,
               'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in paths}}
    dest = ROOT / 'reports/impl-focused-after.json'
    if dest.exists():
        raise SystemExit('Refusing to overwrite focused outputs')
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(json.dumps({'cases': len(cases), 'output': str(dest)}))


if __name__ == '__main__':
    main()

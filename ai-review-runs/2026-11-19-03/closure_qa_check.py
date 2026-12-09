"""Blind-input identity and exhaustive gold adjudication, with no search calls."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import argparse
from closure_artifacts import ROOT, load, now, sha, write

RAW = ('documents-raw.json', 'metadata-raw.json', 'queries-raw.json',
       'evidence-catalog-raw.json', 'task-focus-raw.json')
REVIEWED = ('queries-reviewed.json', 'evidence-catalog-reviewed.json', 'task-focus-reviewed.json')

def validate(directory):
    docs = load(directory/'documents-raw.json')['documents']
    raw = load(directory/'queries-raw.json')['rows']
    blind = load(directory/'queries-blind.json')['rows']
    manifest = load(directory/'qa-blind-manifest.json')
    first = load(directory/'qa-first-pass.json')
    review = load(directory/'qa-review.json')
    final = load(directory/'queries-reviewed.json')['rows']
    expected_raw = {name: sha(directory/name) for name in RAW}
    assert len(raw) == len(blind) == len(final) == 72 and len(docs) == 36
    assert blind == [{k: t[k] for k in ('task_id', 'actor', 'query')} for t in raw]
    assert manifest['raw_files'] == expected_raw
    assert manifest['blind_sha256'] == sha(directory/'queries-blind.json')
    assert manifest['visible_fields'] == ['task_id', 'actor', 'query']
    assert first['blind_sha256'] == manifest['blind_sha256']
    assert first['documents_sha256'] == expected_raw['documents-raw.json']
    assert first['permitted_query_fields'] == ['task_id', 'actor', 'query']
    assert review['first_pass_sha256'] == sha(directory/'qa-first-pass.json')
    assert review['raw_files'] == expected_raw
    assert review['reviewed_files'] == {name: sha(directory/name) for name in REVIEWED}
    assert datetime.fromisoformat(manifest['created_utc']) <= datetime.fromisoformat(first['saved_utc']) <= datetime.fromisoformat(review['reviewed_utc'])
    assert first['reviewer'] and review['reviewer']
    by_id = {t['task_id']: t for t in raw}
    final_ids = {t['task_id']: t for t in final}
    assert len(by_id) == len(final_ids) == 72 and set(by_id) == set(final_ids)
    owners = {d['doc_id']: d['owner'] for d in docs}
    expected_pairs = {(t['task_id'], d['doc_id']) for t in raw for d in docs if t['actor'] == d['owner']}
    assert len(expected_pairs) == 864
    assert Counter(t['task_id'] for t in first['tasks']) == Counter({key: 1 for key in by_id})
    first_pairs = []
    first_accept = {}
    for task in first['tasks']:
        expected = by_id[task['task_id']]
        assert all(task[k] == expected[k] for k in ('task_id', 'actor', 'query'))
        judgments = task['candidate_judgments']
        assert len(judgments) == 12
        accepted = []
        for item in judgments:
            first_pairs.append((task['task_id'], item['doc_id']))
            assert type(item['accepted']) is bool and item['rationale'].strip()
            if item['accepted']:
                accepted.append(item['doc_id'])
        assert sorted(accepted) == sorted(task['accepted_document_ids'])
        assert len(set(task['accepted_document_ids'])) == len(task['accepted_document_ids'])
        first_accept[task['task_id']] = sorted(accepted)
    assert Counter(first_pairs) == Counter({pair: 1 for pair in expected_pairs})
    judgments = review['candidate_judgments']
    assert Counter((j['task_id'], j['doc_id']) for j in judgments) == Counter({pair: 1 for pair in expected_pairs})
    for item in judgments:
        assert type(item['accepted']) is bool and item['rationale'].strip()
        assert item['accepted'] == (item['doc_id'] in final_ids[item['task_id']]['accepted_document_ids'])
    assert Counter(t['task_id'] for t in review['task_reviews']) == Counter({key: 1 for key in by_id})
    changed = []
    for task in final:
        original = by_id[task['task_id']]
        assert all(task[k] == original[k] for k in ('task_id', 'actor', 'query')), 'Question changes require a new blind first pass'
        assert bool(task['accepted_document_ids']) == (task['answerability'] == 'answerable')
        assert len(set(task['accepted_document_ids'])) == len(task['accepted_document_ids'])
        assert all(owners[d] == task['actor'] for d in task['accepted_document_ids'])
        if sorted(task['accepted_document_ids']) != first_accept[task['task_id']]:
            changed.append(task['task_id'])
            decision = next(r for r in review['task_reviews'] if r['task_id'] == task['task_id'])
            assert decision.get('adjudication_rationale', '').strip()
    assert Counter(t['answerability'] for t in final) == {'answerable': 60, 'unanswerable': 12}
    assert review['passed'] is True and review['reviewed_tasks'] == 72 and review['candidate_decisions'] == 864
    assert not review.get('errors', [])
    return {'passed': True, 'tasks': 72, 'candidate_decisions': 864,
            'first_pass_accepted': sum(len(v) for v in first_accept.values()),
            'final_accepted': sum(len(t['accepted_document_ids']) for t in final),
            'adjudicated_task_count': len(changed), 'question_identity_changes': 0,
            'raw_sha256': expected_raw, 'qa_review_sha256': sha(directory/'qa-review.json'),
            'scope': 'Identity, packaging, exhaustive first-pass/final decisions and provenance; does not independently infer source meaning.'}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--authoring', type=Path, default=ROOT/'holdout/authoring')
    args = parser.parse_args()
    directory = args.authoring.resolve()
    assert directory.is_relative_to(ROOT) and directory.is_dir()
    result = {'created_utc': now(), 'authoring_directory': directory.relative_to(ROOT).as_posix(), **validate(directory)}
    write(args.output, result)
    print({k: v for k, v in result.items() if k not in ('raw_sha256', 'qa_review_sha256', 'scope')})

if __name__ == '__main__':
    main()

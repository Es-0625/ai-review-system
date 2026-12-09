"""Provenance for independent gold review must survive adversarial tampering."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest
from closure_artifacts import sha
from closure_qa_check import RAW, REVIEWED, validate


class BlindGoldProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.documents = [{'doc_id': f'D{i:02}', 'owner': f'P{i//12}'} for i in range(36)]
        self.tasks = []
        for i in range(72):
            owner = f'P{i//24}'
            positive = i % 24 < 20
            self.tasks.append({'task_id': f'Q{i:02}', 'actor': owner, 'query': f'synthetic query {i}',
                               'answerability': 'answerable' if positive else 'unanswerable',
                               'accepted_document_ids': [f'D{(i//24)*12:02}'] if positive else []})
        self.put('documents-raw.json', {'documents': self.documents})
        self.put('metadata-raw.json', {'rows': []})
        self.put('queries-raw.json', {'rows': self.tasks})
        self.put('evidence-catalog-raw.json', {'entries': [], 'businesses': []})
        self.put('task-focus-raw.json', {'rows': []})
        self.put('queries-reviewed.json', {'rows': self.tasks})
        self.put('evidence-catalog-reviewed.json', {'entries': [], 'businesses': []})
        self.put('task-focus-reviewed.json', {'rows': []})
        self.blind = [{k: t[k] for k in ('task_id', 'actor', 'query')} for t in self.tasks]
        self.put('queries-blind.json', {'rows': self.blind})
        self.manifest = {'created_utc': '2026-01-01T00:00:00+00:00',
                         'visible_fields': ['task_id', 'actor', 'query'],
                         'blind_sha256': sha(self.directory/'queries-blind.json'),
                         'raw_files': {n: sha(self.directory/n) for n in RAW}}
        self.first = {'saved_utc': '2026-01-01T00:00:01+00:00', 'reviewer': 'independent-fixture',
                      'permitted_query_fields': ['task_id', 'actor', 'query'],
                      'blind_sha256': self.manifest['blind_sha256'],
                      'documents_sha256': self.manifest['raw_files']['documents-raw.json'], 'tasks': []}
        final_judgments = []
        for task in self.tasks:
            judgments = [{'doc_id': doc['doc_id'], 'accepted': doc['doc_id'] in task['accepted_document_ids'],
                          'rationale': 'Synthetic provenance fixture; not a semantic quality claim.'}
                         for doc in self.documents if doc['owner'] == task['actor']]
            self.first['tasks'].append({**{k: task[k] for k in ('task_id', 'actor', 'query')},
                                       'accepted_document_ids': task['accepted_document_ids'],
                                       'candidate_judgments': judgments})
            final_judgments += [{'task_id': task['task_id'], **item} for item in judgments]
        self.put('qa-blind-manifest.json', self.manifest)
        self.put('qa-first-pass.json', self.first)
        self.review = {'reviewed_utc': '2026-01-01T00:00:02+00:00', 'reviewer': 'independent-fixture',
                       'first_pass_sha256': sha(self.directory/'qa-first-pass.json'),
                       'raw_files': self.manifest['raw_files'],
                       'reviewed_files': {n: sha(self.directory/n) for n in REVIEWED},
                       'passed': True, 'reviewed_tasks': 72, 'candidate_decisions': 864, 'errors': [],
                       'candidate_judgments': final_judgments,
                       'task_reviews': [{'task_id': t['task_id']} for t in self.tasks]}
        self.put('qa-review.json', self.review)

    def put(self, name, data):
        (self.directory/name).write_text(json.dumps(data, ensure_ascii=False), encoding='utf8')

    def update_first(self):
        self.put('qa-first-pass.json', self.first)
        self.review['first_pass_sha256'] = sha(self.directory/'qa-first-pass.json')
        self.put('qa-review.json', self.review)

    def test_complete_independent_package_is_accepted(self):
        result = validate(self.directory)
        self.assertTrue(result['passed'])
        self.assertEqual((result['tasks'], result['candidate_decisions']), (72, 864))

    def test_missing_first_pass_candidate_rejected_even_with_rebound_hash(self):
        self.first['tasks'][0]['candidate_judgments'].pop()
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_repeated_candidate_cannot_replace_exhaustive_owner_coverage(self):
        judgments = self.first['tasks'][0]['candidate_judgments']
        judgments[-1] = deepcopy(judgments[-2])
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_changed_query_in_first_pass_is_not_repaired_by_final_labels(self):
        self.first['tasks'][0]['query'] = 'different question'
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_gold_field_leaked_into_blind_projection_is_rejected(self):
        self.blind[0]['accepted_document_ids'] = ['D00']
        self.put('queries-blind.json', {'rows': self.blind})
        self.manifest['blind_sha256'] = sha(self.directory/'queries-blind.json')
        self.first['blind_sha256'] = self.manifest['blind_sha256']
        self.put('qa-blind-manifest.json', self.manifest)
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_first_pass_after_review_is_rejected(self):
        self.first['saved_utc'] = '2026-01-01T00:00:03+00:00'
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_final_question_changed_without_new_blind_pass_is_rejected(self):
        tasks = deepcopy(self.tasks)
        tasks[0]['query'] = 'rewritten after review'
        self.put('queries-reviewed.json', {'rows': tasks})
        self.review['reviewed_files']['queries-reviewed.json'] = sha(self.directory/'queries-reviewed.json')
        self.put('qa-review.json', self.review)
        with self.assertRaises(AssertionError):
            validate(self.directory)

    def test_unrecorded_adjudication_cannot_change_the_first_answer(self):
        self.first['tasks'][0]['accepted_document_ids'] = ['D01']
        for judgment in self.first['tasks'][0]['candidate_judgments']:
            judgment['accepted'] = judgment['doc_id'] == 'D01'
        self.update_first()
        with self.assertRaises(AssertionError):
            validate(self.directory)


if __name__ == '__main__':
    unittest.main()

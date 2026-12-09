"""Exercise the blind first-pass adapter with fabricated input files only."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import post_run_audit as audit


class AuditFirstPassCountTests(unittest.TestCase):
    def setUp(self):
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        audit.CHECKS.clear()
        audit.FAILURES.clear()
        self.addCleanup(audit.CHECKS.clear)
        self.addCleanup(audit.FAILURES.clear)

        fields = ['task_id', 'actor', 'query']
        self.documents = [
            {'doc_id': f'D{owner}-{index}', 'owner': f'P{owner}'}
            for owner in range(3) for index in range(12)
        ]
        self.tasks = [
            {'task_id': f'T{owner}-{index}', 'actor': f'P{owner}',
             'query': f'Fabricated query {owner}/{index}', 'accepted_document_ids': []}
            for owner in range(3) for index in range(24)
        ]
        raw_inputs = {
            'documents-raw.json': {'documents': self.documents},
            'metadata-raw.json': {'rows': []},
            'queries-raw.json': {'rows': self.tasks},
            'evidence-catalog-raw.json': {'rows': []},
            'task-focus-raw.json': {'rows': []},
        }
        raw_hashes = {name: self.write_json(name, value) for name, value in raw_inputs.items()}
        blind_hash = self.write_json('queries-blind.json', {
            'rows': [{field: task[field] for field in fields} for task in self.tasks],
        })
        self.write_json('qa-blind-manifest.json', {
            'created_utc': '2000-01-01T00:00:00Z', 'visible_fields': fields,
            'raw_files': raw_hashes, 'blind_sha256': blind_hash,
        })
        reviews = [{**task, 'accepted_document_ids': [f'D{task["actor"][1:]}-0']} for task in self.tasks]
        self.decisions = {
            'saved_utc': '2000-01-01T00:00:01Z', 'permitted_query_fields': fields,
            'raw_files': raw_hashes, 'blind_sha256': blind_hash, 'errors': [],
            'task_reviews': reviews,
            'candidate_judgments': [
                {'task_id': review['task_id'], 'doc_id': doc['doc_id'],
                 'accepted': doc['doc_id'] in review['accepted_document_ids'],
                 'rationale': 'Fabricated independent rationale'}
                for review in reviews for doc in self.documents if doc['owner'] == review['actor']
            ],
        }

    def write_json(self, name, value):
        contents = (json.dumps(value, indent=2) + '\n').encode('utf8')
        (self.directory / name).write_bytes(contents)
        return hashlib.sha256(contents).hexdigest()

    def audit_decisions(self):
        self.write_json('qa-independent-decisions.json', self.decisions)
        return audit.audit_qa_provenance(self.directory, self.tasks, self.documents)

    def assert_rejected_by(self, category, check):
        self.assertIn((category, check), {
            (failure['category'], failure['check']) for failure in audit.FAILURES
        }, audit.FAILURES)

    def test_omitted_count_accepts_complete_first_pass_and_preserves_bytes(self):
        first_pass_hash = self.write_json('qa-independent-decisions.json', self.decisions)
        inputs = {path: path.read_bytes() for path in self.directory.iterdir()}

        result = audit.audit_qa_provenance(self.directory, self.tasks, self.documents)

        self.assertEqual(audit.FAILURES, [])
        self.assertEqual(result['task_reviews'], 72)
        self.assertEqual(result['candidate_decisions'], 864)
        self.assertEqual(result['first_pass_sha256'], first_pass_hash)
        self.assertEqual({path: path.read_bytes() for path in self.directory.iterdir()}, inputs)

    def test_supplied_incorrect_count_is_rejected(self):
        self.decisions['reviewed_tasks'] = 71
        self.audit_decisions()

        self.assert_rejected_by('gold_qa', 'QA recorded pass for all tasks without errors')

    def test_omitted_count_with_missing_task_review_is_rejected(self):
        self.decisions['task_reviews'].pop()
        self.audit_decisions()

        self.assert_rejected_by('gold_qa_blind', 'first-pass task judgments cover each source query exactly once')

    def test_omitted_count_with_duplicate_task_review_is_rejected(self):
        reviews = self.decisions['task_reviews']
        reviews[-1] = reviews[0]
        self.audit_decisions()

        self.assert_rejected_by('gold_qa_blind', 'first-pass task judgments cover each source query exactly once')
        self.assert_rejected_by('gold_qa', 'exactly one judgment for every same-owner task/candidate pair')

    def test_omitted_count_with_candidate_acceptance_mismatch_is_rejected(self):
        judgment = self.decisions['candidate_judgments'][0]
        judgment['accepted'] = not judgment['accepted']
        self.audit_decisions()

        self.assert_rejected_by('gold_qa', f'{judgment["task_id"]}/{judgment["doc_id"]}: '
                                'reviewed gold agrees with independent decision')

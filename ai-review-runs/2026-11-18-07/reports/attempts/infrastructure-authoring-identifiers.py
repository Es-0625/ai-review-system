"""Exercise the current authoring ID and allocation rules with isolated synthetic records."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from build_holdout import DATASET_ID, validate, validate_source_identity


class AuthoringIdentities(unittest.TestCase):
    def setUp(self):
        self.documents = []
        self.metadata = []
        self.tasks = []
        kinds = ['status_version'] * 4 + ['temporal'] * 2 + ['direct_fact'] * 2 + [
            'terse_ambiguous', 'token_variant', 'unanswerable', 'unanswerable']
        forms = [('approval_inquiry', None), ('approval_filter', 'approved'),
                 ('completion_inquiry', None), ('completion_filter', 'done')]
        for group in range(6):
            family = f'AA{group + 1}'
            owner = f'P{group // 2 + 1:02d}'
            siblings = [f'AW{i:03d}' for i in range(group * 6 + 1, group * 6 + 7)]
            other_family_id = f'AW{(group ^ 1) * 6 + 1:03d}'
            for doc_id in siblings:
                self.documents.append(dict(doc_id=doc_id, owner=owner, family_id=family,
                                           source_label='Synthetic structural fixture', text='가상 검증 기록'))
                self.metadata.append(dict(doc_id=doc_id, version=1, grounding='가상 검증 기록',
                                          recorded_ai_response=dict(title='검증 기록', category='업무보고',
                                                                    tags=['검증', '기록', '가상'])))
            for offset, kind in enumerate(kinds):
                accepted = siblings[:2 if kind == 'terse_ambiguous' else 1] if kind != 'unanswerable' else []
                form, state = forms[offset] if offset < len(forms) else ('other', None)
                self.tasks.append(dict(task_id=f'AX{len(self.tasks) + 1:03d}', actor=owner, family_id=family,
                                       kind=kind, accepted_document_ids=accepted, query='가상 검증 기록을 찾아줘.',
                                       answerability='answerable' if accepted else 'unanswerable',
                                       intent='Synthetic fixture intent', gold_rationale='Synthetic fixture rationale',
                                       question_form=form, requested_state=state, target_description='가상 기록',
                                       wrong_target_document_ids=[other_family_id] if kind == 'status_version' else []))

    def test_accepts_current_ids_and_allocation(self):
        self.assertEqual(validate(self.documents, self.metadata, self.tasks),
                         dict(documents=36, metadata=36, tasks=72, answerable=60, unanswerable=12))

    def test_rejects_previous_doc_id_prefix(self):
        docs = deepcopy(self.documents)
        docs[0]['doc_id'] = 'AU001'
        with self.assertRaises(AssertionError):
            validate(docs, self.metadata, self.tasks)

    def test_rejects_previous_question_id_prefix(self):
        tasks = deepcopy(self.tasks)
        tasks[0]['task_id'] = 'AV001'
        with self.assertRaises(AssertionError):
            validate(self.documents, self.metadata, tasks)

    def test_rejects_previous_family_ids(self):
        docs = deepcopy(self.documents)
        docs[0]['family_id'] = 'Z1'
        with self.assertRaises(AssertionError):
            validate(docs, self.metadata, self.tasks)

    def test_dataset_seed_and_reference_namespaces_are_current(self):
        source = {'dataset': DATASET_ID, 'fictional': True}
        catalog = {'businesses': [{'business_id': 'BAA1'}], 'entries': [{'evidence_id': 'EAA001'}]}
        validate_source_identity(source, catalog)
        for changed_source, changed_catalog in (
            ({**source, 'dataset': 'P1R-OPERATION-RECEIPT-HOLDOUT-1'}, catalog),
            (source, {**catalog, 'businesses': [{'business_id': 'BZ1'}]}),
            (source, {**catalog, 'entries': [{'evidence_id': 'EZ001'}]}),
        ):
            with self.subTest(source=changed_source, catalog=changed_catalog):
                with self.assertRaises(AssertionError):
                    validate_source_identity(changed_source, changed_catalog)
        contract = (ROOT / 'AUTHORING-CONTRACT.md').read_text(encoding='utf8')
        self.assertIn('2026111807', contract)
        self.assertNotIn('2026111806', contract)
        self.assertIn('P1R-SIGNED-RECORD-AUTHORITY-HOLDOUT-1', contract)
        source = (ROOT / 'build_holdout.py').read_text(encoding='utf8')
        self.assertIn("runtime_id=DATASET_ID+'-runtime'", source)


if __name__ == '__main__':
    unittest.main(verbosity=2)

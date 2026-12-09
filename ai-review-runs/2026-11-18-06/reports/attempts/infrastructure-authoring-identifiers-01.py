"""Check the new authoring schema with synthetic inputs only."""
import ast
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from build_holdout import validate


def fixture():
    source, metadata, tasks = [], [], []
    forms = (('approval_inquiry', None), ('approval_filter', 'approved'),
             ('completion_inquiry', None), ('completion_filter', 'done'))
    kinds = ('status_version',) * 4 + ('temporal',) * 2 + ('direct_fact',) * 2 + (
        'terse_ambiguous', 'token_variant', 'unanswerable', 'unanswerable')
    for family in range(6):
        owner = f'P{family // 2 + 1:02d}'
        family_id = f'Z{family + 1}'
        for index in range(6):
            doc_id = f'AU{6 * family + index + 1:03d}'
            source.append(dict(doc_id=doc_id, owner=owner, family_id=family_id, text='가상 기록'))
            metadata.append(dict(doc_id=doc_id, version=1, grounding='기록', recorded_ai_response={
                'title': '가상 기록', 'category': '업무보고', 'tags': ['기록', '가상', '자료'],
            }))
        for index, kind in enumerate(kinds):
            task_id = f'AV{12 * family + index + 1:03d}'
            form, state = forms[index] if index < len(forms) else ('other', None)
            gold = [] if kind == 'unanswerable' else [f'AU{6 * family + 1:03d}']
            if kind == 'terse_ambiguous':
                gold.append(f'AU{6 * family + 2:03d}')
            tasks.append(dict(task_id=task_id, actor=owner, family_id=family_id, kind=kind,
                              query='가상 업무 기록을 찾아 주세요.',
                              answerability='answerable' if gold else 'unanswerable',
                              accepted_document_ids=gold, intent='기록 확인', gold_rationale='업무 출처',
                              question_form=form, requested_state=state, target_description='가상 업무',
                              wrong_target_document_ids=[f'AU{6 * (family ^ 1) + 1:03d}'] if index < 4 else []))
    return source, metadata, tasks


class AuthoringIdentities(unittest.TestCase):
    def test_accepts_current_ids_and_allocation(self):
        self.assertEqual(validate(*fixture()), {'documents': 36, 'metadata': 36, 'tasks': 72,
                                               'answerable': 60, 'unanswerable': 12})

    def test_rejects_previous_doc_id_prefix(self):
        source, metadata, tasks = fixture()
        source[0]['doc_id'] = metadata[0]['doc_id'] = 'AS001'
        with self.assertRaises(AssertionError):
            validate(source, metadata, tasks)

    def test_rejects_previous_question_id_prefix(self):
        source, metadata, tasks = fixture()
        tasks[0]['task_id'] = 'AT001'
        with self.assertRaises(AssertionError):
            validate(source, metadata, tasks)

    def test_rejects_previous_family_ids(self):
        source, metadata, tasks = fixture()
        for row in (*source, *tasks):
            row['family_id'] = row['family_id'].replace('Z', 'Y')
        with self.assertRaises(AssertionError):
            validate(source, metadata, tasks)

    def test_seed_and_build_runtime_are_current(self):
        contract = (ROOT / 'AUTHORING-CONTRACT.md').read_text(encoding='utf8')
        for field in ('2026111806', 'AU001..AU036', 'AV001..AV072', 'Z1..Z6'):
            self.assertIn(field, contract)
        tree = ast.parse((ROOT / 'build_holdout.py').read_text(encoding='utf8'))
        strings = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
                   and isinstance(node.value, str)}
        self.assertIn('P1R-OPERATION-RECEIPT-HOLDOUT-1-runtime', strings)
        self.assertIn('Fictional P1R-OPERATION-RECEIPT-HOLDOUT-1', strings)


if __name__ == '__main__':
    unittest.main(verbosity=2)

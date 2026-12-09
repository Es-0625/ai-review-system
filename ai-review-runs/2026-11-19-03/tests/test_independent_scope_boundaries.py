"""Permanent cases from the independent source review, not trial gold data."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search import explain


CASES = [
    ('mixed_target_before_predicate', '모란 단말 검수 완료 기록',
     '모란 단말 검수를 보류한 채 모란 펌프 검수를 완료했다.',
     {'not_state': 'supported'}),
    ('mixed_target_after_predicate', '모란 단말 검수 완료 기록',
     '모란 펌프 검수를 완료한 뒤 모란 단말 검수를 시작했다.',
     {'not_state': 'supported'}),
    ('role_must_not_erase_positive_filter', '모란 카드 요금이 승인된 초안',
     '제안 초안\n모란 카드 요금은 승인하지 않았다.',
     {'mode': 'filter', 'requirement': 'approved', 'role': 'draft', 'not_state': 'supported'}),
    ('role_must_not_erase_negative_filter', '모란 카드 요금이 승인되지 않은 초안',
     '제안 초안\n모란 카드 요금을 승인했다.',
     {'mode': 'filter', 'requirement': 'not_approved', 'role': 'draft', 'not_state': 'supported'}),
    ('last_local_state_controls_direction', '승인되지 않은 문서 말고 모란 카드 요금이 승인된 기록',
     '모란 카드 요금을 승인했다.',
     {'mode': 'filter', 'requirement': 'approved'}),
    ('compound_noun_is_not_asserted_approval', '모란 카드 요금이 승인된 기록',
     '모란 카드 요금은 승인한도 화면에서 조회한다.',
     {'not_state': 'supported'}),
    ('approval_compound_query_is_neutral', '모란 카드 승인한도 조회 방법',
     '모란 카드 승인한도 화면의 조회 방법을 기록했다.',
     {'mode': 'none', 'requirement': None}),
    ('common_completion_inquiry', '모란 단말 검수 완료됐어?',
     '모란 단말 검수는 완료되지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_geoya_inquiry', '모란 카드 요금이 승인된 거야?',
     '모란 카드 요금은 승인하지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_badatni_inquiry', '모란 카드 요금이 승인을 받았니?',
     '모란 카드 요금은 승인하지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('approval_geongayo_inquiry', '모란 카드 요금이 확정된 건가요?',
     '모란 카드 요금은 확정되지 않았다.',
     {'mode': 'inquiry', 'requirement': None}),
    ('positive_scope_control', '모란 단말 검수 완료 기록',
     '모란 단말의 최종 검수를 완료했다.',
     {'mode': 'filter', 'requirement': 'done', 'state': 'supported'}),
    ('wrapped_scope_control', '모란 단말 검수 완료 기록',
     '모란 단말의 최종\n검수를 완료했다.',
     {'mode': 'filter', 'requirement': 'done', 'state': 'supported'}),
    ('inquiry_role_control', '모란 초안에서 승인 여부를 확인해줘.',
     '제안 초안\n모란 계획의 승인 여부는 결정되지 않았다.',
     {'mode': 'inquiry', 'requirement': None, 'role': 'draft'}),
]


def result(query, text):
    return explain(query, {'text': text, 'metadata': {'title': '가상 업무 기록',
                                                     'category': '업무보고', 'tags': []}})


class IndependentBoundaryTests(unittest.TestCase):
    def test_role_and_state_conjunction_distinguishes_missing_and_conflicting_evidence(self):
        for text, expected in [
            ('제안 초안\n모란 카드 요금을 승인했다.', 'supported'),
            ('제안 초안\n모란 카드 요금은 승인하지 않았다.', 'contradicted'),
            ('제안 초안\n모란 카드 요금을 기록했다.', 'unknown'),
            ('모란 회의 기록\n모란 카드 요금을 승인했다.', 'contradicted'),
        ]:
            with self.subTest(text=text):
                self.assertEqual(result('모란 카드 요금이 승인된 초안', text)['state']['status'], expected)


def boundary_test(query, text, expected):
    def check(self):
        explanation = result(query, text)
        constraints = explanation['query_constraints']
        actual = {'mode': constraints.get('question_mode'),
                  'requirement': constraints.get('state_requirement'),
                  'role': constraints.get('document_role_requirement'),
                  'state': explanation['state']['status']}
        for key, value in expected.items():
            if key == 'not_state':
                self.assertNotEqual(actual['state'], value, explanation)
            else:
                self.assertEqual(actual[key], value, explanation)
    return check


for name, query, text, expected in CASES:
    setattr(IndependentBoundaryTests, 'test_' + name, boundary_test(query, text, expected))


if __name__ == '__main__':
    unittest.main()

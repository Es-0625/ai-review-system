"""Implementation review regressions, independent of evaluation data."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search import explain


def doc(text):
    return {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}}


class ScopeReviewTests(unittest.TestCase):
    def test_considering_completion_does_not_assert_completion(self):
        result = explain('모란 단말 검수 완료 기록',
                         doc('모란 단말 검수 완료 여부를 검토했다.'))
        self.assertNotEqual(result['state']['status'], 'supported')

    def test_excluded_target_does_not_borrow_included_target_completion(self):
        result = explain('모란 단말 교체 완료 기록',
                         doc('모란 단말을 제외한 펌프 교체를 완료했다.'))
        self.assertNotEqual(result['state']['status'], 'supported')


if __name__ == '__main__':
    unittest.main()

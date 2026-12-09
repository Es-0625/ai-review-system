"""Independent review reproductions for the newly added recall paths."""
import json
from pathlib import Path
import unittest

from doc_service.search_intent import explain
from doc_service.completion_scope import extract_scope


ROOT = Path(__file__).resolve().parents[1]


def observe(query, text):
    result = explain(query, {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}})
    return result['target_evidence']['observations']


class SourceAliasRoleTests(unittest.TestCase):
    def test_referenced_alias_is_not_the_completed_subject(self):
        declaration = '은하 표찰 대조를 별표라고 부른다. '
        for sentence in ('달빛 목록은 별표를 참고해 대조를 마쳤다.',
                         '별표를 관리하는 달빛 목록 대조를 완료했다.',
                         '별표를 인용한 달빛 목록 대조를 완료했다.',
                         '별표를 참고해 대조를 마쳤다.'):
            with self.subTest(sentence=sentence):
                self.assertEqual(observe('은하 표찰 대조를 완료한 문서', declaration + sentence), [])

    def test_alias_direct_quantified_subject_still_asserts_fact(self):
        text = '은하 표찰 대조를 별표라고 부른다. 별표는 열 묶음 전부의 대조를 마쳤다.'
        found = observe('은하 표찰 대조를 완료한 문서', text)
        self.assertEqual({item['state'] for item in found}, {'done'})


class AntecedentBoundaryTests(unittest.TestCase):
    def test_enumerated_subjects_do_not_supply_a_unique_antecedent(self):
        for separator in (', ', '， ', ' / ', ' · ', ' 또는 ', ' 및 '):
            with self.subTest(separator=separator):
                text = ('은하 표찰' + separator + '달빛 목록 대조는 열 묶음을 다룬다. '
                        '앞 세 묶음을 대조 완료했다.')
                self.assertEqual(observe('은하 표찰 대조를 완료한 문서', text), [])

    def test_local_fact_is_not_merged_with_antecedent_fact(self):
        text = '은하 봉투 대조는 아홉 묶음 모두 완료했다. 그 가운데 앞 세 묶음은 대조를 마친 부분이다.'
        found = observe('은하 봉투 대조를 완료한 문서', text)
        part = next(item for item in found if item['claim_scope']['extent'] == 'part')
        self.assertEqual(part['clause'], '그 가운데 앞 세 묶음은 대조를 마친 부분이다')
        self.assertNotIn('아홉 묶음', part['clause'])
        self.assertIn('아홉 묶음', part['context_quote'])
        self.assertIn(part['context_quote'], text)
        self.assertTrue(part['scope']['source_links'])

    def test_development_local_quotes_stop_at_unsupported_donor_afterthought(self):
        docs = {d['doc_id']: d for d in json.loads((ROOT / 'recall-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
        tasks = {t['task_id']: t for t in json.loads((ROOT / 'recall-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        found = observe(tasks['AB041']['query'], docs['AA020']['expected_text'])
        whole = next(item for item in found if item['claim_scope']['extent'] == 'whole')
        lower = next(item for item in found if item['claim_scope']['part_label'] == '하류')
        # The B11 positive donor grammar intentionally stops at the unsupported
        # storage afterthought. Do not add a fixture-specific production merely
        # to recover the following upper-stream statement (HE098).
        self.assertEqual([item['claim_scope']['quantity'] for item in found], [20, 12])
        self.assertFalse(any(item['claim_scope']['part_label'] == '상류' for item in found))
        self.assertEqual(lower['clause'], '하류 12점의 목록 작성은 7월 2일 완료한 뒤')
        self.assertNotIn('20점', lower['clause'])
        for item in (whole, lower):
            self.assertEqual(item['state'], 'done')
            self.assertIn(item['clause'], ' '.join(docs['AA020']['expected_text'].split()))
        self.assertIn(lower['context_quote'], ' '.join(docs['AA020']['expected_text'].split()))
        catalog = json.loads((ROOT / 'recall-dev/annotations/evidence-catalog.json').read_text(encoding='utf8'))
        for item, expected in ((whole, 'HE096'), (lower, 'HE097')):
            quote = ' '.join(item['clause'].split())
            matched = [entry['evidence_id'] for entry in catalog['entries']
                       if entry['doc_id'] == 'AA020' and entry['action'] == 'completion'
                       and (quote in ' '.join(entry['quote'].split())
                            or ' '.join(entry['quote'].split()) in quote)]
            self.assertEqual(matched, [expected])


class ReportClaimBoundaryTests(unittest.TestCase):
    def test_hypothetical_denied_and_unverified_report_tails_are_uncertain(self):
        for tail in ('보고했다 치자', '보고했다 하더라도 사실이 아니다',
                     '기록이 있으나 확인되지 않았다', '적혀 있다 해도 믿을 수 없다',
                     '보고했다 가정하자', '보고했다는 사실이 아니다',
                     '보고했다, 그러나 사실이 아니다', '적혀 있다, 확인되지 않은 말이다'):
            with self.subTest(tail=tail):
                found = observe('은하 표찰 대조를 완료한 문서', f'은하 표찰 대조를 마쳤다고 {tail}.')
                self.assertEqual({item['state'] for item in found}, {'uncertain'})

    def test_terminal_report_is_still_asserted(self):
        for tail in ('보고했다', '적혀 있다', '기록이 있다', '내용이다'):
            with self.subTest(tail=tail):
                found = observe('은하 표찰 대조를 완료한 문서', f'은하 표찰 대조를 마쳤다고 {tail}.')
                self.assertEqual({item['state'] for item in found}, {'done'})


class NamedSubsetTotalBoundaryTests(unittest.TestCase):
    def test_named_part_keeps_explicit_total(self):
        for label in ('하류', '젖은씨 구역', 'a구역', '첫'):
            with self.subTest(label=label):
                scope = extract_scope(f'열 묶음 중 {label} 세 묶음')
                self.assertEqual((scope['extent'], scope['quantity'], scope['total'], scope['unit'], scope['part_label']),
                                 ('part', 3, 10, '묶음', label))

    def test_named_part_cannot_hide_larger_quantity_or_unit_mismatch(self):
        for text in ('세 묶음 중 하류 네 묶음', '열 칸 중 하류 여덟 권', '세 개 중 a구역 네 개'):
            with self.subTest(text=text):
                scope = extract_scope(text)
                self.assertEqual(scope['extent'], 'unspecified')
                self.assertTrue(scope['expression'])
                self.assertTrue(all(scope[key] is None for key in ('quantity', 'total', 'unit', 'part_label')))
                found = observe('은하 표찰 대조에서 ' + text + '을 완료한 문서',
                                '은하 표찰 대조는 ' + text + '을 완료했다.')
                self.assertTrue(found)
                self.assertEqual({item['fit']['status'] for item in found}, {'unknown'})

    def test_unresolved_explicit_total_relation_is_not_a_single_count(self):
        text = '열 묶음 중 위치불명 세 묶음 전부'
        scope = extract_scope(text)
        self.assertEqual(scope['extent'], 'unspecified')
        self.assertTrue(scope['expression'])
        self.assertTrue(all(scope[key] is None for key in ('quantity', 'total', 'unit', 'part_label')))


if __name__ == '__main__':
    unittest.main()

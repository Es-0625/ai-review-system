"""Source-only recall and extent boundaries; no evaluation labels reach service."""
import json
from pathlib import Path
import unittest

from doc_service.completion_scope import extract_scope
from doc_service.search_intent import explain


ROOT = Path(__file__).resolve().parents[1]


def document(text):
    return {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}}


def observations(query, text):
    return explain(query, document(text))['target_evidence']['observations']


class ExplicitExtentRecallTests(unittest.TestCase):
    def test_counter_families_preserve_positive_quantity_and_whole(self):
        for unit in ('종', '묶음', '권', '매', '꼭지', '면', '폭', '점', '구간', '칸', '줄', '판'):
            with self.subTest(unit=unit):
                scope = extract_scope(f'열두 {unit} 전부')
                self.assertEqual((scope['extent'], scope['quantity'], scope['total'], scope['unit']),
                                 ('whole', 12, 12, unit))

    def test_named_location_subsets_keep_source_label_and_quantity(self):
        for label in ('젖은씨 구역', '보존상자 쪽', '바깥쪽 맨 끝', '가운데 단', '아래 여백',
                      '여름형', '실모양형 뒤쪽', '하류', '초기', '중기', '중심부'):
            with self.subTest(label=label):
                scope = extract_scope(f'대조 업무에서 {label} 세 묶음의')
                self.assertEqual((scope['extent'], scope['quantity'], scope['unit'], scope['part_label']),
                                 ('part', 3, '묶음', label))
                self.assertIn(scope['expression'], f'대조 업무에서 {label} 세 묶음의')

    def test_named_subset_total_is_explicit_and_not_inferred(self):
        scope = extract_scope('젖은 표본 열 칸 중 여덟 칸')
        self.assertEqual((scope['extent'], scope['quantity'], scope['total'], scope['unit'], scope['part_label']),
                         ('part', 8, 10, '칸', '젖은 표본'))
        scope = extract_scope('젖은 표본 여덟 칸')
        self.assertIsNone(scope['total'])

    def test_new_units_keep_malformed_numbers_unresolved(self):
        for value in ('1,000', '2.5', '0', '-3', '2~4', '한~세'):
            for unit in ('묶음', '권', '종', '구간'):
                with self.subTest(value=value, unit=unit):
                    scope = extract_scope(f'{value}{unit} 전부')
                    self.assertEqual(scope['extent'], 'unspecified')
                    self.assertTrue(scope['expression'])
                    self.assertTrue(all(scope[key] is None for key in ('quantity', 'total', 'unit', 'part_label')))

    def test_larger_partial_count_and_unit_mismatch_are_unresolved(self):
        for text in ('세 묶음 중 네 묶음', '열 칸 중 여덟 권'):
            with self.subTest(text=text):
                scope = extract_scope(text)
                self.assertEqual(scope['extent'], 'unspecified')
                self.assertIsNone(scope['quantity'])

    def test_ordinary_business_words_and_temporal_phases_are_not_parts(self):
        for text in ('초기 검수 작업', '가상형 제작', '중기 지원 사업', '삼각형 세 개 제작'):
            with self.subTest(text=text):
                scope = extract_scope(text)
                self.assertEqual(scope['extent'], 'unspecified')
                self.assertIsNone(scope['part_label'])


class ReportedCompletionRecallTests(unittest.TestCase):
    def test_source_record_asserts_past_completion(self):
        for ending in ('마쳤다고 적혀 있다', '끝냈다는 기록이 있다', '완료했다고 보고했다',
                       '마친 것으로 확인했다', '끝냈다는 내용이다'):
            with self.subTest(ending=ending):
                found = observations('소나무 원판 분류를 완료한 문서', f'소나무 원판 분류를 {ending}.')
                self.assertEqual({i['observed_state'] for i in found}, {'done'})

    def test_report_denial_and_verification_question_are_not_assertions(self):
        for ending in ('마쳤다고 적혀 있지 않다', '끝냈다는 기록은 없다', '완료했다고 보고하지 않았다',
                       '마쳤다고 추측했다', '마쳤다고 적을 예정이다', '마쳤는지 확인했다',
                       '마쳤다는 뜻은 아니다'):
            with self.subTest(ending=ending):
                found = observations('소나무 원판 분류를 완료한 문서', f'소나무 원판 분류를 {ending}.')
                self.assertTrue(found)
                self.assertEqual({i['observed_state'] for i in found}, {'uncertain'})

    def test_report_state_is_independent_of_query_requirement(self):
        text = '소나무 원판 분류는 앞 네 장을 마쳤다고 적혀 있다.'
        for query in ('소나무 원판 분류를 전부 완료한 문서', '소나무 원판 분류는 완료됐나요?'):
            with self.subTest(query=query):
                found = observations(query, text)
                self.assertEqual({i['observed_state'] for i in found}, {'done'})
                self.assertEqual({i['claim_scope']['extent'] for i in found}, {'part'})
                self.assertEqual({i['fit']['status'] for i in found}, {'unknown'})

    def test_development_report_is_asserted_with_whole_scope(self):
        docs = {d['doc_id']: d for d in json.loads((ROOT / 'recall-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
        tasks = {t['task_id']: t for t in json.loads((ROOT / 'recall-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        found = observations(tasks['AB018']['query'], docs['AA012']['expected_text'])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['observed_state'], 'done')
        self.assertEqual((found[0]['claim_scope']['extent'], found[0]['claim_scope']['quantity']), ('whole', 18))


class SourceLinkedRecallTests(unittest.TestCase):
    def test_explicit_alias_links_canonical_query_to_body_name(self):
        text = '은하 표찰 대조를 은하표찰이라고 부른다. 은하표찰을 전부 완료했다.'
        found = observations('은하 표찰 대조를 전부 완료한 기록', text)
        self.assertEqual({i['observed_state'] for i in found}, {'done'})
        self.assertTrue(any(i['scope'].get('source_links') for i in found))

    def test_explicit_alias_links_body_canonical_to_query_name(self):
        text = '은하 표찰 대조는 별표 또는 은하표찰로 불린다. 은하 표찰 대조를 완료했다.'
        found = observations('별표를 완료한 기록', text)
        self.assertEqual({i['observed_state'] for i in found}, {'done'})

    def test_alias_requires_source_declaration(self):
        text = '은하 표찰 대조 관련 문서다. 은하표찰을 전부 완료했다.'
        self.assertEqual(observations('은하 표찰 대조를 완료한 기록', text), [])

    def test_alias_does_not_equate_different_business_actions(self):
        text = '은하 표찰 대조를 은하표찰이라고 부른다. 은하표찰 검수를 완료했다.'
        self.assertEqual(observations('은하 표찰 대조를 완료한 기록', text), [])

    def test_ambiguous_alias_cannot_identify_either_business(self):
        text = ('은하 표찰 대조를 별표라고 부른다. 은하 목록 대조를 별표라고 부른다. '
                '별표를 완료했다.')
        for query in ('은하 표찰 대조를 완료한 기록', '은하 목록 대조를 완료한 기록', '별표를 완료한 기록'):
            with self.subTest(query=query):
                self.assertEqual(observations(query, text), [])

    def test_adjacent_explicit_subsets_keep_the_local_subject(self):
        text = '은하 봉투 대조는 아홉 묶음 모두 완료했다. 그 가운데 젖은씨 구역 세 묶음은 대조를 마친 부분이다.'
        found = observations('은하 봉투 대조에서 젖은씨 구역 세 묶음을 완료한 문서', text)
        part = [i for i in found if i['claim_scope']['extent'] == 'part']
        self.assertEqual(len(part), 1)
        self.assertEqual(part[0]['observed_state'], 'done')
        self.assertIsNone(part[0]['claim_scope']['total'])
        self.assertEqual(part[0]['claim_scope']['part_label'], '젖은씨 구역')
        self.assertIn(part[0]['clause'], text)
        self.assertTrue(part[0]['scope'].get('source_links'))

    def test_new_named_business_blocks_local_subject_inheritance(self):
        text = ('은하 봉투 대조는 아홉 묶음 모두 완료했다. 다른 업무인 달빛 목록 대조는 열 권을 다룬다. '
                '그 가운데 앞 세 권은 대조를 마친 부분이다.')
        found = observations('은하 봉투 대조에서 앞 세 권을 완료한 문서', text)
        self.assertFalse(any(i['claim_scope']['extent'] == 'part' for i in found))

    def test_two_named_subjects_do_not_choose_one_antecedent(self):
        text = '은하 봉투와 달빛 봉투 대조는 아홉 묶음을 다룬다. 그 가운데 세 묶음은 대조를 완료했다.'
        self.assertEqual(observations('은하 봉투 대조를 완료한 기록', text), [])

    def test_unrelated_intervening_sentence_expires_local_link(self):
        text = '은하 봉투 대조는 아홉 묶음을 완료했다. 담당자는 휴가 일정을 공지했다. 그 가운데 세 묶음은 대조를 마쳤다.'
        found = observations('은하 봉투 대조를 완료한 기록', text)
        self.assertEqual(len(found), 1)

    def test_development_omitted_subject_retains_named_partial_fact(self):
        docs = {d['doc_id']: d for d in json.loads((ROOT / 'recall-dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
        tasks = {t['task_id']: t for t in json.loads((ROOT / 'recall-dev/bundle/tasks.json').read_text(encoding='utf8'))}
        found = observations(tasks['AB004']['query'], docs['AA006']['expected_text'])
        part = [i for i in found if i['claim_scope']['part_label'] == '젖은씨 구역']
        self.assertEqual(len(part), 1)
        self.assertEqual(part[0]['observed_state'], 'done')
        self.assertEqual(part[0]['claim_scope']['quantity'], 3)
        self.assertIsNone(part[0]['claim_scope']['total'])
        self.assertEqual(part[0]['fit']['status'], 'supported')
        self.assertFalse(any('미루연구실' in i['state_expression'] for i in found))


if __name__ == '__main__':
    unittest.main()

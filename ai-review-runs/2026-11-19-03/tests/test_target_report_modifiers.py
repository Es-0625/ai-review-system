"""Spec review 02: reporter designations cannot hide verbal/modal syntax."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence


def observations(text, query='푸른 표찰 배포를 완료한 자료'):
    return target_evidence(query_constraints(query), text)['observations']


def paths(actor):
    return {
        'direct': f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.',
        'heading': f'푸른 표찰 배포\n마쳤다고 {actor}가 보고했다.',
        'alias': f'푸른 표찰 배포를 소라라고 부른다. 소라를 마쳤다고 {actor}가 보고했다.',
        'continuation': f'푸른 표찰 배포는 승인됐지만 마쳤다고 {actor}가 보고했다.',
        'adjacent': f'푸른 표찰 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 {actor}가 보고했다.',
        'receipt': f'푸른 표찰 배포를 마쳤다는 {actor}의 보고가 접수됐다.',
    }


class ReporterModifierGrammarTests(unittest.TestCase):
    def assert_unsettled(self, text):
        found = observations(text)
        self.assertEqual([item['state'] for item in found], ['uncertain'], found)
        self.assertEqual([item['fit']['status'] for item in found], ['unknown'], found)

    def test_reviewed_attributive_modifiers_are_not_names_on_all_six_paths(self):
        for modifier in ('가정한', '상상한', '추정되는', '없는'):
            for path, text in paths(modifier + ' 담당자').items():
                with self.subTest(modifier=modifier, path=path):
                    self.assert_unsettled(text)

    def test_verbal_endings_stay_unresolved_independently_of_verb_stem(self):
        for modifier in ('가정하는', '상상했던', '추정된', '추정될', '가정할',
                         '존재하지않는', '믿는', '믿은', '믿고', '가정하며'):
            for path, text in paths(modifier + ' 담당자').items():
                with self.subTest(modifier=modifier, path=path):
                    self.assert_unsettled(text)

    def test_joining_an_unsettled_modifier_to_role_cannot_make_a_nominal(self):
        for modifier in ('가정한', '상상한', '추정되는', '없는', '존재하지않는', '믿고'):
            for separator in ('', ' ', '  '):
                for path, text in paths(modifier + separator + '담당자').items():
                    with self.subTest(modifier=modifier, separator=separator, path=path):
                        self.assert_unsettled(text)

    def test_modal_adverbs_and_conditions_before_actor_do_not_assert_event(self):
        for modifier in ('아마', '아마도', '어쩌면', '혹시', '가정상', '가정하에',
                         '가정아래', '가정 아래', '가정하고', '가정하면', '가정해서', '가정해'):
            for separator in ('', ' '):
                with self.subTest(modifier=modifier, separator=separator):
                    self.assert_unsettled('푸른 표찰 배포를 마쳤다고 ' + modifier + separator + '담당자가 보고했다.')

    def test_modifiers_after_actor_cannot_be_dropped_from_the_report(self):
        for tail in ('담당자가 가정하고 보고했다', '담당자가 아마 보고했다',
                     '담당자의 추정 보고가 접수됐다', '담당자를 가정한 사람이 보고했다',
                     '담당자라고 가정한 사람이 보고했다', '담당자가 없는 보고가 접수됐다',
                     '담당자가 보고했다고 가정한다', '담당자가 보고했다면 사실이다'):
            with self.subTest(tail=tail):
                self.assert_unsettled('푸른 표찰 배포를 마쳤다고 ' + tail + '.')

    def test_closed_and_free_designations_keep_same_spacing_boundary(self):
        for designation, role in (('인수', '담당자'), ('민서', '담당자'), ('김민서', '책임자'),
                                  ('관측실', '담당자'), ('가정통신문', '담당자'), ('가상계좌', '담당자')):
            for separator in ('', ' ', '  '):
                for path, text in paths(designation + separator + role).items():
                    with self.subTest(designation=designation, separator=separator, path=path):
                        found = observations(text)
                        expected = 'done' if designation in ('인수', '관측실') else 'uncertain'
                        self.assertEqual([item['state'] for item in found], [expected])

    def test_reporter_modifier_does_not_change_target_name_substrings(self):
        for name in ('가정통신문', '가정한도', '가상 전시실', '상상한마당', '미확인 차량'):
            with self.subTest(name=name):
                text = f'{name} 점검을 마쳤다고 인수 담당자가 보고했다.'
                self.assertEqual([item['state'] for item in observations(text, name + ' 점검 완료 여부')], ['done'])

    def test_partial_nominal_report_and_hypothetical_report_keep_separate_fit(self):
        query = '푸른 표찰 열 묶음 전체 배포를 완료한 자료'
        for actor, state in (('인수담당자', 'done'), ('가정한담당자', 'uncertain')):
            with self.subTest(actor=actor):
                text = f'푸른 표찰 열 묶음 중 앞 세 묶음 배포를 마쳤다고 {actor}가 보고했다.'
                found = observations(text, query)
                self.assertEqual([item['state'] for item in found], [state])
                self.assertEqual(found[0]['fit']['status'], 'unknown')
                self.assertEqual(found[0]['claim_scope']['quantity'], 3)
                self.assertEqual(found[0]['claim_scope']['total'], 10)

    def test_free_person_name_remains_unresolved_without_a_name_dictionary(self):
        # Every free name is outside the closed designation grammar. This is
        # parser inability, not a semantic uncertainty label for the source.
        self.assert_unsettled('푸른 표찰 배포를 마쳤다고 지한 담당자가 보고했다.')


if __name__ == '__main__':
    unittest.main()

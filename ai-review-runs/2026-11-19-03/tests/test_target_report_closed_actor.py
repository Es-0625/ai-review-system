"""Spec03: only closed generic duties/places may qualify a reporting role."""
import unittest

from doc_service.search_intent import query_constraints, target_evidence


def observe(text, query='푸른 표찰 배포를 완료한 자료'):
    return target_evidence(query_constraints(query), text)['observations']


def route_texts(actor):
    return (
        f'푸른 표찰 배포를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포\n마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포를 소라라고 부른다. 소라를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포는 승인됐지만 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 {actor}가 보고했다.',
        f'푸른 표찰 배포를 마쳤다는 {actor}의 보고가 접수됐다.',
    )


class ClosedReporterGrammarTests(unittest.TestCase):
    def assert_unresolved(self, text):
        found = observe(text)
        self.assertEqual([item['state'] for item in found], ['uncertain'])
        self.assertEqual([item['fit']['status'] for item in found], ['unknown'])

    def test_unparsed_modifiers_are_not_nominal_by_default_on_any_route(self):
        for modifier in ('가정하니', '가정하니까', '생각하므로', '알려졌다기에',
                         '분명히', '확실하게', '대체로', '설령', '성실한', '존재하던',
                         '기타직무', '임의식별자'):
            for separator in ('', ' '):
                for text in route_texts(modifier + separator + '담당자'):
                    with self.subTest(modifier=modifier, separator=separator, text=text):
                        self.assert_unresolved(text)

    def test_person_organization_and_business_names_remain_unresolved(self):
        for designation in ('민서', '김민서', '가정통신문', '가상계좌', '해오름기관',
                            '"인수"', '인수팀', '새관측실'):
            for text in route_texts(designation + ' 담당자'):
                with self.subTest(designation=designation, text=text):
                    self.assert_unresolved(text)

    def test_closed_roles_and_generic_duties_places_keep_fact_reports(self):
        for role in ('담당자', '책임자', '관리자', '작성자', '검수자', '팀장'):
            for designation in ('', '인수', '계측', '현장', '접수', '운영', '관리',
                                '기록', '검수', '관측실', '자료실', '기록실', '관리실'):
                for separator in ('', ' '):
                    actor = designation + (separator if designation else '') + role
                    particle = '이' if role == '팀장' else '가'
                    for text in (f'푸른 표찰 배포를 마쳤다고 {actor}{particle} 보고했다.',
                                 f'푸른 표찰 배포를 마쳤다는 {actor}의 보고가 접수됐다.'):
                        with self.subTest(actor=actor, text=text):
                            self.assertEqual([item['state'] for item in observe(text)], ['done'])

    def test_a_supported_designation_inside_a_longer_name_does_not_match(self):
        for designation in ('임시인수', '인수예정', '인수중', '현장외', '관측실장',
                            '신규자료실', '안전관리', '계측지원', '현장 안전'):
            with self.subTest(designation=designation):
                self.assert_unresolved(f'푸른 표찰 배포를 마쳤다고 {designation} 담당자가 보고했다.')

    def test_possessive_receipt_existence_and_received_report_share_actor_gate(self):
        for actor in ('가정하니까담당자', '민서 담당자', '기타직무 책임자'):
            for tail in (f'{actor}의 보고가 있다', f'{actor} 보고가 접수됐다',
                         f'{actor}의 보고를 받았다', f'{actor}의 기록이 있다'):
                with self.subTest(actor=actor, tail=tail):
                    self.assert_unresolved(f'푸른 표찰 배포를 마쳤다는 {tail}.')

    def test_free_reporter_name_can_be_completed_object_without_being_a_reporter(self):
        for target in ('가정통신문', '가상계좌', '민서표', '해오름기관 안내판'):
            with self.subTest(target=target):
                text = f'{target} 점검을 마쳤다고 인수 담당자가 보고했다.'
                self.assertEqual([item['state'] for item in observe(text, target + ' 점검 완료 여부')], ['done'])

    def test_explicit_actual_result_does_not_invent_free_name_parser_support(self):
        text = ('푸른 표찰 배포를 마쳤다고 민서 담당자가 보고했다. '
                '이 보고는 실제 작업 결과에 관한 진술이다.')
        # Source-true completion report, deliberately outside parser support;
        # this uncertain output is a documented miss, not improved accuracy.
        self.assert_unresolved(text)


if __name__ == '__main__':
    unittest.main()

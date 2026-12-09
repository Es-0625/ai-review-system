import io,unittest
from run_search_tests import RecordingResult

class ReportCountingTests(unittest.TestCase):
    def test_multiple_failed_subtests_count_one_failed_method(self):
        class Example(unittest.TestCase):
            def test_failed(self):
                for n in range(4):
                    with self.subTest(n=n):self.fail('intentional nested assertion')
            def test_passed(self):self.assertTrue(True)
        result=unittest.TextTestRunner(stream=io.StringIO(),resultclass=RecordingResult).run(unittest.defaultTestLoader.loadTestsFromTestCase(Example))
        self.assertEqual(result.testsRun,2)
        self.assertEqual(len(result.failures),4)
        self.assertEqual(len(result.successful_tests),1)
        self.assertFalse(result.wasSuccessful())

    def test_errors_and_skips_are_not_successes(self):
        class Example(unittest.TestCase):
            def test_error(self):raise ValueError('intentional')
            @unittest.skip('intentional')
            def test_skipped(self):pass
        result=unittest.TextTestRunner(stream=io.StringIO(),resultclass=RecordingResult).run(unittest.defaultTestLoader.loadTestsFromTestCase(Example))
        self.assertEqual(result.testsRun,2)
        self.assertEqual(len(result.successful_tests),0)
        self.assertEqual(len(result.errors),1)
        self.assertEqual(len(result.skipped),1)

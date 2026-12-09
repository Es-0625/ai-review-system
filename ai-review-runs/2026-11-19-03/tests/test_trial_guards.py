from pathlib import Path
import hashlib,json,sys,tempfile,unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import run_comparison


class GuardTests(unittest.TestCase):
    def test_manifest_rejects_unlisted_required_file(self):
        self.assertIn('expected_files',run_comparison.check_manifest.__code__.co_varnames,'Complete manifest coverage not checked')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'first.py').write_text('x=1',encoding='utf8');(root/'second.py').write_text('x=2',encoding='utf8')
            row={'path':'first.py','sha256':hashlib.sha256((root/'first.py').read_bytes()).hexdigest()}
            path=root/'manifest.json';path.write_text(json.dumps({'files':[row]}),encoding='utf8')
            with patch.object(run_comparison,'ROOT',root):
                with self.assertRaises(AssertionError):run_comparison.check_manifest(path,[root/'first.py',root/'second.py'])

    def test_failed_response_status_is_not_success(self):
        self.assertTrue(hasattr(run_comparison,'completion_status'),'Trial failure status helper missing')
        self.assertEqual(run_comparison.completion_status({'arms':{'body':{'execution_failures':0},'metadata':{'execution_failures':1},'improved':{'execution_failures':0}}}),'failed_responses')
        self.assertEqual(run_comparison.completion_status({'arms':{'body':{'execution_failures':0}}}),'completed')

    def test_usage_expectations_follow_successful_responses_per_arm(self):
        self.assertTrue(hasattr(run_comparison,'expected_query_usage'),'Failure-aware usage missing')
        records=[{'actor':'P01','body':{'execution_ok':False},'metadata':{'execution_ok':True},'improved':{'execution_ok':True}},
                 {'actor':'P02','body':{'execution_ok':True},'metadata':{'execution_ok':True},'improved':{'execution_ok':True}}]
        self.assertEqual(run_comparison.expected_query_usage(records,'body','P01'),0)
        self.assertEqual(run_comparison.expected_query_usage(records,'metadata','P01'),1)
        self.assertEqual(run_comparison.expected_query_usage(records,'body','P02'),1)

    def test_second_holdout_attempt_is_rejected_without_new_output(self):
        self.assertTrue(hasattr(run_comparison,'claim_holdout_attempt'),'One-shot evaluation guard missing')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);(root/'reports').mkdir()
            with patch.object(run_comparison,'ROOT',root):
                first=run_comparison.Trial('holdout',root/'reports/holdout-01')
                with self.assertRaises(FileExistsError):run_comparison.Trial('holdout',root/'reports/holdout-02')
                self.assertFalse((root/'reports/holdout-02').exists())
                self.assertEqual(first.services,{})

    def test_review_hashes_must_cover_every_protected_file(self):
        import seal_inputs
        self.assertTrue(hasattr(seal_inputs,'require_complete_review'),'Review coverage guard missing')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);first=root/'first.py';second=root/'second.py'
            first.write_text('x=1',encoding='utf8');second.write_text('x=2',encoding='utf8')
            with patch.object(seal_inputs,'ROOT',root):
                with self.assertRaises(AssertionError):seal_inputs.require_complete_review({'first.py':hashlib.sha256(first.read_bytes()).hexdigest()},[first,second])

if __name__=='__main__':unittest.main()

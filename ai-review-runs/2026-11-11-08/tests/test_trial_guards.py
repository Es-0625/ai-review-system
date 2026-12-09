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

if __name__=='__main__':unittest.main()

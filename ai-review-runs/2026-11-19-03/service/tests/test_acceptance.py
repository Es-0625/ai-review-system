"""Run immutable C v4 request vectors through the implemented dispatcher."""
import importlib.util
import os
from pathlib import Path
import unittest
import uuid


class AcceptanceTests(unittest.TestCase):
    def test_service_is_implemented(self):
        self.assertIsNotNone(importlib.util.find_spec('doc_service'), 'actual service package must exist')

    def test_full_c_v4_acceptance(self):
        from acceptance import Run
        default = Path(__file__).resolve().parents[1] / 'reports' / 'unittest-acceptance' / uuid.uuid4().hex
        evidence = Path(os.environ.get('P1R_TEST_REPORT_DIR', str(default)))
        result = Run(evidence).execute()
        failures = [f"{r['id']}: {r.get('error')}" for r in result['results'] if not r['passed']]
        self.assertEqual(failures, [], f'Evidence retained at {evidence}\n' + '\n'.join(failures))


if __name__ == '__main__':
    unittest.main()

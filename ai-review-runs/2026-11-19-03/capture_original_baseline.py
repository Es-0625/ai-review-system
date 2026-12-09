"""Execute the predecessor's sealed test IDs against this run's code and fixtures."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import run_search_tests


ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / '2026-11-18-06'


def main():
    manifest = json.loads((OLD / 'code-manifest.json').read_text(encoding='utf8'))
    selected = (OLD / manifest['new_tests_run']).resolve()
    if not selected.is_relative_to(OLD / 'reports'):
        raise ValueError('The sealed test selection must be under predecessor reports')
    selection = json.loads((selected / 'selection.json').read_text(encoding='utf8'))
    data = (selected / 'result.json').read_bytes()
    if hashlib.sha256(data).hexdigest() != selection['files']['result.json']:
        raise ValueError('The predecessor result differs from its selection hash')
    record = json.loads(data)
    ids = record['successful_tests']
    if (record['success'] is not True or record['executed'] != 907 or record['passed'] != 907
            or len(ids) != 907 or len(set(ids)) != 907
            or any(record[key] for key in ('failures', 'errors', 'skipped'))):
        raise ValueError('The predecessor must supply 907 distinct successful test IDs')
    sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'service'), str(ROOT)]
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromNames(ids)
    if loader.errors or suite.countTestCases() != len(ids):
        raise ValueError(f'Test IDs could not be loaded in the new run: {loader.errors}')
    reference = '../' + OLD.name + '/' + manifest['new_tests_run'] + '/result.json#successful_tests'
    with patch.object(unittest.defaultTestLoader, 'discover', return_value=suite), \
            patch.object(sys, 'argv', ['run_search_tests.py', '--pattern', reference,
                                       '--output', str(ROOT / 'reports/baseline-02')]):
        run_search_tests.main()


if __name__ == '__main__':
    main()

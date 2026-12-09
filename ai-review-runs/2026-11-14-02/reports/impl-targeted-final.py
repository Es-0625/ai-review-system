"""Record only implementation-related suites; root owns the full regression."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
PATTERNS = ['test_recall_report*.py', 'test_target_report*.py',
            'test_evidence_recall*.py', 'test_focus*.py', 'test_question_scope.py']


def ids(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from ids(item)
        else:
            yield item.id()


def main():
    output = ROOT / 'reports/impl-targeted-final-01'
    output.mkdir(exist_ok=False)
    suite = unittest.TestSuite(unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern=p)
                               for p in PATTERNS)
    test_ids = list(ids(suite))
    with (output / 'stdout.txt').open('w', encoding='utf8') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    paths = [*sorted((ROOT / 'service/doc_service').glob('*.py')),
             *sorted({path for pattern in PATTERNS for path in (ROOT / 'tests').glob(pattern)})]
    payload = {'scope': 'targeted implementation suites, not full regression or search comparison',
               'patterns': PATTERNS, 'tests_run': result.testsRun, 'passed': result.wasSuccessful(),
               'failures': len(result.failures), 'errors': len(result.errors), 'skipped': len(result.skipped),
               'test_ids': test_ids, 'test_ids_sha256': hashlib.sha256('\n'.join(test_ids).encode()).hexdigest(),
               'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in paths},
               'stdout_sha256': hashlib.sha256((output / 'stdout.txt').read_bytes()).hexdigest()}
    (output / 'result.json').write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(json.dumps({k: payload[k] for k in ['tests_run', 'passed', 'failures', 'errors', 'skipped']}))
    raise SystemExit(0 if result.wasSuccessful() else 1)


if __name__ == '__main__':
    main()

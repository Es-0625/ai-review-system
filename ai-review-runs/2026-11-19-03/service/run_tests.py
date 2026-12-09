"""Run unittest discovery and retain exact results in a new report directory."""
import argparse
import io
import json
import os
from pathlib import Path
import platform
import sys
import time
import unittest


class RecordingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.success_ids = []

    def addSuccess(self, test):
        self.success_ids.append(test.id())
        super().addSuccess(test)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--pattern', default='test_*.py')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ['P1R_TEST_REPORT_DIR'] = str(args.output.resolve() / 'acceptance')
    stream = io.StringIO()
    started = time.perf_counter_ns()
    tests = unittest.defaultTestLoader.discover('tests', pattern=args.pattern)
    result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=RecordingResult).run(tests)
    errors = [{'test': test.id(), 'traceback': trace} for test, trace in result.errors]
    failures = [{'test': test.id(), 'traceback': trace} for test, trace in result.failures]
    failed_ids = {getattr(test, 'test_case', test).id() for test, _ in result.failures + result.errors}
    report = {'suite': 'unittest', 'executed': result.testsRun, 'passed': len(result.success_ids),
              'failed': len(failed_ids), 'skipped': len(result.skipped), 'errors': errors, 'failures': failures,
              'successful_tests': result.success_ids, 'elapsed_ms': (time.perf_counter_ns() - started) / 1e6,
              'command': [sys.executable, *sys.argv], 'cwd': str(Path.cwd()), 'python': platform.python_version(),
              'acceptance_report_path': str((args.output / 'acceptance').resolve()) if (args.output / 'acceptance').exists() else None,
              'exit_code': 0 if result.wasSuccessful() else 1}
    (args.output / 'unittest.log').write_text(stream.getvalue(), encoding='utf-8')
    (args.output / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('executed', 'passed', 'failed', 'skipped', 'exit_code')}))
    if not result.wasSuccessful():
        print(stream.getvalue())
    return report['exit_code']


if __name__ == '__main__':
    raise SystemExit(main())

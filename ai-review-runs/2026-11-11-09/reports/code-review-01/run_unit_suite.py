"""Independently rerun local regression tests, saving immutable evidence."""
from pathlib import Path
import hashlib, json, sys, unittest

ROOT = Path(__file__).resolve().parents[2]


def hashes():
    paths = [*sorted((ROOT / 'service/doc_service').rglob('*.py')), ROOT / 'metrics.py', ROOT / 'run_comparison.py',
             *sorted((ROOT / 'tests').glob('*.py')), ROOT / 'PLAN.md', ROOT / 'build_holdout.py', ROOT / 'seal_inputs.py']
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def main():
    output = Path(sys.argv[1])
    output.mkdir(exist_ok=False)
    before = hashes()
    with (output / 'stdout.txt').open('x', encoding='utf8') as f:
        suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'))
        result = unittest.TextTestRunner(stream=f, verbosity=2).run(suite)
    after = hashes()
    report = {'executed': result.testsRun, 'passed': result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped),
              'errors': [(str(test), text) for test, text in result.errors],
              'failures': [(str(test), text) for test, text in result.failures],
              'skipped': result.skipped, 'code_stable_during_check': before == after,
              'reviewed_source_sha256': before,
              'scope': 'Regression unit suite only; no development/held-out comparison run.'}
    with (output / 'result.json').open('x', encoding='utf8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({k: report[k] for k in ('executed', 'passed', 'code_stable_during_check')}, ensure_ascii=False))
    raise SystemExit(0 if result.wasSuccessful() and before == after else 1)


if __name__ == '__main__':
    main()

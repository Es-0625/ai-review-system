"""Preserve a bounded inherited-harness regression plus fifth-only counts."""
from pathlib import Path
from datetime import datetime, timezone
import contextlib
import hashlib
import json
import shutil
import sys
import unittest

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'tests'), str(root), str(root/'service')]
from run_search_tests import RecordingResult

out = root/'reports/harness-regression-04'
out.mkdir()
owned = ['closure_artifacts.py', 'closure_audit.py', 'closure_build.py', 'closure_continuation.py',
         'closure_fifth.py', 'closure_input_validation.py', 'closure_seal.py', 'closure_trial.py',
         'preflight_inputs.py', 'tests/test_fifth_harness.py', 'tests/test_fifth_inputs.py']
before = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in owned}
for name in owned:
    destination = out/'source'/name
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root/name, destination)
modules = ['test_closure_audit', 'test_closure_continuation', 'test_closure_qa_provenance', 'test_closure_seal',
           'test_generation_harness', 'test_generation_preflight', 'test_generation_review_guards',
           'test_successor_harness', 'test_successor_inputs', 'test_trial_guards',
           'test_fifth_harness', 'test_fifth_inputs']
suite = unittest.defaultTestLoader.loadTestsFromNames(modules)
with (out/'stdout.txt').open('x', encoding='utf8') as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
    result = unittest.TextTestRunner(stream=log, verbosity=2, resultclass=RecordingResult).run(suite)
after = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in owned}
new = [name for name in result.successful_tests if name.startswith(('test_fifth_harness.', 'test_fifth_inputs.'))]
report = {'executed': result.testsRun, 'passed': len(result.successful_tests), 'successful_tests': result.successful_tests,
          'failures': [(str(t), s) for t, s in result.failures], 'errors': [(str(t), s) for t, s in result.errors],
          'skipped': [(str(t), s) for t, s in result.skipped], 'success': result.wasSuccessful(),
          'new_fifth_passed': len(new), 'inherited_harness_passed': len(result.successful_tests)-len(new),
          'source_sha256': before, 'source_unchanged': before == after,
          'finished_utc': datetime.now(timezone.utc).isoformat(),
          'scope': 'Bounded synthetic harness regression; not the full search/service suite or a fresh evaluation.'}
with (out/'result.json').open('x', encoding='utf8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print({key: report[key] for key in ('executed', 'passed', 'success', 'new_fifth_passed', 'inherited_harness_passed', 'source_unchanged')})
raise SystemExit(0 if report['success'] and report['source_unchanged'] else 1)

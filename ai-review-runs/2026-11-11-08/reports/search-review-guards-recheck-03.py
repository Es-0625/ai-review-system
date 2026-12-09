"""Pure runner-guard probes. Does not execute Trial or open evaluation inputs."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_comparison as runner


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


out = {'source_sha256': {'run_comparison.py': sha(ROOT / 'run_comparison.py')}}
with tempfile.TemporaryDirectory(prefix='p1r-review-guards-') as temp:
    scratch = Path(temp)
    first = scratch / 'first.py'
    second = scratch / 'second.py'
    first.write_text('x = 1\n', encoding='utf-8')
    second.write_text('x = 2\n', encoding='utf-8')
    rows = [{'path': file.name, 'sha256': sha(file)} for file in (first, second)]
    for case, entries in [('omitted', rows[:1]), ('complete', rows), ('duplicate', rows + rows[:1])]:
        manifest = scratch / (case + '.json')
        manifest.write_text(json.dumps({'files': entries}), encoding='utf-8')
        with patch.object(runner, 'ROOT', scratch):
            try:
                runner.check_manifest(manifest, [first, second])
            except AssertionError:
                accepted = False
            else:
                accepted = True
        out['manifest_' + case + '_accepted'] = accepted
assert not out['manifest_omitted_accepted'] and out['manifest_complete_accepted'] and not out['manifest_duplicate_accepted']

# Execute the actual post-query usage-check AST with a failed search fixture.
# The monthly usage of a rolled-back/denied query is zero, while two other
# successful conditions have usage one. No service or whole trial is run.
source = ROOT / 'run_comparison.py'
tree = ast.parse(source.read_text(encoding='utf-8'))
trial = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'Trial')
execute = next(node for node in trial.body if isinstance(node, ast.FunctionDef) and node.name == 'execute')
block = next(node for node in execute.body if isinstance(node, ast.For) and isinstance(node.target, ast.Tuple)
             and [name.id for name in node.target.elts] == ['arm', 'svc'])
written = []
stable = {'unchanged': True}
services = {arm: SimpleNamespace(repo=SimpleNamespace(inspect=lambda: stable,
            usage=lambda owner, count=(0 if arm == 'body' else 1): {'monthly_documents': 12, 'monthly_queries': count}))
            for arm in ('body', 'metadata', 'improved')}
namespace = {'self': SimpleNamespace(services=services, output=Path('unused-review-output')),
             'before': {arm: stable for arm in services}, 'usage': {}, 'candidates': {'P01': []}, 'tasks': [None] * 3,
             'write': lambda path, value: written.append(path.name)}
try:
    exec(compile(ast.Module(body=[block], type_ignores=[]), str(source), 'exec'), namespace)
except AssertionError:
    out['failed_response_blocked_before_summary_by_usage_check'] = True
else:
    out['failed_response_blocked_before_summary_by_usage_check'] = False
out['writes_reached'] = written
out['completion_status_for_one_error'] = runner.completion_status({'arms': {'body': {'execution_failures': 1},
                                                  'metadata': {'execution_failures': 0}, 'improved': {'execution_failures': 0}}})
out['post_query_block_line'] = block.lineno
with (ROOT / 'reports/search-review-guards-recheck-03.json').open('x', encoding='utf-8') as file:
    json.dump(out, file, ensure_ascii=False, indent=2)
    file.write('\n')
print(json.dumps(out, ensure_ascii=False, indent=2))

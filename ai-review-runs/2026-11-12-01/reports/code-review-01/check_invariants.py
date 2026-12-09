"""Static old-source comparison; never opens held-out content."""
from pathlib import Path
import ast
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-11-09'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_ast(path):
    return ast.parse(path.read_text(encoding='utf8'))

def nodes(tree):
    return {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}

def dump(node):
    return ast.dump(node, include_attributes=False)

source_rows = []
for path in sorted((ROOT / 'service/doc_service').glob('*.py')):
    relative = path.relative_to(ROOT)
    old_path = OLD / relative
    source_rows.append({'path': relative.as_posix(), 'new_sha256': digest(path),
                        'old_sha256': digest(old_path) if old_path.exists() else None,
                        'byte_unchanged': path.read_bytes() == old_path.read_bytes() if old_path.exists() else False})

old_tree = read_ast(OLD / 'service/doc_service/search_intent.py')
new_tree = read_ast(ROOT / 'service/doc_service/search_intent.py')
old_nodes, new_nodes = nodes(old_tree), nodes(new_tree)
checks = []
for function in ['normalize', 'terms', 'clauses', 'is_negative', 'action_set', 'primary_role', 'time_fit']:
    checks.append({'claim': function + ' AST unchanged',
                   'passed': dump(old_nodes[function]) == dump(new_nodes[function])})

old_explain, new_explain = old_nodes['explain'], new_nodes['explain']
checks.append({'claim': 'explain statements before return (including fields, unique terms and score) AST unchanged',
               'passed': [dump(n) for n in old_explain.body[:-1]] == [dump(n) for n in new_explain.body[:-1]]})
old_return, new_return = old_explain.body[-1].value, new_explain.body[-1].value
new_return_without_observation = ast.Dict(keys=[k for k in new_return.keys if k.value != 'target_evidence'],
    values=[v for k, v in zip(new_return.keys, new_return.values) if k.value != 'target_evidence'])
checks.append({'claim': 'explain return unchanged except new target_evidence field',
               'passed': dump(old_return) == dump(new_return_without_observation)})

def time_block(node):
    body = node.body
    start = next(i for i, n in enumerate(body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'times' for t in n.targets))
    return [dump(n) for n in body[start:] if not isinstance(n, ast.Return)]

checks.append({'claim': 'query_constraints numeric time extraction AST unchanged',
               'passed': time_block(old_nodes['query_constraints']) == time_block(new_nodes['query_constraints'])})
checks.append({'claim': 'body/metadata implementation search.py exact bytes unchanged',
               'passed': digest(OLD / 'service/doc_service/search.py') == digest(ROOT / 'service/doc_service/search.py')})
checks.append({'claim': 'dispatcher.py default and request validation exact bytes unchanged',
               'passed': digest(OLD / 'service/doc_service/dispatcher.py') == digest(ROOT / 'service/doc_service/dispatcher.py')})

old_test_rows = []
for path in sorted((OLD / 'tests').glob('*.py')):
    new_path = ROOT / 'tests' / path.name
    old_test_rows.append({'path': str(path.relative_to(OLD)).replace('\\', '/'),
                          'old_sha256': digest(path),
                          'new_sha256': digest(new_path) if new_path.exists() else None,
                          'byte_unchanged': new_path.exists() and path.read_bytes() == new_path.read_bytes()})

result = {'source_scope': 'Current and 09 service/doc_service and test Python files only',
          'checks': checks, 'source_files': source_rows, 'inherited_tests': old_test_rows,
          'static_invariants_passed': all(c['passed'] for c in checks)}
destination = Path(__file__).with_name(sys.argv[1] if len(sys.argv) > 1 else 'invariants-01.json')
with destination.open('x', encoding='utf8') as output:
    json.dump(result, output, ensure_ascii=False, indent=2)
print(json.dumps({'checks': checks, 'changed_source': [r['path'] for r in source_rows if not r['byte_unchanged']],
                  'changed_inherited_tests': [r['path'] for r in old_test_rows if not r['byte_unchanged']]},
                 ensure_ascii=False, indent=2))

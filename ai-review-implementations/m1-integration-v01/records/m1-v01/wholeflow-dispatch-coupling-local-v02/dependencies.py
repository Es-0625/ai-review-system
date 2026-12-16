"""Exact local coupling import/material closure; never sweep records for inputs."""
from pathlib import Path
import hashlib
import json
import re

def descriptor(path):
    path = path.resolve()
    body = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(body).hexdigest(), 'bytes': len(body)}

def walk(entries):
    seen, external, directory_refs = set(), set(), set()
    queue = list(entries)
    while queue:
        path = queue.pop().resolve()
        if path in seen:
            continue
        assert path.is_file(), str(path)
        seen.add(path)
        if path.suffix != '.mjs':
            continue
        source = path.read_text('utf8')
        imports = re.findall(r'''(?:\bfrom\s*|\bimport\s*\(?\s*)['"]([^'"]+)['"]''', source)
        materials = re.findall(r'''(?:new\s+URL|readText|read)\(\s*['"]([^'"]+)['"]''', source)
        external.update(spec for spec in imports if not spec.startswith('.'))
        for spec in [*imports, *materials]:
            if not spec.startswith('.'):
                continue
            target = (path.parent / spec).resolve()
            if target.is_dir():
                directory_refs.add(str(target))
                continue
            assert target.is_file(), (str(path), spec)
            queue.append(target)
    return seen, external, directory_refs

def closure(r, entries):
    seen, external, directory_refs = walk(entries)
    # Dynamic planDirectory reads used by candidate N05 generation and meaning.
    plan_materials = [r / 'general-m07-candidate-proposal-v02/plan' / name for name in [
        'evaluation-manifest.json',
        'prompts/shared-mandatory-rules.txt',
        'prompts/shared-output-checks.txt',
        'prompts/candidate-review.txt',
    ]]
    seen.update(path.resolve() for path in plan_materials)
    # rules.mjs builds this URL with RULES_FILE, so a literal-only walk cannot see it.
    rules_module = r / 'general-m07-candidate-proposal-v02/candidate/vendor/f01/rules.mjs'
    rule_names = re.findall(r"export const RULES_FILE = '([^']+)';", rules_module.read_text('utf8'))
    assert rule_names == ['f01-rules-v07.json']
    rule_material = (rules_module.parent / '../basis' / rule_names[0]).resolve()
    seen.add(rule_material)
    # The only preserved external result/raw-output pairs replayed by the fixture.
    origin = r.parents[3] / 'ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1'
    fixed = []
    for identifier, name in [('E001', '000008-raw-output.txt'), ('E002', '000037-raw-output.txt')]:
        result = (origin / (identifier + '.result.json')).resolve()
        ref = json.loads(result.read_text('utf8'))['artifacts']['output']
        actual = Path(ref['record_ref']).resolve()
        assert actual == (origin / 'events' / name).resolve()
        assert descriptor(actual) == ref
        fixed.extend([result, actual])
    seen.update(fixed)
    required = [
        r / 'wholeflow-conversation-proposal-v04/conversations.mjs',
        r / 'wholeflow-f01-session-proposal-v04/session.mjs',
        r / 'wholeflow-f01-meaning-proposal-v03/validator.mjs',
        r / 'wholeflow-baseline-workflow-proposal-v07/turn.mjs',
        r / 'wholeflow-baseline-meaning-proposal-v04/provider.mjs',
        r / 'wholeflow-n05-meaning-proposal-v01/provider.mjs',
        r / 'wholeflow-dispatch-connection-proposal-v01/factory.mjs',
        r / 'wholeflow-conversation-audit-proposal-v03/audit.mjs',
        r / 'general-m07-candidate-proposal-v02/candidate/test/m07-fixtures.mjs',
        r / 'general-m07-candidate-proposal-v02/candidate/test/m07-general-fixtures.mjs',
        r / 'wholeflow-chain-proposal-v01/authored-review.mjs',
    ]
    assert all(path.resolve() in seen for path in required)
    assert not any(path == (r / 'wholeflow-conversation-proposal-v02/conversations.mjs').resolve() for path in seen)
    assert not any(path == (r / 'd07-meaning-policy-v01/checker.mjs').resolve() for path in seen)
    return {
        'schema_version': 'M1-DISPATCH-COUPLING-DEPENDENCIES-0.2',
        'entrypoints': [str(path.resolve()) for path in entries],
        'files': [descriptor(path) for path in sorted(seen)],
        'fixed_MT03_result_and_output_files': [str(path) for path in fixed],
        'local_n05_plan_materials': [str(path.resolve()) for path in plan_materials],
        'dynamic_f01_rule_material': descriptor(rule_material),
        'external_imports': sorted(external),
        'directory_references_not_recursed': sorted(directory_refs),
        'scope': 'Recursive relative imports and literal material reads from the one test entrypoint, plus exact N05 plan files and two explicitly named MT03 result/raw-output pairs.',
        'broad_record_directory_discovery': False,
        'actual_model_calls': 0,
        'not_live_execution_freeze': True,
    }

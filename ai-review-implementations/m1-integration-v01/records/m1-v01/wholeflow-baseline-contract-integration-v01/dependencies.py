"""Exact import/material closure, adapted from verified local-v02 and coupling-v02."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import re

ENTRYPOINTS = [
    'wholeflow-n05-meaning-proposal-v04/provider.mjs',
    'wholeflow-baseline-meaning-proposal-v07/provider.mjs',
    'wholeflow-baseline-meaning-proposal-v07/contract.mjs',
    'wholeflow-baseline-workflow-proposal-v11/turn.mjs',
    'wholeflow-baseline-workflow-proposal-v11/monitored-turn.mjs',
    'wholeflow-baseline-workflow-proposal-v11/reply.mjs',
    'wholeflow-conversation-proposal-v08/conversations.mjs',
    'wholeflow-controller-proposal-v14/runner.mjs',
    'wholeflow-controller-proposal-v14/inspection-worker.mjs',
    'wholeflow-controller-proposal-v14/inspection-worker-entry.mjs',
    'wholeflow-environment-proposal-v12/environment.mjs',
    'wholeflow-report-proposal-v09/report.mjs',
]

def descriptor(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'record_ref': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}

def walk(entries):
    seen, external, directories, edges = set(), set(), set(), []
    queue = list(entries)
    while queue:
        path = Path(queue.pop()).resolve()
        if path in seen:
            continue
        assert path.is_file(), str(path)
        seen.add(path)
        if path.suffix != '.mjs':
            continue
        text = path.read_text('utf8')
        imports = re.findall(r'''(?:\bfrom\s*|\bimport\s*\(?\s*)['"]([^'"]+)['"]''', text)
        materials = re.findall(r'''(?:new\s+URL|readText|read|readBound)\(\s*['"]([^'"]+)['"]''', text)
        external.update(spec for spec in imports if not spec.startswith('.'))
        for spec in [*imports, *materials]:
            if not spec.startswith('.'):
                continue
            target = (path.parent / spec).resolve()
            if target.is_dir():
                directories.add(str(target))
                continue
            assert target.is_file(), (str(path), spec)
            edges.append({'from': str(path), 'to': str(target), 'specifier': spec})
            queue.append(target)
    return seen, external, directories, edges

def known_runtime_reads(r, seen, edges):
    plan = r / 'general-m07-candidate-proposal-v02/plan'
    materials = [plan / name for name in ['evaluation-manifest.json', 'prompts/shared-mandatory-rules.txt',
        'prompts/shared-output-checks.txt', 'prompts/candidate-review.txt']]
    seen.update(path.resolve() for path in materials)
    for path in materials:
        edges.append({'from': str(r / ('wholeflow-n05-meaning-proposal-v04/provider.mjs' if path.name == 'evaluation-manifest.json'
            else 'wholeflow-conversation-proposal-v08/conversations.mjs')), 'to': str(path.resolve()), 'kind': 'exact runtime planDirectory read'})
    rules = r / 'general-m07-candidate-proposal-v02/candidate/vendor/f01/rules.mjs'
    names = re.findall(r"export const RULES_FILE = '([^']+)';", rules.read_text('utf8'))
    assert names == ['f01-rules-v07.json']
    material = (rules.parent / '../basis' / names[0]).resolve()
    assert descriptor(material)['sha256'] == '64dd1ddb80190d77f60f9ee3a3daddcf1d2527b5cb467c352d6371d01283b566'
    seen.add(material)
    edges.append({'from': str(rules.resolve()), 'to': str(material), 'kind': 'RULES_FILE dynamic URL'})
    return materials, material

def closure(r, entries=None, tests=False):
    entries = entries or [r / name for name in ENTRYPOINTS]
    seen, external, directories, edges = walk(entries)
    materials, rules = known_runtime_reads(r, seen, edges)
    instruction = (r / 'baseline-contract-alignment-v01/instructions.mjs').resolve()
    bound_materials = []
    if instruction in seen:
        for relative, digest in [
            ('./baseline-contract.txt', '4be12337edab569a79fd4e44d87ce523d556ac31a7daaa226f0ff664f48acbe8'),
            ('../wholeflow-baseline-proposal-v02/baseline-prompt.txt', 'b88c976b2f3c1b905250a584dc0f2b6dca3b27ba2c03e8b27f0920acb07cf024')]:
            material = (instruction.parent / relative).resolve()
            assert material in seen and any(edge['from'] == str(instruction) and edge['to'] == str(material) for edge in edges)
            ref = descriptor(material); assert ref['sha256'] == digest
            bound_materials.append(ref)
        assert descriptor(instruction)['sha256'] == 'cdd6dd6da66022ccd437567bac4d1afb3ddcf83c81317c7b9ef207e740c4867c'
    fixed = []
    if tests:
        origin = r.parents[3] / 'ai-review-evaluations/2026-12-01-basis-mt03-live-v01/execution/slots/MT03-R1'
        for identifier, name in [('E001', '000008-raw-output.txt'), ('E002', '000037-raw-output.txt')]:
            result = (origin / (identifier + '.result.json')).resolve()
            ref = json.loads(result.read_text('utf8'))['artifacts']['output']
            actual = Path(ref['record_ref']).resolve()
            assert actual == (origin / 'events' / name).resolve()
            assert descriptor(actual) == ref
            fixed.extend([result, actual])
        seen.update(fixed)
    for path in seen:
        assert not re.search(r'd07-meaning-policy-v\d+[/\\]checker\.mjs$', str(path)), str(path)
        if not tests:
            assert not any(part in ['tests', 'test', 'runs', 'local-checks'] for part in path.relative_to(r.parents[3]).parts), str(path)
    return {
        'schema_version': 'M1-U04-DEPENDENCIES-0.1',
        'entrypoints': [str(path.resolve()) for path in entries],
        'files': [descriptor(path) for path in sorted(seen)],
        'edges': edges,
        'external_imports': sorted(external),
        'directory_references_not_recursed': sorted(directories),
        'local_n05_plan_materials': [str(path.resolve()) for path in materials],
        'dynamic_f01_rule_material': descriptor(rules),
        'baseline_instruction_readBound_materials': bound_materials,
        'fixed_MT03_result_and_output_files': [str(path) for path in fixed],
        'scope': 'Actual relative import/literal material closure plus explicit dynamic runtime reads; test closure alone includes fixed MT03 replay pairs.',
        'broad_record_directory_discovery': False,
        'actual_model_calls': 0,
    }

def preserved(before):
    # Prior retention is exact path/hash/byte reinspection, never broad rediscovery.
    prior = before.get('prior_manifest')
    original = []
    if prior:
        assert descriptor(prior['record_ref']) == prior
        original = json.loads(Path(prior['record_ref']).read_text('utf8'))['files']
        assert len(original) == before['prior_files'] == 64336
    refs = {item['record_ref']: item for item in original}
    for item in before['files']:
        if item['record_ref'] in refs: assert refs[item['record_ref']] == item
        refs[item['record_ref']] = item
    def changed_file(item):
        return item['record_ref'] if not Path(item['record_ref']).is_file() or descriptor(item['record_ref']) != item else None
    # Independent read-only hashes; every exact prior path/hash/byte count is still compared.
    with ThreadPoolExecutor(max_workers=16) as pool:
        changed = [item for item in pool.map(changed_file, refs.values()) if item]
    absent = not Path(before['new_actual_directory_must_remain_absent']).exists()
    return {'status': 'passed' if not changed and absent else 'failed', 'files': len(refs),
        'prior_reference_files': len(original), 'additional_direct_refs': len(before['files']),
        'changed_files': changed, 'full_file_set_compared': False, 'recursive_enumeration_performed': False,
        'prior_complete_folder_sets_reused': True, 'whole_original_actual_rehashed': False,
        'new_actual_directory_absent': absent}

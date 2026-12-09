"""Scoped independent harness checks. No production fresh inputs or service calls."""
import ast
import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'tests'))
import closure_artifacts as a
import closure_audit as audit
import closure_successor as successor
from test_successor_harness import SuccessorContractTests
from test_successor_inputs import SuccessorInputTests


def write(path, value):
    with path.open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


checks = []


def rejected(label, fn, allowed=(AssertionError, ValueError, OSError)):
    try:
        fn()
    except allowed as error:
        checks.append({'case': label, 'passed': True, 'observed': 'rejected',
                       'error': type(error).__name__, 'message': str(error)})
    else:
        checks.append({'case': label, 'passed': False, 'observed': 'accepted'})


held = a.load(ROOT/'reports/harness-hold-01.json')
owned = {r['path']: r['sha256'] for r in held['source_manifest']}
assert all(a.sha(ROOT/name) == digest for name, digest in owned.items())
contract = successor.verify_generation_contract(ROOT)
assert successor.active_generation(ROOT) is successor
assert successor.FIXED_PARENT_COUNT is None and successor.FIXED_PARENT_SHA256 is None
rejected('actual_root_pending_parent_anchor_rejects_before_open', lambda: successor.verify_generation_parent(ROOT))

production_markers = ['closure-code-seal.json', 'closure-holdout-first-open.json',
    'closure-input-build.json', 'closure-input-seal.json', 'closure-holdout-attempt.json',
    'closure-holdout-audit-attempt.json']
before = {name: (ROOT/'reports'/name).exists() for name in production_markers}
assert not any(before.values())
original_td = tempfile.TemporaryDirectory
temp_parent = OUT/'synthetic-temp'
temp_parent.mkdir(exist_ok=True)
created = []


def isolated_temp(*args, **kwargs):
    kwargs['dir'] = str(temp_parent)
    area = original_td(*args, **kwargs)
    assert Path(area.name).resolve().is_relative_to(temp_parent.resolve())
    created.append(Path(area.name).resolve())
    return area


# Existing setup creates only fabricated parent/code/report fixtures. Neither
# setup reads production holdout source text nor instantiates a search service.
with mock.patch('tempfile.TemporaryDirectory', side_effect=isolated_temp):
    fixture = SuccessorContractTests(methodName='runTest')
    fixture.setUp()
    try:
        control = fixture.validate()
        assert set(control['development']) == set(successor.DEVELOPMENT_DATASETS)
        checks.append({'case': 'synthetic_four_development_control', 'passed': True, 'observed': 'accepted',
                       'search_baseline_ids': control['parent1901_search_tests'],
                       'service_baseline_ids': control['parent1901_service_tests']})
        for dataset in successor.DEVELOPMENT_DATASETS:
            path = fixture.root/dataset/'annotations'/'unexpected-after-approval.json'
            assert path.resolve().is_relative_to(temp_parent.resolve())
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('{"synthetic":"unregistered"}\n', encoding='utf-8')
            rejected('additional_approved_input_'+dataset, fixture.validate)
            path.unlink()
        # Independent-reviewer identity is mandatory, not only a true flag.
        quality = fixture.paths['quality']
        saved = quality.read_bytes()
        changed = a.load(quality)
        changed['reviewer'] = a.load(fixture.paths['spec'])['reviewer']
        quality.write_text(json.dumps(changed), encoding='utf-8')
        rejected('same_spec_quality_reviewer_identity', fixture.validate)
        quality.write_bytes(saved)
    finally:
        assert all(p.is_relative_to(temp_parent.resolve()) for p in created)
        fixture.doCleanups()

    inputs = SuccessorInputTests(methodName='runTest')
    inputs.setUp()
    try:
        original = inputs.inputs()
        assert inputs.validator.validate_inputs(*original, generation=4)['counts']['tasks'] == 72
        checks.append({'case': 'synthetic_generation4_validator_control', 'passed': True, 'observed': 'accepted'})
        for target, hint in [('body','ｂｅ００２의'), ('metadata','ＢＦ０７２를'), ('query','ａｅ６의'),
                             ('body','ＢＧ６의'), ('query','ｅｈ９９９의')]:
            source, metadata, tasks, catalog, focus = copy.deepcopy(original)
            if target == 'body':
                source['documents'][0]['text'] += ' '+hint+' 가상 참고'
            elif target == 'metadata':
                metadata[0]['recorded_ai_response']['title'] += ' '+hint
            else:
                tasks[0]['query'] += ' '+hint
            rejected('nfkc_cross_identity_'+target+'_'+hint,
                     lambda vals=(source,metadata,tasks,catalog,focus): inputs.validator.validate_inputs(*vals,generation=4))
        source, metadata, tasks, catalog, focus = copy.deepcopy(original)
        tasks[0]['query'] = '\u1106\u116e\u11ab\u1109\u1165'  # NFKC -> 문서, excluded index term.
        rejected('decomposed_hangul_document_only_query',
                 lambda: inputs.validator.validate_inputs(source,metadata,tasks,catalog,focus,generation=4))
        source, metadata, tasks, catalog, focus = copy.deepcopy(original)
        source['documents'][0]['text'] += ' 가상 모델 ROADBE001X의 기록이다.'
        assert inputs.validator.validate_inputs(source,metadata,tasks,catalog,focus,generation=4)['counts']['tasks'] == 72
        checks.append({'case':'ordinary_longer_ascii_word_control','passed':True,'observed':'accepted'})
    finally:
        assert all(p.is_relative_to(temp_parent.resolve()) for p in created)
        inputs.doCleanups()

with original_td(dir=temp_parent) as area:
    fake = Path(area).resolve()
    assert fake.is_relative_to(temp_parent.resolve())
    (fake/'reports').mkdir()
    (fake/'reports/closure-code-seal.json').write_text('{}',encoding='utf-8')
    with mock.patch.object(audit, 'digest', side_effect=OSError('Synthetic hash read failure')):
        rejected('audit_claim_hash_failure_consumed', lambda: audit.claim_actual_holdout_audit(
            fake, fake/'reports/holdout-01', fake/'reports/audit-01.json',
            semantic_review=None, tests=fake/'tests.json',service_tests=fake/'service.json',preservation=True))
    marker = a.load(fake/'reports/closure-holdout-audit-attempt.json')
    assert marker['binding_failure']['message'] == 'Synthetic hash read failure'
    rejected('audit_retry_after_hash_failure_new_output', lambda: audit.claim_actual_holdout_audit(
        fake, fake/'reports/holdout-01', fake/'reports/audit-retry.json',
        semantic_review=None, tests=fake/'tests.json',service_tests=fake/'service.json',preservation=True),
        allowed=(FileExistsError,))

reports = []
for ref in held['tests']:
    path = ROOT/ref['path']
    assert a.sha(path) == ref['sha256']
    result = a.load(path)
    assert result['success'] is True and result['executed'] == result['passed'] == len(result['successful_tests'])
    assert not result['errors'] and not result['failures'] and not result['skipped']
    reports.append({'path':ref['path'],'sha256':ref['sha256'],'passed':result['passed']})
new_ids = set(held['owned_new_test_ids'])
assert len(new_ids)==23 and new_ids <= set(a.load(ROOT/held['tests'][-1]['path'])['successful_tests'])
assert sum(r['passed'] for r in reports[:4]) == 142
parent_code_seal = ROOT.parent/'2026-11-19-01/reports/closure-code-seal.json'
parent_inventory = {r['path']:r for r in a.load(parent_code_seal)['files']}
inherited_tests = {name:r for name,r in parent_inventory.items()
    if name.endswith('.py') and (name.startswith('tests/') or name.startswith('service/tests/'))}
assert len(inherited_tests)==60
assert all(a.sha(ROOT/name)==r['sha256'] for name,r in inherited_tests.items())
assert a.sha(ROOT/'closure_generation.py')==parent_inventory['closure_generation.py']['sha256']
assert all(a.sha(ROOT/name)==digest for name,digest in owned.items())
assert {name:(ROOT/'reports'/name).exists() for name in production_markers}==before
assert not (ROOT/'holdout/bundle').exists()

report = {'scope':'Independent harness preflight; no service source inspection, production fresh contents, real seals/build/trial/audit, or full suite rerun.',
    'checks':checks,'all_targeted_checks_passed':all(r['passed'] for r in checks),
    'held_harness_source_hashes':owned,'changed_source_hashes':[],
    'frozen_contract':contract,'frozen_contract_sha256':a.sha(ROOT/successor.CONTRACT_PATH),
    'existing_test_proof':reports,'existing_legacy_harness_tests':142,'existing_owned_successor_tests':23,
    'inherited_test_sources_verified':60,'legacy_generation_source_unchanged':True,
    'parent_anchor_pending':True,'production_markers_unchanged':True,
    'production_search_build_seal_audit_calls':0,
    'temporary_fixture_roots_checked_within':str(temp_parent)}
write(OUT/'probe-result.json',report)
print(json.dumps({'targeted_checks':len(checks),'passed':sum(r['passed'] for r in checks),
    'failed':[r for r in checks if not r['passed']],'held_sources':len(owned),'inherited_tests':60,
    'parent_anchor_pending':True,'production_calls':0},ensure_ascii=False))

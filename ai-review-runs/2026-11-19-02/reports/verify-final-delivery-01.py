"""Verify saved evidence and documentation without another trial or audit."""
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, rows, sha, verify, write
from closure_successor import validate_generation_seal, validate_generation_inputs


def main():
    audit_path = ROOT / 'reports/holdout-audit-01.json'
    audit = load(audit_path)
    code = load(ROOT / 'reports/closure-code-seal.json')
    inputs = load(ROOT / 'reports/closure-input-seal.json')
    final = load(ROOT / 'reports/outcome-finalization-01.json')
    refs = code['references']
    tests = load(ROOT / refs['tests']['path'])
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    old = (ROOT / 'reports/main-before.md').read_bytes()
    current = main_path.read_bytes()
    section = (ROOT / 'reports/outcome-section-50.md').read_bytes()
    entry = (ROOT / 'reports/outcome-changelog-entry-50.md').read_bytes()
    readme = (ROOT / 'README.md').read_text(encoding='utf8')
    checks, details = {}, {}

    def actual_result():
        assert final['recorded'] and final['audit_sha256'] == sha(audit_path)
        assert final['acceptance_passed'] == audit['passed']
        assert final['completed_workstreams'] == int(audit['passed'])
        assert audit['dataset'] == 'holdout' and audit['semantic_available']
        assert audit['bindings'] == {n: sha(ROOT/audit['run']/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
        failed = [n for n,g in audit['gates'].items() if not g['passed']]
        assert final['failed_gates'] == failed
        assert bool(audit['passed']) == (not failed)
        if audit['passed']:
            assert audit['numeric_passed'] and audit['semantic_review']['unsupported_evidence_count'] == 0
        values = [audit[n] for n in ('verified_original_artifacts','verified_parent09_artifacts','verified_parent1901_artifacts')]
        assert values == [54894,12625,6923] and sum(values) == final['preserved_files'] == 74442
        return {'acceptance_passed': audit['passed'], 'gates': len(audit['gates']), 'failed_gates': failed, 'preserved_files': 74442,
                'preservation_note': 'Bound to the actual audit; no redundant full traversal.'}

    def source_bindings():
        verify(code['files']); verify(inputs['files'])
        validate_generation_seal(ROOT, code); validate_generation_inputs(ROOT, code, inputs)
        for ref in refs.values(): assert sha(ROOT/ref['path']) == ref['sha256']
        assert tests['success'] and tests['executed'] == tests['passed'] >= 1195
        service = load(ROOT/refs['service_tests']['path'])
        assert service['executed'] == service['passed'] == 61 and service['exit_code'] == 0
        return {'code_files': len(code['files']), 'input_files': len(inputs['files']), 'search_tests': tests['passed'], 'service_tests': 61}

    def ordered_attempts():
        first = load(ROOT/'reports/closure-holdout-first-open.json')
        trial = load(ROOT/'reports/closure-holdout-attempt.json')
        attempt = load(ROOT/'reports/closure-holdout-audit-attempt.json')
        moments = [code['created_utc'], first['opened_utc'], inputs['created_utc'], trial['claimed_utc'], attempt['claimed_utc']]
        parsed = [datetime.fromisoformat(x) for x in moments]
        assert parsed == sorted(parsed)
        assert first['code_seal_sha256'] == trial['code_seal_sha256'] == sha(ROOT/'reports/closure-code-seal.json')
        assert trial['input_seal_sha256'] == sha(ROOT/'reports/closure-input-seal.json')
        assert trial['output'] == attempt['run'] == audit['run']
        assert (ROOT/attempt['output']).resolve() == audit_path
        assert sha(ROOT/audit['actual_audit_attempt']['path']) == audit['actual_audit_attempt']['sha256']
        for ref in attempt['bindings'].values():
            if ref is not None: assert sha(ROOT/ref['path']) == ref['sha256']
        assert final['semantic_sha256'] == attempt['bindings']['semantic_review']['sha256']
        return {'ordered_stages': ['code','first_open','input','trial','actual_audit'], 'timestamps': moments}

    def historical_markdown():
        assert current.count(section) == current.count(entry) == 1
        restored = current.replace(section,b'',1).replace(entry,b'',1)
        start = '## 1.'.encode()
        assert restored[restored.index(start):] == old[old.index(start):]
        assert final['main_before_sha256'] == hashlib.sha256(old).hexdigest()
        assert final['main_after_sha256'] == sha(main_path)
        for key,name in (('readme_sha256','README.md'),('implementation_sha256','IMPLEMENTATION.md'),('development_sha256','DEVELOPMENT.md')):
            assert final[key] == sha(ROOT/name)
        return {'sections_1_to_49_and_prior_history_byte_identical': True}

    def numeric_claims():
        expected = []
        for arm,label in (('body','본문 검색'),('metadata','기존 메타데이터 검색'),('improved','개선 검색의 확인된 결과')):
            m = audit['public_metrics']['arms'][arm]
            expected.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
        expected += [f"{tests['passed']}/{tests['executed']}", '61/61', '74,442']
        for text in (readme,section.decode()): assert all(value in text for value in expected)
        count = int(audit['passed'])
        top = next(line for line in current.decode().splitlines() if line.startswith('> **전체 진행상황:'))
        assert f'{count}/4 완료' in top and f'{count}/4 완료' in readme and '미착수' in top
        missed = [r['task_id'] for r in rows(ROOT/audit['run']/'paired-results.jsonl') if r['answerability']=='answerable' and not r['improved']['hit3']]
        assert final['fresh_misses'] == missed
        for name,ids in final['development_misses'].items():
            assert all(i in readme for i in ids)
        assert all(i in readme for i in missed)
        return {'checked_literals': expected, 'fresh_misses': missed, 'completed_workstreams': count}

    def local_links():
        docs = [(ROOT/name,(ROOT/name).read_text(encoding='utf8')) for name in ('README.md','DEVELOPMENT.md','IMPLEMENTATION.md','PLAN.md','SCOPE.md')]
        docs.append((main_path,section.decode()))
        checked = 0
        for origin,text in docs:
            for value in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
                raw = value.strip().strip('<>')
                if re.match(r'^(?:https?|app|plugin|codex):',raw) or raw.startswith('#'): continue
                target = Path(re.sub(r':\d+$','',unquote(raw.split('#',1)[0])))
                if not target.is_absolute(): target = origin.parent/target
                assert target.exists(), f'{origin}: {value}'
                checked += 1
        return {'checked': checked, 'missing': 0}

    for name, fn in (('actual_saved_result',actual_result),('source_and_approval_bindings',source_bindings),('ordered_attempts',ordered_attempts),('historical_markdown',historical_markdown),('numeric_and_progress_claims',numeric_claims),('local_links',local_links)):
        try:
            details[name] = fn(); checks[name] = True
        except (AssertionError,KeyError,ValueError,TypeError,OSError) as error:
            checks[name] = False; details[name] = f'{type(error).__name__}: {error}'
    result = {'passed': all(checks.values()), 'checks': checks, 'details': details, 'checker_sha256': sha(Path(__file__)),
              'scope': 'Saved records verification only, not another search or acceptance audit.'}
    write(ROOT/'reports/final-delivery-verification-01.json', result)
    print(json.dumps({'passed': result['passed'], 'checks': checks},ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

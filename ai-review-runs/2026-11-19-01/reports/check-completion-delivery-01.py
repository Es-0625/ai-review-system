"""Check saved completion documents; never rerun search or acceptance."""
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, rows, sha, verify, write
from closure_generation import validate_generation_seal, validate_generation_inputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', default='reports/holdout-audit-01.json')
    parser.add_argument('--output', default='reports/completion-delivery-verification-01.json')
    args = parser.parse_args()
    audit_path = (ROOT / args.audit).resolve()
    output = (ROOT / args.output).resolve()
    assert audit_path.is_relative_to(ROOT / 'reports')
    assert output.is_relative_to(ROOT / 'reports') and not output.exists()
    audit = load(audit_path)
    code = load(ROOT / 'reports/closure-code-seal.json')
    inputs = load(ROOT / 'reports/closure-input-seal.json')
    refs = code['references']
    tests = load(ROOT / refs['tests']['path'])
    service = load(ROOT / refs['service_tests']['path'])
    final = load(ROOT / 'reports/completion-finalization-01.json')
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    old = (ROOT / 'reports/main-before.md').read_bytes()
    current = main_path.read_bytes()
    section = (ROOT / 'reports/completion-section-49.md').read_bytes()
    entry = (ROOT / 'reports/completion-changelog-entry-49.md').read_bytes()
    readme = (ROOT / 'README.md').read_text(encoding='utf8')
    checks, details = {}, {}

    def acceptance():
        assert audit['dataset'] == 'holdout' and audit['passed'] is True
        assert audit['numeric_passed'] is True and audit['semantic_available'] is True
        assert all(g['passed'] is True for g in audit['gates'].values())
        assert audit['semantic_review']['unsupported_evidence_count'] == 0
        assert audit['verified_original_artifacts'] == 54894
        assert audit['verified_parent09_artifacts'] == 12625
        assert audit['bindings'] == {name: sha(ROOT / audit['run'] / name)
                                    for name in ('run-input-manifest.json', 'paired-results.jsonl')}
        assert final['passed'] is True and final['audit_sha256'] == sha(audit_path)
        return {'gates': len(audit['gates']), 'audit_sha256': sha(audit_path),
                'preserved_files': 67519,
                'preservation_scope': 'Exact reference to the actual acceptance audit; no redundant full-file traversal.'}

    def seals():
        verify(code['files'])
        verify(inputs['files'])
        validate_generation_seal(ROOT, code)
        validate_generation_inputs(ROOT, code, inputs)
        for name, ref in refs.items():
            assert sha(ROOT / ref['path']) == ref['sha256'], name
        assert tests['executed'] == tests['passed'] and tests['success'] is True
        assert service['executed'] == service['passed'] == 61
        return {'code_files': len(code['files']), 'input_files': len(inputs['files']),
                'references': len(refs), 'search_tests': tests['passed'], 'service_tests': 61}

    def sequence():
        first = load(ROOT / 'reports/closure-holdout-first-open.json')
        trial = load(ROOT / 'reports/closure-holdout-attempt.json')
        attempt = load(ROOT / 'reports/closure-holdout-audit-attempt.json')
        timestamps = [code['created_utc'], first['opened_utc'], inputs['created_utc'],
                      trial['claimed_utc'], attempt['claimed_utc']]
        actual = [datetime.fromisoformat(t) for t in timestamps]
        assert actual == sorted(actual)
        assert first['code_seal_sha256'] == trial['code_seal_sha256'] == sha(ROOT / 'reports/closure-code-seal.json')
        assert trial['input_seal_sha256'] == sha(ROOT / 'reports/closure-input-seal.json')
        assert trial['output'] == attempt['run'] == audit['run']
        assert (ROOT / attempt['output']).resolve() == audit_path
        marker = audit['actual_audit_attempt']
        assert marker['sha256'] == sha(ROOT / marker['path'])
        for ref in attempt['bindings'].values():
            if ref is not None:
                assert ref['sha256'] == sha(ROOT / ref['path'])
        return {'ordered_stages': ['code', 'first_open', 'input', 'trial', 'actual_audit'], 'timestamps': timestamps}

    def history():
        assert current.count(section) == current.count(entry) == 1
        restored = current.replace(section, b'', 1).replace(entry, b'', 1)
        marker = '## 1.'.encode()
        assert restored[restored.index(marker):] == old[old.index(marker):]
        assert final['main_before_sha256'] == hashlib.sha256(old).hexdigest()
        assert final['main_after_sha256'] == sha(main_path)
        assert final['readme_sha256'] == sha(ROOT / 'README.md')
        assert final['implementation_sha256'] == sha(ROOT / 'IMPLEMENTATION.md')
        return {'sections_1_through_48_and_old_history_byte_identical': True}

    def claims():
        expected = []
        for arm, label in (('body', '본문 검색'), ('metadata', '기존 메타데이터 검색'),
                           ('improved', '개선 검색의 확인된 결과')):
            m = audit['public_metrics']['arms'][arm]
            expected.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
        m = audit['candidate_metrics']['arms']['improved']
        expected.append(f"| 개선 검색의 참고 후보 | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 — 답과 구분 |")
        expected += [f"{tests['passed']}/{tests['executed']}", '61/61', '67,519']
        for text in (readme, section.decode('utf8')):
            assert all(value in text for value in expected)
        progress = next(line for line in current.decode().splitlines() if line.startswith('> **전체 진행상황:'))
        assert '1/4 완료' in progress and '미착수' in progress and '1/4 완료' in readme
        missed = [r['task_id'] for r in rows(ROOT / audit['run'] / 'paired-results.jsonl')
                  if r['answerability'] == 'answerable' and not r['improved']['hit3']]
        assert final['fresh_misses'] == missed
        return {'checked_literals': expected, 'fresh_misses': missed}

    def links():
        material = [(ROOT / name, (ROOT / name).read_text(encoding='utf8'))
                    for name in ('README.md', 'DEVELOPMENT.md', 'IMPLEMENTATION.md', 'PLAN.md', 'SCOPE.md')]
        material.append((main_path, section.decode('utf8')))
        checked = []
        for origin, text in material:
            for raw in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
                target = raw.strip().strip('<>')
                if re.match(r'^(?:https?|plugin|app|codex):', target) or target.startswith('#'):
                    continue
                target = re.sub(r':\d+$', '', unquote(target.split('#', 1)[0]))
                path = Path(target)
                if not path.is_absolute():
                    path = origin.parent / path
                assert path.exists(), f'{origin}: {raw}'
                checked.append({'source': str(origin), 'target': raw})
        return {'count': len(checked), 'missing': 0, 'links': checked}

    for name, fn in (('actual_acceptance', acceptance), ('seals_and_approvals', seals),
                     ('execution_order', sequence), ('historical_markdown', history),
                     ('numeric_and_progress_claims', claims), ('local_links', links)):
        try:
            details[name] = fn()
            checks[name] = True
        except (AssertionError, OSError, ValueError, KeyError, TypeError) as error:
            checks[name] = False
            details[name] = f'{type(error).__name__}: {error}'
    result = {'passed': all(checks.values()), 'checks': checks, 'details': details,
              'scope': 'Saved document and binding verification, not a new acceptance attempt.',
              'checker_sha256': sha(Path(__file__)),
              'markdown_sha256': {str(p.relative_to(ROOT.parents[1])): sha(p)
                                  for p in (main_path, ROOT / 'README.md', ROOT / 'DEVELOPMENT.md', ROOT / 'IMPLEMENTATION.md')}}
    write(output, result)
    print(json.dumps({'passed': result['passed'], 'checks': checks}, ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

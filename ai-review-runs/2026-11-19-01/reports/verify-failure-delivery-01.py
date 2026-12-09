"""Verify failed-run documentation without redoing the actual acceptance audit."""
from pathlib import Path
from urllib.parse import unquote
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, sha, verify, write


def main():
    checks, details = {}, {}
    audit_path = ROOT / 'reports/holdout-audit-01.json'
    audit = load(audit_path)
    final = load(ROOT / 'reports/failure-finalization-01.json')
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    old = (ROOT / 'reports/main-before.md').read_bytes()
    current = main_path.read_bytes()
    section = (ROOT / 'reports/failure-section-49.md').read_bytes()
    entry = (ROOT / 'reports/failure-changelog-entry-49.md').read_bytes()

    def actual_failure():
        assert audit['passed'] is False and audit['semantic_available'] is True
        assert audit['verified_original_artifacts'] == 54894
        assert audit['verified_parent09_artifacts'] == 12625
        assert audit['bindings'] == {n: sha(ROOT / audit['run'] / n)
                                    for n in ('run-input-manifest.json', 'paired-results.jsonl')}
        assert final['first_workstream_complete'] is False and final['audit_sha256'] == sha(audit_path)
        assert final['main_before_sha256'] == hashlib.sha256(old).hexdigest()
        assert final['main_after_sha256'] == sha(main_path)
        attempt = load(ROOT / 'reports/closure-holdout-audit-attempt.json')
        assert (ROOT / attempt['output']).resolve() == audit_path
        for ref in attempt['bindings'].values():
            if ref is not None:
                assert sha(ROOT / ref['path']) == ref['sha256']
        marker = audit['actual_audit_attempt']
        assert sha(ROOT / marker['path']) == marker['sha256']
        return {'actual_audit_sha256': sha(audit_path), 'acceptance_passed': False,
                'prior_preservation_verified_in_actual_audit': 67519,
                'failed_gates': [k for k, v in audit['gates'].items() if not v['passed']]}

    def sources():
        count = {}
        for name in ('closure-code-seal.json', 'closure-input-seal.json'):
            seal = load(ROOT / 'reports' / name)
            verify(seal['files'])
            count[name] = len(seal['files'])
            for ref in seal.get('references', {}).values():
                assert sha(ROOT / ref['path']) == ref['sha256']
        return count

    def history():
        assert current.count(section) == current.count(entry) == 1
        restored = current.replace(section, b'', 1).replace(entry, b'', 1)
        marker = '## 1.'.encode()
        assert restored[restored.index(marker):] == old[old.index(marker):]
        return {'sections_1_through_48_and_old_history_preserved': True}

    def claims():
        literals = []
        for arm, label in (('body', '본문 검색'), ('metadata', '기존 메타데이터 검색'), ('improved', '개선 검색의 공개 결과')):
            m = audit['public_metrics']['arms'][arm]
            literals.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
        sem = audit['semantic_review']
        literals += [f"부적합 지원은{sem['unsupported_evidence_count']}개", '1,195', '1195/1195', '61/61', '67,519']
        # Thousands formatting is used in history, while the test ratio is literal.
        literals.remove('1,195')
        for text in ((ROOT / 'README.md').read_text(encoding='utf8'), section.decode('utf8')):
            assert all(value in text for value in literals)
        assert '0/4 완료' in current.decode('utf8').splitlines()[2]
        assert '0/4 완료' in (ROOT / 'README.md').read_text(encoding='utf8')
        return {'verified_literals': literals}

    def links():
        material = [(ROOT / name, (ROOT / name).read_text(encoding='utf8'))
                    for name in ('README.md', 'IMPLEMENTATION.md', 'DEVELOPMENT.md')]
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

    for name, fn in (('actual_failure_preserved', actual_failure), ('sealed_sources_and_inputs', sources),
                     ('historical_markdown', history), ('saved_claims', claims), ('local_links', links)):
        try:
            details[name] = fn()
            checks[name] = True
        except (AssertionError, OSError, ValueError, KeyError, TypeError) as error:
            checks[name] = False
            details[name] = f'{type(error).__name__}: {error}'
    result = {'passed': all(checks.values()), 'checks': checks, 'details': details,
              'scope': 'Failure recording and preservation bindings; this is not search acceptance.',
              'checker_sha256': sha(Path(__file__)),
              'markdown_sha256': {str(p.relative_to(ROOT.parents[1])): sha(p)
                                  for p in (main_path, ROOT / 'README.md', ROOT / 'DEVELOPMENT.md', ROOT / 'IMPLEMENTATION.md')}}
    write(ROOT / 'reports/failure-delivery-verification-01.json', result)
    print(json.dumps({'passed': result['passed'], 'checks': checks}, ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

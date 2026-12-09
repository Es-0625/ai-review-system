"""Check the delivered Markdown against saved, independently audited results."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, sha, verify, write


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(ROOT / 'reports') and not output.exists()
    checks = {}
    details = {}

    def check(name, fn):
        try:
            detail = fn()
            checks[name] = True
            details[name] = detail
        except (AssertionError, OSError, ValueError, KeyError, TypeError) as error:
            checks[name] = False
            details[name] = str(error)

    audit = load(args.audit)
    code_seal = load(ROOT / 'reports/closure-code-seal.json')
    refs = code_seal['references']
    selected = {key: ROOT / value['path'] for key, value in refs.items()}
    test_report = load(selected['tests'])
    service_report = load(selected['service_tests'])
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    section = (ROOT / 'reports/final-section-47.md').read_bytes()
    entry = (ROOT / 'reports/final-changelog-entry.md').read_bytes()
    main_bytes = main_path.read_bytes()
    main_text = main_bytes.decode('utf8')
    readme = (ROOT / 'README.md').read_text(encoding='utf8')

    def final_acceptance():
        assert audit['dataset'] == 'holdout' and audit['passed'] is True
        assert audit['numeric_passed'] is True and audit['semantic_available'] is True
        assert all(v['passed'] is True for v in audit['gates'].values())
        assert audit['verified_original_artifacts'] == 37633
        assert audit['bindings'] == {
            name: sha(ROOT / audit['run'] / name)
            for name in ('run-input-manifest.json', 'paired-results.jsonl')}
        return {'gates': len(audit['gates']), 'audit_sha256': sha(args.audit),
                'original_files': audit['verified_original_artifacts']}

    def seals_and_approvals():
        verify(code_seal['files'])
        verify(load(ROOT / 'reports/closure-input-seal.json')['files'])
        for key, ref in refs.items():
            assert sha(selected[key]) == ref['sha256'], key
        assert load(selected['spec'])['passed'] is True
        assert load(selected['quality'])['passed'] is True
        assert test_report['success'] is True and service_report['passed'] == 61
        return {'code_files': len(code_seal['files']), 'reference_files': len(refs),
                'search_tests': test_report['passed'], 'service_tests': service_report['passed']}

    def historical_markdown():
        old = (ROOT / 'reports/main-before.md').read_bytes()
        marker = '## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
        assert main_bytes.count(section) == 1 and main_bytes.count(entry) == 1
        restored = main_bytes.replace(section, b'', 1).replace(entry, b'', 1)
        assert restored[restored.index(marker):] == old[old.index(marker):]
        return {'sections_1_through_46_and_old_changelog_byte_identical': True,
                'original_body_sha256': hashlib.sha256(old[old.index(marker):]).hexdigest()}

    def unchanged_old_tests():
        original = ROOT.parent / '2026-11-18-07'
        paths = sorted((original / 'tests').glob('*.py')) + sorted((original / 'service/tests').rglob('*.py'))
        assert len(paths) == 50, len(paths)
        for old in paths:
            current = ROOT / old.relative_to(original)
            assert old.read_bytes() == current.read_bytes(), str(current)
        return {'files': len(paths), 'byte_identical': True}

    def numbers_and_completion():
        expected = []
        labels = [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색의 확인된 결과')]
        for arm, label in labels:
            row = audit['public_metrics']['arms'][arm]
            expected.append(f"| {label} | {row['hit1_correct']}/60 | {row['hit3_correct']}/60 | {row['false_positive']}/12 |")
        row = audit['candidate_metrics']['arms']['improved']
        expected.append(f"| 개선 검색의 참고 후보 | {row['hit1_correct']}/60 | {row['hit3_correct']}/60 | {row['false_positive']}/12 — 답으로 표시하지 않음 |")
        expected.extend([f"{test_report['passed']:,}/{test_report['passed']:,}", '61/61', '37,633'])
        section_text = section.decode('utf8')
        for needle in expected:
            assert needle in readme, 'README missing/mismatched: ' + needle
            assert needle in section_text, 'Section47 missing/mismatched: ' + needle
        main_progress = main_text.replace('\r\n', '\n').split('\n\n', 2)[1]
        assert '1/4 완료' in readme and '1/4 완료' in main_progress
        assert '미착수' in main_progress
        return {'checked_literal_claims_in_each_final_report': len(expected),
                'completion': '1/4, local prototype only', 'claims': expected}

    def local_links():
        material = [
            (ROOT / 'README.md', readme),
            (ROOT / 'DEVELOPMENT.md', (ROOT / 'DEVELOPMENT.md').read_text(encoding='utf8')),
            (ROOT / 'IMPLEMENTATION.md', (ROOT / 'IMPLEMENTATION.md').read_text(encoding='utf8')),
            (main_path, section.decode('utf8')),
        ]
        checked = []
        for origin, text in material:
            for raw in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
                raw = raw.strip().strip('<>')
                if re.match(r'^(?:https?|plugin|app|codex):', raw) or raw.startswith('#'):
                    continue
                target = unquote(raw.split('#', 1)[0])
                target = re.sub(r':\d+$', '', target)
                path = Path(target)
                if not path.is_absolute():
                    path = origin.parent / path
                assert path.exists(), str(origin) + ': ' + raw
                checked.append({'source': str(origin), 'target': raw})
        return {'count': len(checked), 'missing': 0, 'links': checked}

    for name, fn in (
        ('final_acceptance', final_acceptance), ('seals_and_approvals', seals_and_approvals),
        ('historical_markdown', historical_markdown), ('unchanged_old_tests', unchanged_old_tests),
        ('numbers_and_completion', numbers_and_completion), ('local_links', local_links),
    ):
        check(name, fn)
    result = {'passed': all(checks.values()), 'checks': checks, 'details': details,
              'checker_sha256': sha(Path(__file__)),
              'markdown_sha256': {str(p.relative_to(ROOT.parents[1])): sha(p)
                                  for p in (main_path, ROOT/'README.md', ROOT/'DEVELOPMENT.md', ROOT/'IMPLEMENTATION.md')}}
    write(output, result)
    print(json.dumps({'passed': result['passed'], 'checks': checks}, ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

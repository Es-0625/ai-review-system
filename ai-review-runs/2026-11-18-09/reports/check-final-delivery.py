"""Verify final Markdown claims against the saved acceptance and preserved bytes."""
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
from closure_continuation import validate_continuation_seal, verify_input_chain, verify_prior_ledger


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--audit', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    output = args.output.resolve()
    assert output.is_relative_to(ROOT/'reports') and not output.exists()
    audit = load(args.audit)
    code = load(ROOT/'reports/closure-code-seal.json')
    inputs = load(ROOT/'reports/closure-input-seal.json')
    refs = code['references']
    tests = load(ROOT/refs['tests']['path'])
    service = load(ROOT/refs['service_tests']['path'])
    main_path = ROOT.parents[1]/'ai-review-system-design.md'
    section = (ROOT/'reports/final-section-48.md').read_bytes()
    entry = (ROOT/'reports/final-changelog-entry-48.md').read_bytes()
    current = main_path.read_bytes()
    readme = (ROOT/'README.md').read_text(encoding='utf8')
    checks, details = {}, {}

    def acceptance():
        assert audit['dataset'] == 'holdout' and audit['passed'] is True
        assert audit['numeric_passed'] is True and audit['semantic_available'] is True
        assert all(v['passed'] is True for v in audit['gates'].values())
        assert audit['verified_original_artifacts'] == 54894
        assert audit['bindings'] == {n:sha(ROOT/audit['run']/n)
                                    for n in ('run-input-manifest.json','paired-results.jsonl')}
        assert audit['semantic_review']['unsupported_evidence_count'] == 0
        return {'gates':len(audit['gates']), 'audit_sha256':sha(args.audit),
                'prior_files':audit['verified_original_artifacts']}

    def seals():
        verify(code['files']); verify(inputs['files'])
        validate_continuation_seal(ROOT, code)
        verify_input_chain(ROOT, code, inputs)
        for name, ref in refs.items():
            assert sha(ROOT/ref['path']) == ref['sha256'], name
        assert tests['success'] is True and service['passed'] == 61
        return {'code_files':len(code['files']), 'input_files':len(inputs['files']),
                'references':len(refs), 'search_tests':tests['passed'], 'service_tests':61}

    def historical_markdown():
        old = (ROOT/'reports/main-before.md').read_bytes()
        marker = '## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
        assert current.count(section) == current.count(entry) == 1
        restored = current.replace(section,b'',1).replace(entry,b'',1)
        assert restored[restored.index(marker):] == old[old.index(marker):]
        return {'sections_1_through_47_and_old_changelog_byte_identical':True,
                'original_body_sha256':hashlib.sha256(old[old.index(marker):]).hexdigest()}

    def old_tests():
        ledger = verify_prior_ledger(ROOT)
        prefix = 'ai-review-runs/2026-11-18-08/'
        selected = [r for r in ledger if r['path'].startswith(prefix)
                    and (r['path'][len(prefix):].startswith('tests/')
                         or r['path'][len(prefix):].startswith('service/tests/'))
                    and r['path'].endswith('.py')]
        assert selected
        for r in selected:
            assert sha(ROOT/r['path'][len(prefix):]) == r['sha256'],r['path']
        return {'inherited_test_files':len(selected),'byte_identical':True}

    def claims():
        expected=[]
        for arm,label in [('body','본문'),('metadata','기존 메타데이터'),('improved','개선 검색의 확인된 결과')]:
            r=audit['public_metrics']['arms'][arm]
            expected.append(f"| {label} | {r['hit1_correct']}/60 | {r['hit3_correct']}/60 | {r['false_positive']}/12 |")
        r=audit['candidate_metrics']['arms']['improved']
        expected.append(f"| 개선 검색의 참고 후보 | {r['hit1_correct']}/60 | {r['hit3_correct']}/60 | {r['false_positive']}/12 — 답으로 표시하지 않음 |")
        expected += [f"{tests['passed']:,}/{tests['passed']:,}",'61/61','54,894']
        for text in (readme,section.decode('utf8')):
            for value in expected:assert value in text,value
        progress=current.decode('utf8').replace('\r\n','\n').split('\n\n',2)[1]
        assert '1/4 완료' in progress and '미착수' in progress and '1/4 완료' in readme
        return {'literal_claims_checked_in_each_final_report':expected}

    def links():
        material=[(ROOT/n,(ROOT/n).read_text(encoding='utf8'))
                  for n in ('README.md','DEVELOPMENT.md','IMPLEMENTATION.md','PLAN.md','SCOPE.md')]
        material.append((main_path,section.decode('utf8')))
        checked=[]
        for origin,text in material:
            for raw in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
                target=raw.strip().strip('<>')
                if re.match(r'^(?:https?|plugin|app|codex):',target) or target.startswith('#'):continue
                target=re.sub(r':\d+$','',unquote(target.split('#',1)[0]))
                path=Path(target)
                if not path.is_absolute():path=origin.parent/path
                assert path.exists(),f'{origin}: {raw}'
                checked.append({'source':str(origin),'target':raw})
        return {'count':len(checked),'missing':0,'links':checked}

    for name,fn in [('acceptance',acceptance),('seals_and_approvals',seals),
                    ('historical_markdown',historical_markdown),('old_tests',old_tests),
                    ('numeric_and_progress_claims',claims),('local_links',links)]:
        try:
            details[name]=fn();checks[name]=True
        except (AssertionError,OSError,ValueError,KeyError,TypeError) as error:
            checks[name]=False;details[name]=str(error)
    result={'passed':all(checks.values()),'checks':checks,'details':details,
            'checker_sha256':sha(Path(__file__)),
            'markdown_sha256':{str(f.relative_to(ROOT.parents[1])):sha(f)
                              for f in [main_path,ROOT/'README.md',ROOT/'DEVELOPMENT.md',ROOT/'IMPLEMENTATION.md']}}
    write(output,result)
    print(json.dumps({'passed':result['passed'],'checks':checks},ensure_ascii=False))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

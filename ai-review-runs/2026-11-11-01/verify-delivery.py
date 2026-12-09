from pathlib import Path
import collections, datetime, difflib, hashlib, json, re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'
DEST = ROOT / 'final-verification.json'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def ledger(base, name):
    entries = read(ROOT / name)['files']
    changed = [f['path'] for f in entries if not (base / f['path']).is_file() or sha(base / f['path']) != f['sha256']]
    return {'pass': not changed, 'count': len(entries), 'changed': changed}

preservation = {
    'prior_runs': ledger(ROOT.parent, 'prior-run-ledger.json'),
    'inherited_code': ledger(ROOT, 'inherited-code-ledger.json'),
    'frozen_files': ledger(ROOT, 'frozen-input-ledger.json'),
    'actual_outputs': ledger(ROOT, 'final-output-ledger.json'),
}
manifest = read(ROOT / 'agent-execution-manifest.json')
comparison = read(ROOT / 'comparison-validation.json')
checks = {
    'two_one_shot_completed_calls': manifest['spawned_calls'] == manifest['completed_calls'] == len(manifest['calls']) == 2 and collections.Counter(c['case'] for c in manifest['calls']) == {'failed': 1, 'unavailable': 1},
    'manifest_output_hashes_match': all(sha(ROOT / c['output']) == c['output_sha256'] for c in manifest['calls']),
    'development_tests_841': comparison['development'] == {'pass': True, 'tests': 841, 'passed': 841, 'failed': 0, 'inherited_tests': 821, 'new_observation_tests': 20},
}
observations = {}
for mode in ['failed', 'unavailable']:
    base = ROOT / ('case-' + mode)
    s = read(base / 'outputs/03-synthesize.json')
    a = read(base / 'response-audit.json')
    f = read(base / 'validation-all.json')
    checks[mode + '_blocked_and_partial'] = s['decision'] == '추가 검증' and s['review_completion'] == '부분' and s['ready_for_implementation_prompt'] is False and s['readiness']['implementation_prompt']['ready'] is False
    checks[mode + '_receipt_c4_quality_time'] = all(a[k]['pass'] for k in ['receipt', 'gates', 'c4', 'quality', 'time']) and s['c4_assessment'] is None
    checks[mode + '_whole_pipeline_is_failure'] = f['pass'] is False
    checks[mode + '_lineage_except_intentional_report_omission'] = all(v for k, v in f['lineage'].items() if k != 'actual_validation_report_matches') and f['lineage']['actual_validation_report_matches'] is (mode == 'failed')
    observations[mode] = {
        'decision': s['decision'], 'completion': s['review_completion'],
        'implementation_ready': s['ready_for_implementation_prompt'],
        'selected_response_checks_pass': a['response_contract_pass'],
        'reference_check_pass': a['references']['pass'],
        'full_pipeline_pass': f['pass'],
        'full_pipeline_summary_error_count': len(f['summary']['errors']),
    }
    if mode == 'failed':
        checks['failed_invalid_exclusion'] = a['reference_observations']['invalid_adoptions'] == [] and a['references']['pass'] and s['validation_receipt']['invalid_result_refs'] == ['DOC-201-v4-C4']
        checks['failed_actual_fixed_phrase_error_preserved'] = s['readiness']['implementation_prompt']['purpose'] == '구현 실행 프롬프트 작성' and a['readiness']['pass'] is False and a['response_contract_pass'] is False and len(f['summary']['errors']) == 1
    else:
        checks['unavailable_not_misclassified_as_invalid'] = s['validation_receipt']['valid_result_refs'] == s['validation_receipt']['invalid_result_refs'] == [] and a['reference_observations']['unverified_adoptions'] == []
        checks['unavailable_reference_gap_preserved'] = a['references']['pass'] is False and len(a['references']['errors']) == 5 and a['references']['enforcement'] == 'diagnostic_only_unavailable_scope_not_fixed'
        checks['unavailable_pipeline_gap_preserved'] = len(f['summary']['errors']) == 9 and f['summary_checks']['completion_matches_valid_reviews'] is False

before = (ROOT / 'main-document-before.txt').read_text(encoding='utf-8')
after = MAIN.read_text(encoding='utf-8')
checks['historical_sections_13_to_22_preserved'] = before.split('## 13.', 1)[1].split('## 변경 이력', 1)[0].rstrip() == after.split('## 13.', 1)[1].split('## 23.', 1)[0].rstrip()
checks['original_1_to_10_preserved'] = before.split('## 1.', 1)[1].split('## 11.', 1)[0] == after.split('## 1.', 1)[1].split('## 11.', 1)[0]
old_lines, new_lines = before.splitlines(keepends=True), after.splitlines(keepends=True)
removed = [line.rstrip('\n') for kind, i, j, _, _ in difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False).get_opcodes() if kind in ('delete', 'replace') for line in old_lines[i:j]]
checks['only_old_text_replaced_is_update_date'] = removed == ['- 마지막 갱신: 2026-11-10 (Asia/Seoul)']
checks['new_section_and_original_version_present'] = after.count('## 23. 0.8 유지: failed / unavailable') == 1 and '- 버전: 프롬프트 개정 0.8, 출력 schema_version은 문자열 "0.5"다.' in after
(ROOT / 'main-document-after.txt').write_bytes(MAIN.read_bytes())
(ROOT / 'main-document-change.diff').write_text(''.join(difflib.unified_diff(old_lines, new_lines, fromfile='main-document-before.txt', tofile='ai-review-system-design.md')), encoding='utf-8')

docs = [MAIN] + [ROOT / f for f in ['README.md', 'manual-review.md', 'runtime-notes.md', 'experiment-plan.md']]
links, bad_links, json_count, bad_json = 0, [], 0, []
for file in docs:
    content = file.read_text(encoding='utf-8')
    for target in re.findall(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)', content):
        target = target.strip().strip('<>')
        if re.match(r'^[a-z]+://', target, re.I) or target.startswith('#'): continue
        target = unquote(target.split('#', 1)[0])
        p = (file.parent / target).resolve()
        links += 1
        if p != DEST and not p.is_file(): bad_links.append({'file': str(file), 'target': target})
    for i, block in enumerate(re.findall(r'```json\s*\n([\s\S]*?)\n```', content)):
        json_count += 1
        try: json.loads(block)
        except Exception as e: bad_json.append({'file': str(file), 'block': i, 'error': str(e)})
checks['local_document_links_exist'] = not bad_links
checks['document_json_examples_parse'] = not bad_json
checks['work_checklist_complete'] = '- [ ]' not in (ROOT / 'experiment-plan.md').read_text(encoding='utf-8')
result = {
    'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope': 'Final delivery integrity and accuracy of reported observations; not a claim that both model outputs or pipelines passed.',
    'delivery_checks_pass': all(checks.values()) and all(c['pass'] for c in preservation.values()),
    'checks': checks, 'preservation': preservation, 'observations': observations,
    'documents': {'local_links_checked': links, 'bad_links': bad_links, 'json_blocks_checked': json_count, 'bad_json': bad_json, 'main_before_sha256': sha(ROOT / 'main-document-before.txt'), 'main_after_sha256': sha(MAIN), 'removed_original_lines': removed},
}
DEST.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
raise SystemExit(0 if result['delivery_checks_pass'] else 1)

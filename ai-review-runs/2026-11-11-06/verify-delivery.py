from pathlib import Path
import datetime
import difflib
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parent
B = ROOT / 'bundle'
OLD = ROOT.parent / '2026-11-11-05'
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

checks = {}
prior = read(ROOT / 'prior-run-ledger.json')['files']
changed = [x['path'] for x in prior if not (ROOT.parent / x['path']).is_file() or sha(ROOT.parent / x['path']) != x['sha256']]
checks['prior_2539_files_unchanged'] = len(prior) == 2539 and not changed
manifest = read(B / 'BUNDLE-MANIFEST.json')
actual = {p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name != 'BUNDLE-MANIFEST.json'}
checks['sealed_bundle_179_files_unchanged'] = len(manifest['files']) == 179 and actual == {x['path'] for x in manifest['files']} and all(sha(B / x['path']) == x['sha256'] and (B / x['path']).stat().st_size == x['bytes'] for x in manifest['files'])
archive_meta = read(ROOT / 'archive-manifest.json')
checks['sealed_archive_hash_matches'] = sha(ROOT / archive_meta['archive']) == archive_meta['sha256'] and sha(B / 'BUNDLE-MANIFEST.json') == archive_meta['manifest_sha256']
with zipfile.ZipFile(ROOT / archive_meta['archive']) as archive:
    members = {n for n in archive.namelist() if not n.endswith('/')}
    checks['archive_exact_180_file_contents'] = len(members) == 180 and members == {'p1r-handoff/' + x for x in actual | {'BUNDLE-MANIFEST.json'}} and all(archive.read(n) == (B / n.removeprefix('p1r-handoff/')).read_bytes() for n in members)

previous = read(OLD / 'case-c/case-packet.json')
current = read(B / 'case-c/case-packet.json')
before_e = {x['id']: x for x in previous['evidence']}
after_e = {x['id']: x for x in current['evidence']}
checks['case_v4_without_new_model_judgment'] = current['context_version'] == 4 and read(B / 'handoff-provenance.json')['new_model_runs'] == read(B / 'handoff-provenance.json')['new_service_runs'] == 0
checks['acceptance_and_numeric_evidence_preserved'] = all(before_e[k] == after_e[k] for k in ['E0', 'E1', 'E2-A', 'E3', 'E4', 'E6'])
checks['s12_bytes_and_contract_preserved'] = sha(B / 'assets/s12-sequence.json') == sha(OLD / 'assets/s12-sequence.json') and read(B / 'implementation-spec.json')['s12_completion_contract'] == read(OLD / 'implementation-spec.json')['s12_completion_contract']
asset_changes = [x['path'] for x in read(OLD / 'assets/manifest.json')['files'] if sha(B / x['path']) != x['sha256']]
checks['only_expected_existing_asset_changed'] = asset_changes == ['assets/access_recovery_scenarios.json']
checks['case_diff_count_recorded'] = len(read(ROOT / 'case-provenance.json')['changes']) == 126
refs = list((B / 'reference-review').glob('*.json'))
checks['ten_historical_json_copies_unchanged'] = len(refs) == 10 and all(sha(p) == sha(OLD / 'case-c' / (p.name if p.name in ['review-validation.json', 'validation-all.json'] else 'outputs/' + p.name)) for p in refs)
checks['all_generated_json_md_pairs_match'] = all(json.loads(re.findall(r'```json\s*\n([\s\S]*?)\n```', (B / (name + '.md')).read_text(encoding='utf-8'))[0]) == read(B / (name + '.json')) for name in ['implementation-spec', 'runtime-contract', 'cancellation-retention-policy'])

repro = read(ROOT / 'reports/independent-reproduction.json')
normal = read(ROOT / 'reports/relocated-normal.json')
checks['reproduction_matches_current_archive'] = repro['pass'] and repro['archive_sha256'] == archive_meta['sha256'] and repro['stage_counts'] == {'assets': 17, 'contracts': 29, 's12': 32}
checks['normal_relocated_checks_pass'] = normal['pass'] and all(x['pass'] for x in normal['stages'].values())
checks['fresh_offline_environment_recorded'] = repro['system_site_packages_disabled'] and repro['environment']['Pillow_present'] is False and repro['environment']['isolated'] == 1 and repro['environment']['pymupdf'] == '1.28.2' and any(x['name'] == 'offline-install' and x['exit_code'] == 0 and '--no-index' in x['argv'] and '--require-hashes' in x['argv'] for x in repro['commands'])
checks['external_project_read_denied'] = repro['external_project_read_denied'] and len(normal['read_audit']['denied_paths']) == 1
checks['three_deliberate_package_defects_rejected'] = all(repro['cases'][k]['matched'] and repro['cases'][k]['observed_pass'] is False and repro['cases'][k]['exit_code'] == 1 for k in ['relocated-tampered-file', 'relocated-missing-file', 'relocated-unsafe-manifest'])
checks['negative_copy_restored_original_bundle_unchanged'] = repro['relocated_copy_restored'] and repro['original_bundle_unchanged']
test_text = (ROOT / 'reports/handoff-tests-final.txt').read_text(encoding='utf-8')
checks['nineteen_regression_tests_passed'] = re.search(r'Ran 19 tests', test_text) is not None and test_text.strip().endswith('OK')
checks['baseline_and_negative_red_records_preserved'] = 'FAILED (failures=5)' in (ROOT / 'reports/baseline-failures.txt').read_text(encoding='utf-8') and 'FAILED (failures=13)' in (ROOT / 'reports/contract-validator-red-linked.txt').read_text(encoding='utf-8')
checks['no_service_output_created'] = not (ROOT / 'p1r-service').exists() and not list(B.rglob('doc_service'))
smoke = [json.loads(x) for x in (B / 'smoke-requests.jsonl').read_text(encoding='utf-8').splitlines()]
checks['smoke_nine_requests_complete'] = len(smoke) == 9 and all(set(x) == {'request_id', 'token', 'op', 'args'} for x in smoke)

before = (ROOT / 'main-document-before.txt').read_text(encoding='utf-8-sig')
after = MAIN.read_text(encoding='utf-8-sig')
checks['historical_sections_1_to_10_preserved'] = before.split('## 1. ', 1)[1].split('## 11.', 1)[0] == after.split('## 1. ', 1)[1].split('## 11.', 1)[0]
checks['historical_protocol_preserved'] = before.split('### 13.1.', 1)[1].split('## 14.', 1)[0] == after.split('### 13.1.', 1)[1].split('## 14.', 1)[0]
checks['historical_results_14_to_27_preserved'] = before.split('## 14.', 1)[1].split('## 변경 이력', 1)[0].strip() == after.split('## 14.', 1)[1].split('## 28.', 1)[0].strip()
checks['section_28_once'] = after.count('## 28. 사례 C v4: 요청·취소 정책·독립 자료 보완과 최종 구현 프롬프트') == 1
checks['section_fragment_inserted_verbatim'] = (ROOT / 'section-28.md').read_text(encoding='utf-8').strip() in after
removed = [x[1:] for x in difflib.unified_diff(before.splitlines(), after.splitlines()) if x.startswith('-') and not x.startswith('---')]
checks['only_three_current_metadata_lines_replaced'] = len(removed) == 3 and all(x.startswith(('- 최신 확인:', '- 상태: 0.9의', '- 13.2·13.5·13.7·13.8의 JSON은')) for x in removed)
checks['plan_finished'] = '- [ ]' not in (ROOT / 'design-and-plan.md').read_text(encoding='utf-8')
links, blocks, bad_links, bad_json = 0, 0, [], []
paths = [MAIN, ROOT / 'README.md', ROOT / 'manual-review.md', ROOT / 'design-and-plan.md', ROOT / 'section-28.md'] + list(B.rglob('*.md'))
for path in paths:
    text = path.read_text(encoding='utf-8')
    for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
        link = link.split('#')[0].strip('<>')
        if not link or link.startswith(('http://', 'https://', 'mailto:')):
            continue
        links += 1
        # The assembly fragment is inserted verbatim into MAIN; its authored links use MAIN's base.
        link_base = MAIN.parent if path == ROOT / 'section-28.md' else path.parent
        dest = (link_base / link).resolve()
        if not dest.exists() and dest != ROOT / 'final-verification.json':
            bad_links.append({'source': str(path), 'target': link})
    for block in re.findall(r'```json\s*\n([\s\S]*?)\n```', text):
        blocks += 1
        try:
            json.loads(block)
        except ValueError as error:
            bad_json.append({'source': str(path), 'error': str(error)})
checks['document_links_resolve'] = not bad_links
checks['document_json_blocks_parse'] = not bad_json
result = {'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'pass': all(checks.values()), 'scope': 'Preservation, final artifact integrity, observed verification and documentation. No new model readiness judgment or service behavior validation.', 'checks': checks, 'failed_checks': [k for k, v in checks.items() if not v], 'prior_files': len(prior), 'changed_prior_files': changed, 'bundle_files': len(manifest['files']), 'archive_files': len(members), 'documents': {'links_checked': links, 'json_blocks_checked': blocks, 'bad_links': bad_links, 'bad_json': bad_json, 'removed_metadata_lines': removed}, 'main_before_sha256': sha(ROOT / 'main-document-before.txt'), 'main_after_sha256': sha(MAIN)}
(ROOT / 'main-document-after.txt').write_text(after, encoding='utf-8')
(ROOT / 'main-document-change.diff').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True), fromfile='before/ai-review-system-design.md', tofile='after/ai-review-system-design.md')), encoding='utf-8')
(ROOT / 'final-verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: result[k] for k in ['pass', 'failed_checks', 'prior_files', 'changed_prior_files', 'bundle_files', 'archive_files', 'documents']}, ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)

"""Check delivered reports, links, actual samples and preserved historical MD."""
from pathlib import Path
import hashlib
import json
import math
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parents[2]

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def sections(text):
    positions = list(re.finditer(r'^## (\d+)\.', text, re.M))
    ending = text.index('## 변경 이력')
    return {int(m.group(1)): text[m.start():positions[i+1].start() if i+1 < len(positions) else ending].strip()
            for i, m in enumerate(positions)}

def main():
    report = read(ROOT / 'reports/implementation-result.json')
    checks = {}
    expected_keys = {'input','implementation_status','commands','tests','retrieval','latency','scenario_results','synthetic_reference','unverified','remaining'}
    checks['report_required_keys'] = expected_keys <= set(report)
    checks['report_input_version'] = report['input']['case_id'] == 'DOC-203' and report['input']['context_version'] == 4
    checks['input_manifest_unchanged'] = sha(ROOT.parent / 'bundle/BUNDLE-MANIFEST.json') == report['input']['bundle_manifest_sha256']
    retrieval_path = ROOT / report['retrieval']['per_task_result_path']
    queries = read(retrieval_path)
    checks['retrieval_recomputed'] = len(queries) == report['retrieval']['total'] == 72 and sum(q['correct'] for q in queries) == report['retrieval']['correct'] and report['retrieval']['rate'] == sum(q['correct'] for q in queries) / 72
    base = retrieval_path.parent
    for name, filename in [('query','retrieval.json'),('ingest_to_ready','extraction.json')]:
        samples = read(base / filename)
        metric = next(m for m in report['latency'] if m['metric'] == name)
        durations = sorted(s['elapsed_ms'] for s in samples)
        checks[f'{name}_p95_recomputed'] = metric['sample_count'] == len(samples) and metric['p95_ms'] == durations[math.ceil(.95 * len(samples)) - 1]
    checks['no_hidden_extraction_failure'] = all(x['failure'] is None and x['ready'] and x['text_correct'] and x['original_correct'] for x in read(base / 'extraction.json'))
    checks['all_test_reports_pass'] = all(s['failed'] == s['skipped'] == 0 and s['executed'] == s['passed'] and (ROOT / s['report_path']).is_file() for s in report['tests'])
    checks['all_scenarios_have_evidence'] = all(s['status'] == 'passed' and all((ROOT / f).is_file() for f in s['evidence']) for s in report['scenario_results'])
    checks['unmeasured_values_are_null'] = all(item['value'] is None and item['reason'] for item in report['unverified'])
    manifest = read(ROOT / 'reports/implementation-source-manifest.json')
    checks['verified_source_unchanged'] = all(sha(ROOT / row['path']) == row['sha256'] for row in manifest)
    before = (ROOT / 'reports/main-before.md').read_text(encoding='utf-8')
    after = (MAIN / 'ai-review-system-design.md').read_text(encoding='utf-8')
    old, new = sections(before), sections(after)
    checks['historical_sections_1_10_12_14_28_preserved'] = all(old[n] == new[n] for n in list(range(1,11)) + [12] + list(range(14,29)))
    checks['section11_prior_prose_preserved'] = new[11].startswith(old[11])
    normalized_13 = new[13].replace('- 이전 상태(C v4 인계 시점): 0.9의 failed/unavailable', '- 상태: 0.9의 failed/unavailable', 1)
    normalized_13 = normalized_13.replace('- 상태: 0.9 공통 검토 규약은 유지한다. C v4 입력에 대한 실제 로컬 시제품 구현·검증은 29절에 별도 기록했으며 C v4 모델 전체 재판정은 수행하지 않았다.\n', '', 1)
    normalized_13 = normalized_13.replace('실제 출력은 14–29절의 실행 기록에서', '실제 출력은 14–28절의 실행 기록에서', 1)
    checks['section13_only_current_status_metadata_changed'] = normalized_13 == old[13]
    fragment = (ROOT / 'reports/section-29.md').read_text(encoding='utf-8').strip()
    checks['section29_inserted_exactly'] = new.get(29) == fragment
    old_rows = [line for line in before.split('## 변경 이력',1)[1].splitlines() if line.startswith('|')]
    new_rows = [line for line in after.split('## 변경 이력',1)[1].splitlines() if line.startswith('|')]
    checks['old_change_log_rows_preserved'] = new_rows[:-1] == old_rows
    update = read(ROOT / 'reports/main-update.json')
    checks['main_update_hashes'] = sha(ROOT / 'reports/main-before.md') == update['before_sha256'] and sha(MAIN / 'ai-review-system-design.md') == update['after_sha256']
    missing_links = []
    for text, relative_to in [((ROOT / 'README.md').read_text(encoding='utf-8'), ROOT), (fragment, MAIN)]:
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)', text):
            if target.startswith(('https://','http://','#')): continue
            if not (relative_to / target.split('#',1)[0]).resolve().is_file(): missing_links.append(target)
    checks['new_document_links_resolve'] = not missing_links
    preserved = subprocess.run([sys.executable, '-X','utf8',str(ROOT / 'preserve.py')], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    checks['prior_run_files_unchanged'] = preserved.returncode == 0
    result = {'passed': all(checks.values()), 'checks': checks, 'missing_links': missing_links,
              'remaining_scope': report['remaining'], 'preservation': read(ROOT / 'reports/preservation.json')}
    target = ROOT / 'reports/delivery-verification.json'
    if target.exists(): raise SystemExit('Existing verification report must be preserved; choose a new result filename before rerunning')
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'passed': result['passed'], 'checks': len(checks), 'failed': [name for name, passed in checks.items() if not passed]}))
    return 0 if result['passed'] else 1

if __name__ == '__main__':
    raise SystemExit(main())

"""Read-only consistency audit of this local C03 delivery; no model execution."""
from pathlib import Path
import hashlib
import json
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / '2026-11-28-n02-f01-v04'
sys.stdout.reconfigure(encoding='utf-8')
label = sys.argv[1] if len(sys.argv) > 1 else 'final-verification-01'
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', label):
    raise SystemExit('Invalid audit name')
target = ROOT / 'records' / (label + '.json')
if target.exists():
    raise SystemExit('Refusing to overwrite an earlier audit')
errors = []
checks = []
evidence = []


def read(relative):
    p = ROOT / relative
    raw = p.read_bytes()
    evidence.append({'path': relative, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    return json.loads(raw)


def check(name, condition, detail=None):
    checks.append({'check': name, 'status': 'passed' if condition else 'failed', 'detail': detail})
    if not condition:
        errors.append(name)


def snapshot_matches_current(label, entries):
    mismatches = []
    for entry in entries:
        p = ROOT / entry['path']
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != entry['sha256']:
            mismatches.append(entry['path'])
    check(label, not mismatches, mismatches)


try:
    preserved = read('records/preservation-final.json')
    check('all protected originals and local-test archives preserved', preserved['status'] == 'passed', preserved['original_files_checked'])

    local = read('records/local-tests/core-green-04/result.json')
    counts = local['counts']
    check('latest full local suite has no failure cancellation or skip', local['exit_code'] == 0 and counts == {'tests': 214, 'pass': 214, 'fail': 0, 'cancelled': 0, 'skipped': 0}, counts)
    check('local suite used no live F01 model', local['real_model_calls'] == 0)
    local_invocation = read('records/local-tests/core-green-04/invocation.json')
    snapshot_matches_current('tested source files still current', local_invocation['source_manifest'])

    historical = read('records/historical-regression/confirmed-01/summary.json')
    rows = read('records/historical-regression/confirmed-01/rows.json')
    check('historical 7+8 outcomes preserved', historical['status'] == 'passed' and len(rows) == 15 and historical['regression_passed'] == 15 and historical['automatic_passed'] == 15 and historical['expectation_failed'] == 7 and historical['expectation_passed'] == 8 and historical['actual_model_calls'] == 0)
    check('seven unique C03 error outputs were not hidden or repaired', sum(r['group'] == 'confirmed_semantic_error' and r['actual']['completion']['F01-C03'] == 'met' and r['actual']['expectation_status'] == 'failed' and set(r['mismatch_fields']) == {'must_not_met.F01-C03', 'completion_results.F01-C03'} for r in rows) == 7)
    check('all historical rows have passing preservation and regression checks', all(r['status'] == 'passed' and all(r['checks'].values()) for r in rows))
    invocation = read('records/historical-regression/confirmed-01/invocation.json')
    snapshot_matches_current('historical audit implementation still current', invocation['source_snapshot'])

    preparation = read('records/local-preparation/preparation-01/result.json')
    check('all 36 slots prepared and not run', preparation['audit_status'] == 'passed' and preparation['rows_passed'] == 36 and preparation['model_started'] == preparation['observed_outputs'] == 0 and preparation['not_run'] == 36)
    preparation_invocation = read('records/local-preparation/preparation-01/invocation.json')
    check('preparation command is validate-only', preparation_invocation['command'][-2:] == ['evaluation/replay.mjs', '--validate-only'])
    snapshot_matches_current('preparation source files still current', preparation_invocation['source_manifest'])

    plan = read('data/replay-plan.json')
    old_plan = json.loads((OLD / 'data/replay-plan.json').read_text(encoding='utf-8'))
    check('36 schedule entries unchanged', plan['schedule'] == old_plan['schedule'] and len(plan['schedule']) == 36)
    check('actual evaluation still not authorized', plan['execution_authorization']['status'] == 'not_authorized' and plan['execution_authorization']['scope'] == 'local_validation_only')
    fixtures = []
    for category in ['inputs', 'private']:
        for p in sorted((ROOT / 'data' / category).glob('*.json')):
            relative = p.relative_to(ROOT)
            fixtures.append({'path': relative.as_posix(), 'identical': p.read_bytes() == (OLD / relative).read_bytes()})
    check('24 input and private artifacts identical to v04', len(fixtures) == 24 and all(row['identical'] for row in fixtures), fixtures)
    check('expectation comparator unchanged', (ROOT / 'evaluation/expectations.mjs').read_bytes() == (OLD / 'evaluation/expectations.mjs').read_bytes())
    check('retained v05 rules unchanged', (ROOT / 'candidate/basis/f01-rules-v05.json').read_bytes() == (OLD / 'candidate/basis/f01-rules-v05.json').read_bytes())
    rules = read('candidate/basis/f01-rules-v06.json')
    check('new version with unchanged wire contract', (rules['candidate_id'], rules['rules_version'], rules['prompt_version'], rules['contract_version']) == ('N02-F01-0.5', 'F01-RULES-0.6', 'F01-PROMPT-0.6', 'F01-CONTRACT-0.3'))
    live_paths = ['execution', 'records/execution-freeze.json', 'records/live-preflight.json', 'records/model-evaluation-authorization.json']
    check('no active live-evaluation artifacts', not any((ROOT / p).exists() for p in live_paths), live_paths)

    docs = [
        'README.md', 'docs/results-and-next.md', 'docs/historical-regression.md',
        'docs/evaluation-criteria.md', 'docs/work-status.md', 'docs/semantic-review-rules.md',
        'candidate/docs/core-rules-v06.md', 'candidate/basis/f01-contract-v03/README.md',
        'candidate/basis/f01-contract-v03/prompts.md'
    ]
    broken = []
    checked_links = 0
    for relative in docs:
        p = ROOT / relative
        raw = p.read_bytes()
        evidence.append({'path': relative, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
        for url in re.findall(r'\[[^\]]+\]\(([^)]+)\)', raw.decode('utf-8')):
            url = unquote(url.strip('<>')).split('#', 1)[0]
            if not url or re.match(r'^[a-z]+://', url):
                continue
            checked_links += 1
            if not (p.parent / url).resolve().exists():
                broken.append({'document': relative, 'target': url})
    check('local links in current new or edited docs exist', not broken, {'links_checked': checked_links, 'broken': broken, 'scope': 'Local target existence, not external URLs or heading anchors.'})

    for p in sorted((ROOT / 'records/reviews').glob('*.md')):
        raw = p.read_bytes()
        evidence.append({'path': p.relative_to(ROOT).as_posix(), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
except Exception as exc:
    errors.append({'exception': type(exc).__name__, 'message': str(exc)})

report = {
    'date': '2026-11-29', 'timezone': 'Asia/Seoul', 'kind': 'local_delivery_consistency_audit',
    'status': 'failed' if errors else 'passed', 'checks': checks, 'errors': errors,
    'evidence': evidence, 'actual_f01_model_evaluation': 'not_run',
    'limitations': ['No fresh semantic accuracy assessment.', 'Code review opinions are read and resolved by the root agent; file hashes do not establish their correctness.']
}
with target.open('x', encoding='utf-8', newline='\n') as handle:
    handle.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': report['status'], 'checks': len(checks), 'errors': errors, 'record': str(target)}, ensure_ascii=False))
raise SystemExit(report['status'] != 'passed')

"""Independent read-only spec evidence reconciliation; no search/test execution."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import ast
import hashlib
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT.parent / '2026-11-14-02'
OUT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent

def forbid_new_holdout(event, args):
    if event == 'open' and isinstance(args[0], (str, bytes)):
        path = Path(args[0]).resolve()
        if path.is_relative_to(ROOT / 'holdout'):
            raise RuntimeError('New holdout reads forbidden for spec review')

sys.addaudithook(forbid_new_holdout)
sys.path[:0] = [str(ROOT / 'service'), str(ROOT)]

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def write(name, value):
    with (OUT / name).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

def norm(text):
    return ' '.join(text.split()).rstrip('.')

results = {'executed_at_utc': datetime.now(timezone.utc).isoformat(), 'new_holdout_read': False,
           'new_test_executions': 0, 'new_search_executions': 0}

# Discover method identities only. No setUp or test method is invoked.
suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests'), pattern='test*.py')
def flatten(node):
    if isinstance(node, unittest.TestSuite):
        for child in node:
            yield from flatten(child)
    else:
        yield node.id()
discovered = list(flatten(suite))
actual_ids = read(ROOT / 'reports/full-tests-01/result.json')['successful_tests']
results['discovery'] = {'method_count': len(discovered), 'unique_count': len(set(discovered)),
                        'missing_from_actual': sorted(set(discovered) - set(actual_ids)),
                        'extra_in_actual': sorted(set(actual_ids) - set(discovered)),
                        'exact_id_multiset': Counter(discovered) == Counter(actual_ids)}

# Independently apply only the three reviewed mechanical fixture migrations.
checks = []
for path in sorted((BASE / 'tests').glob('*.py')):
    old = path.read_bytes()
    expected = old
    if path.name in ('test_recall_report_facts.py', 'test_recall_report_target.py'):
        for name in (b'tasks.json', b'assets/documents.json'):
            expected = expected.replace(b"'dev/bundle/" + name + b"'", b"'recall-report-dev/bundle/" + name + b"'")
    if path.name == 'test_audit_review_reference.py':
        expected = expected.replace(b"(('baseline-01', counts[0], 1)", b"((getattr(module, 'BASELINE_RUN', 'baseline-01'), counts[0], 1)")
        expected = expected.replace(b'counts=(663, 664)', b'counts=(720, 721)')
    current = ROOT / 'tests' / path.name
    checks.append({'path': current.relative_to(ROOT).as_posix(), 'exact_allowed_bytes': current.read_bytes() == expected,
                   'mechanical_change': expected != old, 'old_sha256': sha(path), 'current_sha256': sha(current)})
results['original_tests'] = {'count': len(checks), 'all_preserved': all(x['exact_allowed_bytes'] for x in checks), 'files': checks}
service_changes = []
for path in sorted((ROOT / 'service/doc_service').glob('*.py')):
    old = BASE / path.relative_to(ROOT)
    if not old.exists() or path.read_bytes() != old.read_bytes():
        service_changes.append(path.relative_to(ROOT).as_posix())
results['service_changes'] = service_changes

# Hash every prior ledger file, and independently inventory prior roots only.
prior = read(ROOT / 'reports/prior-artifact-ledger.json')
prior_bad = []
for entry in prior:
    path = MAIN / entry['path']
    if not path.is_file() or path.stat().st_size != entry['bytes'] or sha(path) != entry['sha256']:
        prior_bad.append(entry['path'])
expected_paths = {entry['path'] for entry in prior}
actual_paths = set()
for folder in (MAIN / 'ai-review-runs').iterdir():
    if folder == ROOT:
        continue
    if folder.is_dir():
        actual_paths.update(p.relative_to(MAIN).as_posix() for p in folder.rglob('*') if p.is_file())
    elif folder.is_file():
        actual_paths.add(folder.relative_to(MAIN).as_posix())
results['prior_preservation'] = {'ledger_count': len(prior), 'current_count': len(actual_paths),
                               'bad_hash_or_size': prior_bad, 'missing_paths': sorted(expected_paths-actual_paths),
                               'extra_paths': sorted(actual_paths-expected_paths)}

# The promoted fixtures are exact copies; older development fixtures stay available.
promoted = []
for old_folder, new_folder in [('holdout/bundle', 'dev/bundle'), ('holdout/annotations', 'dev/annotations'),
                               ('holdout/annotations', 'dev/annotations-original'), ('dev', 'recall-report-dev'),
                               ('report-dev', 'report-dev'), ('recall-dev', 'recall-dev'), ('scope-dev', 'scope-dev'),
                               ('polarity-dev', 'polarity-dev'), ('prior-dev', 'prior-dev'), ('regression-dev', 'regression-dev')]:
    old_paths = {p.relative_to(BASE / old_folder).as_posix(): p for p in (BASE / old_folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    new_paths = {p.relative_to(ROOT / new_folder).as_posix(): p for p in (ROOT / new_folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    bad = [name for name in old_paths if name not in new_paths or sha(old_paths[name]) != sha(new_paths[name])]
    promoted.append({'old': '../2026-11-14-02/' + old_folder, 'new': new_folder, 'files': len(old_paths),
                     'exact_paths': set(old_paths)==set(new_paths), 'hash_mismatches': bad})
results['fixture_promotion'] = promoted

before = read(ROOT / 'reports/impl-diagnosis-before.json')
after = read(ROOT / 'reports/impl-diagnosis-after-01.json')
docs = {row['doc_id']: row for row in read(ROOT / 'dev/bundle/assets/documents.json')}
refs = read(ROOT / 'dev/annotations/evidence-catalog.json')['entries']
ref_by_id = {row['evidence_id']: row for row in refs}
old_paired = {row['task_id']: row for row in map(json.loads, (BASE / 'reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines())}
new_paired = {row['task_id']: row for row in map(json.loads, (ROOT / 'reports/dev-01/paired-results.jsonl').read_text(encoding='utf8').splitlines())}
targets = []
for old, new in zip(before['target_cases'], after['target_cases']):
    assert old['task_id'] == new['task_id']
    task_id = old['task_id']; task = new_paired[task_id]
    stage_rows = []
    for stage in (old, new):
        counts = Counter(); observed = []
        for item in stage['documents']:
            for observation in item['evidence']['observations']:
                matching = [r for r in refs if r['doc_id'] == item['doc_id'] and norm(observation['clause']) in norm(r['quote'])]
                businesses = {r['business_id'] for r in matching}
                expected = stage['focus_reference']['business_id']
                status = 'unmapped' if not businesses else 'same' if businesses=={expected} else 'other'
                counts[status] += 1
                observed.append((item['doc_id'], observation['clause'], observation['state']))
        stage_rows.append({'counts': dict(counts), 'candidate_count': len(stage['documents']), 'target_terms': stage['requirements']['target_terms'], 'observed': observed})
    saved_actual = [(doc_id, o['clause'], o['state']) for doc_id, e in task['improved']['candidate_explanations'].items() for o in e['target_evidence']['observations']]
    targets.append({'task_id': task_id, 'before': stage_rows[0], 'after': stage_rows[1],
                    'diagnosis_matches_actual_dev': sorted(stage_rows[1]['observed']) == sorted(saved_actual),
                    'old_rank': old_paired[task_id]['improved']['rank'], 'new_rank': task['improved']['rank']})
results['target_cases'] = targets

facts = []
old_audit = {row['task_id']:row for row in read(BASE / 'reports/holdout-01/evidence-audit.json')['details']}
new_audit = {row['task_id']:row for row in read(ROOT / 'reports/dev-01/evidence-audit.json')['details']}
for old, new in zip(before['fact_cases'], after['fact_cases']):
    ref = new['reference']; task_id = new['task_id']; quote = norm(ref['quote'])
    new_exp = new_paired[task_id]['improved']['candidate_explanations'][ref['doc_id']]
    old_obs = [o for o in old['quote_result']['observations'] if o['clause'] == quote]
    new_obs = [o for o in new_exp['target_evidence']['observations'] if o['clause'] == quote]
    def audit_rows(table):
        return [e for e in table[task_id].get('used_evidence', []) if ref['evidence_id'] in e.get('matched_evidence_ids', [])]
    checks = {'group': new['group'], 'task_id': task_id, 'reference_id': ref['evidence_id'], 'doc_id': ref['doc_id'],
              'quote': quote, 'query': new['query'], 'reference_state': ref['state'],
              'annotation_exact': ref == ref_by_id[ref['evidence_id']], 'quote_in_original': quote in norm(docs[ref['doc_id']]['expected_text']),
              'before_states': [o['state'] for o in old_obs], 'actual_dev_states': [o['state'] for o in new_obs],
              'actual_dev_fit': [o['fit'] for o in new_obs], 'actual_dev_time': new_exp['time'],
              'actual_dev_scopes': [o['claim_scope'] for o in new_obs],
              'old_audit_status': [e['polarity']['status'] for e in audit_rows(old_audit)],
              'new_audit_status': [e['polarity']['status'] for e in audit_rows(new_audit)],
              'new_audit_scope': [e['claim_scope_check']['status'] for e in audit_rows(new_audit)]}
    facts.append(checks)
results['fact_cases'] = facts
results['dev_saved_results'] = {'tasks':len(new_paired), 'body_responses_exact_old': all(r['body']['response']==old_paired[k]['body']['response'] for k,r in new_paired.items()),
                               'metadata_responses_exact_old': all(r['metadata']['response']==old_paired[k]['metadata']['response'] for k,r in new_paired.items()),
                               'old_improved_hit1':sum(bool(r['improved']['hit1']) for r in old_paired.values()),
                               'new_improved_hit1':sum(bool(r['improved']['hit1']) for r in new_paired.values()),
                               'improved_hit1_lost_ids':[k for k,r in new_paired.items() if old_paired[k]['improved']['hit1'] and not r['improved']['hit1']],
                               'improved_rank_worsened_ids':[k for k,r in new_paired.items() if isinstance(r['improved']['rank'], int) and isinstance(old_paired[k]['improved']['rank'], int) and r['improved']['rank'] > old_paired[k]['improved']['rank']]}

# Core auditor semantic calculation must be identical as AST, not only declared.
migration = read(ROOT / 'reports/audit-harness-migration-01.json')
names = migration['core_criteria']['names']
def functions(path):
    return {node.name:ast.dump(node, include_attributes=False) for node in ast.parse(path.read_text(encoding='utf8')).body if isinstance(node, ast.FunctionDef) and node.name in names}
results['independent_audit_core'] = {'function_count':len(names), 'ast_exact_base': functions(BASE / 'post_run_audit.py') == functions(ROOT / 'post_run_audit.py')}
write('saved-evidence-validation.json', results)
print(json.dumps({'discovery':results['discovery'], 'original_tests': {k:v for k,v in results['original_tests'].items() if k!='files'},
                  'service_changes':service_changes, 'prior_preservation':results['prior_preservation'],
                  'fixture_promotion_all_exact': all(x['exact_paths'] and not x['hash_mismatches'] for x in promoted),
                  'target_counts': [{k: v for k,v in t.items() if k not in ('before','after')} | {'before':t['before']['counts'],'after':t['after']['counts']} for t in targets],
                  'fact_counts':dict(Counter(x['group'] for x in facts)),
                  'all_fact_states_correct':all(x['actual_dev_states']==[x['reference_state']] and x['before_states']==['uncertain'] for x in facts),
                  'dev':results['dev_saved_results'], 'audit_core':results['independent_audit_core']}, ensure_ascii=False))

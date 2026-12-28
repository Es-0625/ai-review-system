"""Cross-check final summaries and their local links; no model or network calls."""
from pathlib import Path
import hashlib, json, re
H = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
result = read(H / 'results-v01.json')
verification = read(H / 'verification-result-v01.json')
execution = read(H / 'execution-result-v01.json')
checks = []
def check(name, condition):
    assert condition, name
    checks.append({'id': name, 'status': 'passed'})
check('saved_evidence_verified', verification['status'] == 'passed_saved_evidence_checks')
check('same_actual_counts', result['counts'] == verification['counts'] and result['observed'] == execution['observed'])
check('fixed57_separated', len(result['rows']) == 57 and sum(result['counts'].values()) == 57)
check('all_status_counts_recomputed', all(sum(r['status'] == k for r in result['rows']) == v for k,v in result['counts'].items()))
check('no_model_cost_overclaim', result['accounting']['actual_model_calls'] == verification['actual_model_calls'])
check('originals_preserved', verification['changed_original_records'] == 0 and verification['original_records_checked'] == 1218)
check('semantic_authority_separate', result['semantic_authority'] == 'AI-provisional' and result['user_final'] == 'not_run')
check('no_approval_expansion', result['R3_B'] == 'undetermined' and result['approval_expanded'] is False and result['M1_complete'] is False and result['closed_trial_resume'] is False)
check('controls_closed', result['actual_authorization_at_end'] is False and verification['evaluation_authorized'] is False and verification['probe_authorized'] is False)
documents = [H/'RESULT.md', H/'FAILURE-ANALYSIS-v01.md', H/'SEMANTIC-COMPARISON-v01.md', H.parent/'START-HERE-v132.md']
links = []
for document in documents:
    text = document.read_text(encoding='utf-8')
    check(document.name + '_progress_count', str(result['observed']) + '/57' in text)
    check(document.name + '_no_private_sources', all(x not in text for x in ['captured-user-message.txt', 'evaluation-grant-v01.json', 'auth.json', 'stdin.raw.jsonl']))
    for target in re.findall(r'\]\(([^)]+)\)', text):
        if target.startswith(('https://','http://','#')):
            continue
        target = target.strip('<>').split('#')[0]
        resolved = (document.parent / target).resolve()
        assert resolved.is_file(), (document.name, target)
        links.append({'document': document.name, 'target': target})
check('new_document_links_resolve', bool(links))
record = {'status':'passed', 'checks_passed':len(checks), 'checks_total':len(checks), 'checks':checks,
          'documents':[{'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in documents],
          'resolved_local_links':len(links), 'observed':result['observed'], 'counts':result['counts'],
          'semantic_authority':'AI-provisional', 'user_final':'not_run', 'R3_B':'undetermined',
          'approval_expanded':False, 'M1_complete':False}
with (H/'document-verification-v01.json').open('x',encoding='utf-8',newline='\n') as out:
    out.write(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['status','checks_passed','checks_total','resolved_local_links']}))

"""One-shot independent, predeclared saved-development/metamorphic checks. No retrieval."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path[0:0] = [str(ROOT), str(ROOT / 'service')]
from receipt_operation_diagnostics import development_rows
from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence

tasks, docs, catalog = development_rows()
q = tasks['AT042']['query']
cl = catalog['EY035']['quote'].rstrip('.')
cold = tasks['AT048']['query']
hot = cold.replace('냉수', '온수')
ap = catalog['EY040']['quote']
unc = catalog['EY037']['quote']
qu = tasks['AT031']['query']
cases = [
    ('transfer-actual', q, cl + '.', 'supported', ['done'], 'actual'),
    ('signed-denial', q, cl.replace('옮겼다고', '옮기지 않았다고') + '.', 'contradicted', ['not_done'], 'actual'),
    ('unsigned-completion', q, cl.replace('인수증에 서명했다','보고했다') + '.', 'unknown', ['done'], 'no_signature'),
    ('future-signature', q, cl.replace('서명했다','서명할 예정이다') + '.', 'unknown', None, 'no_signature'),
    ('signed-other-action', q, cl.replace('옮겼다고','정비했다고') + '.', 'unknown', [], 'excluded'),
    ('source-question', q, cl + '？', 'unknown', [], 'no_signature'),
    ('question-then-actual', q, cl + '？！\n' + cl + '!', 'supported', ['done'], 'second'),
    ('actual-then-question', q, cl + '!\n' + cl + '?', 'supported', ['done'], 'first'),
    ('rumor-adjunct', q, '소문에 의하면 ' + cl + '.', 'unknown', None, 'no_signature'),
    ('rumor-adjunct-comma', q, '소문에 의하면, ' + cl + '.', 'unknown', None, 'no_signature'),
    ('unverified-report-adjunct-comma', q, '확인되지 않은 전언에 의하면, ' + cl + '.', 'unknown', None, 'no_signature'),
    ('conditional-adjunct-comma', q, '만약, ' + cl + '.', 'unknown', None, 'no_signature'),
    ('cold-versus-hot', cold, ap, 'unknown', [], 'excluded'),
    ('hot-versus-hot', hot, ap, 'unknown', ['approved'], 'approval'),
    ('dated-uncertain', qu, unc, 'unknown', ['uncertain'], 'approval'),
    ('different-record-date', qu, unc.replace('8월 20일','8월 21일'), 'unknown', [], 'excluded'),
]
rows = []
for label, query, source, status, states, position in cases:
    req = query_constraints(query)
    evidence = target_evidence(req, source)
    fit = scoped_state_fit(req, source, evidence)
    obs = evidence['observations']
    flat = ' '.join(line.strip() for line in normalize(source).splitlines() if line.strip())
    facts = [item['source_completion'] for item in obs if item.get('source_completion')]
    if position == 'excluded':
        pos_ok = bool(evidence['excluded_evidence'])
    elif position == 'no_signature':
        pos_ok = not any('source_completion' in item for field in ('observations','excluded_evidence') for item in evidence[field])
    elif position == 'approval':
        pos_ok = any('source_approval' in item for item in obs)
    else:
        expected_start = flat.rfind(cl) if position == 'second' else 0
        ending = '!' if position in ('first','second') else '.'
        target = normalize(source).strip()[:-1] if position == 'actual' else cl
        span = facts[0]['normalized_source_span'] if len(facts) == 1 else {}
        pos_ok = (span == {'start': expected_start,'end': expected_start + len(target),'terminator': ending}
                  and flat[span['start']:span['end']] == target)
    observed = [item['observed_state'] for item in obs]
    ok = fit['status'] == status and (states is None or observed == states) and pos_ok
    rows.append(dict(case=label, query=query, source=source, expected_fit=status, expected_states=states,
                     expected_position_check=position, actual_fit=fit, actual_evidence=evidence,
                     requirements=req, position_check=pos_ok, passed=ok))
    print(label, 'PASS' if ok else 'FAIL', fit['status'], observed, 'position', pos_ok)
payload = dict(time_utc=datetime.now(timezone.utc).isoformat(), source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               total=len(rows), passed=sum(row['passed'] for row in rows), rows=rows)
with (OUT / 'first-probes.json').open('x', encoding='utf8') as dest:
    json.dump(payload, dest, indent=2, ensure_ascii=False)
    dest.write('\n')


"""Predeclared replay of quality 02 with focused punctuation controls, no retrieval."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import normalize, query_constraints, scoped_state_fit, target_evidence

prior_file = ROOT / 'reports/quality-review-02/first-probes.json'
prior = json.loads(prior_file.read_text(encoding='utf8'))['rows']
results = []

def observe(label, query, source):
    req = query_constraints(query)
    evidence = target_evidence(req, source)
    fit = scoped_state_fit(req, source, evidence)
    return dict(case=label, query=query, source=source, requirements=req, actual_evidence=evidence, actual_fit=fit)

def uncertain_unsigned(row):
    ev = row['actual_evidence']
    return (row['actual_fit']['status'] == 'unknown'
            and [i['observed_state'] for i in ev['observations']] == ['uncertain']
            and not any('source_completion' in i for k in ('observations','excluded_evidence') for i in ev[k]))

for old in prior:
    row = observe(old['case'], old['query'], old['source'])
    if old['passed']:
        row['expected'] = 'Identical complete requirements, evidence and fit to prior passing control.'
        row['passed'] = all(row[k] == old[k] for k in ('requirements', 'actual_evidence', 'actual_fit'))
    else:
        row['expected'] = 'unknown, one uncertain observation and no signed source fact.'
        row['passed'] = uncertain_unsigned(row)
    results.append(row)

actual = prior[0]
clause = actual['source'].rstrip('.')
for label, prefix in [('fullwidth-adjunct-no-space','소문에 의하면，'),('spaced-adjunct','확인되지 않은 전언에 의하면 , ')]:
    row = observe(label, actual['query'], prefix + actual['source'])
    row['expected'] = 'unknown, one uncertain observation and no signed source fact.'
    row['passed'] = uncertain_unsigned(row)
    results.append(row)

for label, separator in [('ascii-date-comma-after-question',', '),('fullwidth-date-comma-after-question','， ')]:
    signed = clause.replace('8월 21일 ', '8월 21일' + separator)
    assert signed != clause
    row = observe(label, actual['query'], signed + '?\n' + signed + '!')
    rows = row['actual_evidence']['observations']
    fact = rows[0].get('source_completion', {}) if len(rows)==1 else {}
    text = normalize(signed)
    expected = {'start':len(text)+2,'end':2*len(text)+2,'terminator':'!'}
    row['expected'] = dict(status='supported', observed_state='done', signer='두아린',
        scope=actual['actual_evidence']['observations'][0]['claim_scope'], span=expected)
    row['passed'] = (row['actual_fit']['status']=='supported' and len(rows)==1 and rows[0]['observed_state']=='done'
                     and rows[0]['claim_scope']==row['expected']['scope'] and fact.get('signer_expression')=='두아린'
                     and fact.get('normalized_source_span')==expected)
    results.append(row)

report = dict(created_at_utc=datetime.now(timezone.utc).isoformat(), total=len(results),
    passed=sum(r['passed'] for r in results), failures=[r['case'] for r in results if not r['passed']],
    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    previous_raw_sha256=hashlib.sha256(prior_file.read_bytes()).hexdigest(),rows=results)
with (OUT/'first-probes.json').open('x',encoding='utf8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)
    f.write('\n')
for r in results:
    print(r['case'], r['passed'], r['actual_fit']['status'])


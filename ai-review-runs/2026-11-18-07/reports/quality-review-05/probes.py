"""Paired bounded local parser probes; no service, search, or holdout input."""
import json
from pathlib import Path
import sys
out = Path(__file__).resolve().parent
root = out.parents[1]
rev = sys.argv[1]
assert rev in ('06', '07')
sys.path[:0] = [str(root.with_name('2026-11-18-' + rev) / 'service'), str(root)]
from signed_record_diagnostics import RECORD, INSTALLATION_QUERY, INSTALLATION, APPROVAL_OBJECT, APPROVAL
from doc_service.search_intent import query_constraints, target_evidence, scoped_state_fit, normalize

signed = INSTALLATION_QUERY
generic = INSTALLATION + ' 설치했다는 자료를 보여 주세요.'
grant = APPROVAL_OBJECT + '를 결재한 공문을 보여 주세요.'
move = RECORD.replace('설치했다는', '옮겼다는')
repair = RECORD.replace('설치했다는', '정비했다는')
cases = [
    ('signed-positive', signed, RECORD + '.', 'supported'),
    ('signed-other-verb', signed, move + '.', 'unknown'),
    ('unsigned-filter-record-positive', generic, RECORD + '.', 'supported'),
    ('unsigned-filter-record-move', generic, move + '.', 'unknown'),
    ('unsigned-filter-record-repair', generic, repair + '.', 'unknown'),
    ('signed-positive-after-other-op', signed, move + '. ' + RECORD + '.', 'supported'),
    ('question-followed-by-repair', signed, RECORD + '？ ' + repair + '.', 'unknown'),
    ('recognized-title-before-record-question', signed, '자료 · 확인서 사본\r\n' + RECORD + '？', 'unknown'),
    ('continued-quoted-source', signed, '예시로 쓴 문장\r\n' + RECORD + '.', 'unknown'),
    ('grant-positive', grant, APPROVAL + '.', 'supported'),
    ('grant-other-after-qualified-review', grant, APPROVAL.replace(APPROVAL_OBJECT, '솔개 전시실 공구함 인계') + '.', 'unknown'),
    ('grant-review-with-qualifier', grant, '어쩌면 ' + APPROVAL + '.', 'unknown'),
    ('grant-denial-followup', grant, APPROVAL + '는 주장은 취소되었다.', 'unknown'),
]
res = []
for name,q,source,expect in cases:
    req = query_constraints(q)
    ev = target_evidence(req,source)
    fit = scoped_state_fit(req,source,ev)
    flat = ' '.join(s.strip() for s in normalize(source).splitlines() if s.strip())
    spans = []
    for item in ev['observations']:
        fact = item.get('source_approval') or item.get('source_completion')
        if fact:
            span = fact['normalized_source_span']
            spans.append(dict(exact=flat[span['start']:span['end']]==item['clause'], span=span))
    row = dict(name=name, query=q, source=source, expected=expect, observed=fit['status'], matched=expect==fit['status'],
               normalized_span_checks=spans, requirements=req, evidence=ev, document_fit=fit)
    res.append(row)
with (out/('probe-first-' + rev + '.json')).open('x',encoding='utf8') as f:
    json.dump(res,f,ensure_ascii=False,indent=2)
for row in res:
    print(row['name'],row['observed'],row['matched'],[v['exact'] for v in row['normalized_span_checks']])

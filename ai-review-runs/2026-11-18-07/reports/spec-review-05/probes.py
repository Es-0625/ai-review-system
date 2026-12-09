"""Independent source/fit probes. Does not load retrieval datasets or run search."""
from pathlib import Path
import json
import sys

OUT = Path(__file__).resolve().parent
RUN = OUT.parent.parent
sys.path[:0] = [str(RUN / 'service'), str(RUN)]
from doc_service.search_intent import normalize, query_constraints, target_evidence, scoped_state_fit
from doc_service.search_scope import evidence_parts
from signed_record_diagnostics import APPROVAL, APPROVAL_OBJECT, APPROVAL_QUERY, INSTALLATION, INSTALLATION_QUERY, RECORD

approval_filter = APPROVAL_OBJECT + '를 결재한 공문을 보여 주세요.'
cases = []
def case(name, query, text, fit, required, forbidden):
    cases.append((name, query, text, fit, required, forbidden))

for family, query, text, positive, state in (
    ('record', INSTALLATION_QUERY, RECORD, 'supported', 'done'),
    ('inquiry', APPROVAL_QUERY, APPROVAL, 'unknown', 'approved'),
    ('grant-filter', approval_filter, APPROVAL, 'supported', 'approved'),
):
    case(family + '-declaration', query, text + '.', positive, state, None)
    for label, prefix in [('hearsay', '확인되지 않은 전언에 따르면'), ('condition', '만약')]:
        for variant, sep in [('space', ' '), ('pdf-wrap', '\n')]:
            case(f'{family}-{label}-{variant}', query, prefix + sep + text + '.', 'unknown', None, state)
    case(family + '-question', query, text + '？', 'unknown', None, state)
    case(family + '-denied', query, text + '는 말은 사실이 아니다.', 'unknown', None, state)
    case(family + '-ordinary-header', query, '가상 자료 · 인수 기록\n' + text + '.', positive, state, None)
case('record-unsigned', INSTALLATION_QUERY, INSTALLATION + ' 설치했다.', 'unknown', 'done', None)
case('record-other-signature', INSTALLATION_QUERY, INSTALLATION + ' 설치했다. 반출 기록에 확인 서명이 남아 있다.', 'unknown', 'done', None)
case('record-shared-head-other-project', INSTALLATION_QUERY, RECORD.replace('소담 공방', '여울 공방') + '.', 'unknown', None, 'done')
case('grant-filter-other-project', approval_filter, APPROVAL.replace('별하 전시실', '여울 공방') + '.', 'unknown', None, 'approved')
case('grant-filter-other-operation', approval_filter, APPROVAL.replace('공구함 인계', '공구함 반출') + '.', 'unknown', None, 'approved')
for label, first, sep in (
    ('comma', '확인되지 않은 전언에 따르면', '，\r\n'),
    ('colon-space', '확인되지 않은 전언에 따르면', ': '),
    ('colon-line', '확인되지 않은 전언에 따르면', ':\n'),
    ('split-prefix', '확인되지 않은\n전언에 따르면', '\n'),
    ('explicitly-unverified-report-space', '검증되지 않은 보고에 따르면', ' '),
    ('explicitly-unverified-report-line', '검증되지 않은 보고에 따르면', '\n'),
):
    case('record-qualifier-' + label, INSTALLATION_QUERY, first + sep + RECORD + '.', 'unknown', None, 'done')
case('record-independent-after-qualified', INSTALLATION_QUERY,
     '전언에 따르면，\r\n' + RECORD + '. ' + RECORD + '.', 'supported', 'done', None)
case('record-wrap-date-and-record-location', INSTALLATION_QUERY,
     RECORD.replace('인수증 원본', '인수증\n원본').replace('12일에 설치', '12일에\n설치') + '.', 'supported', 'done', None)
for label, heading in (
    ('actual-date-title', '가상 자료 · 2026년 5월 14일 인수증 정리본'),
    ('inspection-title', '자료 · 검수서 원본'),
):
    case(label, INSTALLATION_QUERY, heading + '\r\n' + RECORD + '.', 'supported', 'done', None)
for label, heading in (
    ('verified-heading-with-denying-suffix', '자료 · 검수서 원본이라고 가정한 예시'),
    ('prefix-before-heading', '미확인 진술을 옮긴 자료 · 검수서 원본'),
    ('header-before-hearsay', '자료 · 검수서 원본\n확인되지 않은 전언에 따르면:'),
    ('split-source-label-after-hearsay', '미확인 진술을 옮긴 예시:'),
):
    case(label, INSTALLATION_QUERY, heading + '\r\n' + RECORD.replace('인수증 원본', '인수증\n원본') + '.', 'unknown', None, 'done')
other_target = '가람 공방 원목 선반 8개 전체를'
ops = [('설치했', '설치'), ('옮겼', '이동'), ('정비했', '정비')]
for requested, name in ops:
    for actual, actual_name in ops:
        for mode, request in [('plain', '다는 자료를 보여 주세요.'), ('signed', '다고 확인 서명까지 남긴 자료를 보여 주세요.')]:
            matches = name == actual_name
            case('op-' + '-'.join((mode, name, actual_name)),
                 other_target + ' ' + requested + request,
                 RECORD.replace(INSTALLATION, other_target).replace('설치했', actual) + '.',
                 'supported' if matches else 'unknown', 'done' if matches else None, None if matches else 'done')
    case('generic-' + name, other_target + ' 완료했다는 자료를 보여 주세요.',
         RECORD.replace(INSTALLATION, other_target).replace('설치했', requested) + '.', 'supported', 'done', None)
for requested, request_name in ops:
    for recorded, record_name in ops:
        matches = request_name == record_name
        case('inquiry-op-' + '-'.join((request_name, record_name)),
             other_target + ' ' + requested + '다고 확인할 수 있나요?',
             RECORD.replace(INSTALLATION, other_target).replace('설치했', recorded) + '.',
             'unknown', 'done' if matches else None, None if matches else 'done')
rows = []
for name, query, source, expected, required, forbidden in cases:
    req = query_constraints(query)
    evidence = target_evidence(req, source)
    fit = scoped_state_fit(req, source, evidence)
    states = [item['observed_state'] for item in evidence['observations']]
    fact_matches = True
    if name.startswith('op-'):
        wanted = 'observations' if expected == 'supported' else 'excluded_evidence'
        facts = [i['source_completion'] for i in evidence[wanted] if 'source_completion' in i]
        fact_matches = len(facts) == 1 and facts[0]['state'] == 'done' and facts[0]['operation_expression'] == name.rsplit('-', 1)[-1] and facts[0]['normalized_source_span'] == {'start': 0, 'end': len(normalize(source)) - 1, 'terminator': '.'}
    if name.startswith('inquiry-op-'):
        wanted = 'observations' if required else 'excluded_evidence'
        facts = [i['source_completion'] for i in evidence[wanted] if 'source_completion' in i]
        span = {'start': 0, 'end': len(normalize(source)) - 1, 'terminator': '.'}
        mode_ok = req['question_mode'] == 'inquiry' and req['state_requirement'] is None
        bindings_ok = evidence['observations'][0]['fit']['status'] == 'unknown' if required and evidence['observations'] else not evidence['observations']
        fact_matches = mode_ok and bindings_ok and len(facts) == 1 and facts[0]['operation_expression'] == name.rsplit('-', 1)[-1] and facts[0]['state'] == 'done' and facts[0]['normalized_source_span'] == span
    rows.append(dict(name=name, query=query, source=source, expected_fit=expected, required=required, forbidden=forbidden,
                     passed=(fit['status'] == expected and (not required or required in states) and forbidden not in states and fact_matches),
                     constraints=req, parts=evidence_parts(normalize(source)), observed=states, fit=fit, evidence=evidence))
with (OUT/'probe-results-first.json').open('x', encoding='utf8') as fh:
    json.dump(rows, fh, ensure_ascii=False, indent=2)
print('pass', sum(r['passed'] for r in rows), 'of', len(rows))
for row in rows:
    if not row['passed']:
        print(row['name'],row['fit']['status'],row['observed'])


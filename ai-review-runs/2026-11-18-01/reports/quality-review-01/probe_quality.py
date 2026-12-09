"""Small review probes, isolated old/current imports; no search or fixture loading."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-14-03'
OUTPUT = Path(__file__).resolve().parent
cases = []


def add(name, query, expected, text=None, observations=None, unchanged=False):
    cases.append(dict(name=name, query=query, expected=expected, text=text,
                      expected_observations=observations, unchanged=unchanged))


target = ['남색', '보존함', '이관']
for modifier, state in [('승인을 받은', 'approved'), ('승인된', 'approved'),
                         ('미승인인', 'not_approved'), ('승인을 받지 못한', 'not_approved')]:
    add('legacy_neutral_' + modifier, '현재 ' + modifier + ' 남색 보존함 이관 기록을 찾아줘.',
        dict(target_terms=target, state_requirement=state, question_mode='filter'), unchanged=True)
for modifier, state in [('승인을 얻은', 'approved'), ('승인이 내려진', 'approved'),
                         ('승인을 얻지 못한', 'not_approved')]:
    add('new_modifier_' + modifier, '2026년 7월 2일 시행 ' + modifier + ' 남색 보존함 이관에 관한 자료만 찾아줘.',
        dict(target_terms=target, state_requirement=state, question_mode='filter'))
for noun in ['자료만족', '자료만들기', '회의록만들기']:
    add('document_name_' + noun, '승인을 받은 남색 ' + noun + ' 이관 기록을 찾아줘.',
        dict(target_terms=['남색', noun, '이관']), text='남색 기록함 이관은 승인됐다.',
        observations=[], unchanged=True)
add('legacy_do_limitation_preserved', '승인을 받은 남색 자료만족도 이관 기록을 찾아줘.',
    dict(target_terms=['남색', '자료만족']), text='남색 기록함 이관은 승인됐다.',
    observations=[], unchanged=True)
add('only_particle_before_end', '시행 승인을 얻은 남색 보존함 이관 자료만.',
    dict(target_terms=target, state_requirement='approved'))
add('only_object_particle_and_document_role', '시행 승인이 내려진 남색 보존함 이관에 관한 회의록만을 찾아줘.',
    dict(target_terms=target, state_requirement='approved', document_role_requirement='meeting'))
add('name_internal_execution', '시행 승인이 내려진 남색 시행 보존함 이관 기록을 찾아줘.',
    dict(target_terms=['남색', '시행', '보존함', '이관']))
add('explicit_subject', '자주 기록함 이관이 시행 승인을 얻은 남색 보존함 이관 자료를 찾아줘.',
    dict(target_terms=['자주', '기록함', '이관']),
    text='자주 기록함 이관은 승인됐다. 남색 보존함 이관은 승인됐다.',
    observations=[dict(clause='자주 기록함 이관은 승인됐다', observed_state='approved', fit='supported')])
add('independent_requests', '시행 승인을 얻은 남색 보존함 이관 자료를 찾아줘, 시행 승인이 내려진 자주 기록함 이관 자료도 찾아줘.',
    dict(focus_ambiguous=True, target_terms=[], state_requirement=None))
add('reason_noun_internal', '승인을 얻은 사유서 보존함 이관 기록을 찾아줘.',
    dict(target_terms=['사유서', '보존함', '이관'], question_mode='filter', state_requirement='approved'))
add('detail_reason_retains_filter', '승인을 얻은 남색 보존함 이관 자료 중 지연 이유가 적힌 기록을 찾아줘.',
    dict(target_terms=target, question_mode='filter', state_requirement='approved'))
negative = '남색 보존함 이관은 시행 승인을 받지 못했다.'
for name, query, mode, requirement, fit in [
    ('positive_filter', '시행 승인을 얻은 남색 보존함 이관 자료를 찾아줘.', 'filter', 'approved', 'contradicted'),
    ('negative_filter', '남색 보존함 이관이 시행 승인을 얻지 못한 상태의 자료를 찾아줘.', 'filter', 'not_approved', 'supported'),
    ('reason_inquiry', '남색 보존함 이관의 시행 승인을 처음 받지 못한 이유를 알려줘.', 'inquiry', None, 'unknown'),
    ('rejection_inquiry', '남색 보존함 이관의 시행 승인이 거절된 사유를 알려줘.', 'inquiry', None, 'unknown')]:
    add(name, query, dict(target_terms=target, question_mode=mode, state_requirement=requirement),
        text=negative, observations=[dict(clause=negative[:-1], observed_state='not_approved', fit=fit)])
for name, text in [('hypothetical', '남색 보존함 이관의 시행 승인이 내려졌다고 가정한다.'),
                   ('future', '남색 보존함 이관의 시행 승인이 내려질 예정이다.'),
                   ('unverified', '미확인 보고에 따르면 남색 보존함 이관의 시행 승인이 없었다.')]:
    add(name, '시행 승인이 내려진 남색 보존함 이관 기록을 찾아줘.',
        dict(target_terms=target, state_requirement='approved'), text=text,
        observations=[dict(clause=text[:-1], observed_state='uncertain', fit='unknown')])

child = r'''
import json,sys
sys.path.insert(0,sys.argv[1])
from doc_service.search_intent import query_constraints,target_evidence
cases=json.loads(sys.stdin.read())
results=[]
for case in cases:
    req=query_constraints(case['query'])
    observations=target_evidence(req,case['text'])['observations'] if case['text'] is not None else None
    results.append({'name':case['name'],'constraints':req,'observations':observations})
print(json.dumps(results,ensure_ascii=False))
'''
results = {}
for label, root in [('original', OLD), ('candidate02', ROOT)]:
    process = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', child, str(root / 'service')],
                             input=json.dumps(cases, ensure_ascii=False), text=True, encoding='utf-8',
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    results[label] = json.loads(process.stdout)

checks = []
for case, old, current in zip(cases, results['original'], results['candidate02']):
    failures = []
    for key, expected in case['expected'].items():
        if current['constraints'].get(key) != expected:
            failures.append({'field': key, 'expected': expected, 'actual': current['constraints'].get(key)})
    if case['expected_observations'] is not None:
        actual = [dict(clause=row['clause'], observed_state=row['observed_state'], fit=row['fit']['status'])
                  for row in current['observations']]
        if actual != case['expected_observations']:
            failures.append({'field': 'observations', 'expected': case['expected_observations'], 'actual': actual})
        if any(row['state'] != row['observed_state'] for row in current['observations']):
            failures.append({'field': 'state/observed_state', 'error': 'compatibility alias differs'})
    if case['unchanged']:
        old_view = {key: old['constraints'].get(key) for key in case['expected']}
        new_view = {key: current['constraints'].get(key) for key in case['expected']}
        if old_view != new_view or old['observations'] != current['observations']:
            failures.append({'field': 'original_compatibility', 'original': old_view, 'current': new_view})
    checks.append({'name': case['name'], 'passed': not failures, 'failures': failures})

support_path = ROOT / 'reports/test-support-source-manifest.json'
support = json.loads(support_path.read_text(encoding='utf-8'))
hash_file = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
preceding_path = ROOT / support['preceding_record']
preceding = json.loads(preceding_path.read_text(encoding='utf-8'))
support_check = (hash_file(ROOT / support['original_path']) == hash_file(ROOT / support['copy_path'])
                 == support['sha256'] == preceding['files'][support['original_path']]
                 and hash_file(preceding_path) == support['preceding_record_sha256']
                 and (ROOT / support['copy_path']).stat().st_size == support['bytes'])
checks.append({'name': 'supplemental_test_helper_copy_and_preceding_hash',
               'passed': support_check, 'manifest_sha256': hash_file(support_path)})
report = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
          'passed': all(item['passed'] for item in checks), 'checks': checks,
          'cases': cases, 'results': results, 'supplemental_helper_manifest': support,
          'probe_count_per_revision': len(cases), 'search_calls': 0, 'service_calls': 0,
          'full_tests_rerun': False, 'new_holdout_or_source_staging_content_read': False}
with (OUTPUT / 'probe-evidence.json').open('x', encoding='utf-8') as stream:
    json.dump(report, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({'passed': report['passed'], 'probe_count_per_revision': len(cases),
                  'checks': len(checks), 'failed_checks': [item for item in checks if not item['passed']]}, ensure_ascii=False))
raise SystemExit(not report['passed'])

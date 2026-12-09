"""Summarize saved evidence diagnostics. No service imports or search calls."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, re, unicodedata

ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    with path.open('x', encoding='utf8') as stream:
        stream.write(value)


def clean(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def canonical(value):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', value).lower()).strip('.,!?。;:\"\' ')


def scope_key(value):
    return json.dumps({k: v for k, v in (value or {}).items() if k != 'expression'}, ensure_ascii=False, sort_keys=True)


def scope_display(value):
    if not isinstance(value, dict):
        return '없음'
    return '/'.join(str(value.get(k)) for k in ('extent', 'quantity', 'total', 'unit', 'part_label')) + ' «' + value.get('expression', '') + '»'


def invariance(rows):
    groups = defaultdict(list)
    aliases = []
    for row in rows:
        if not row['improved']['execution_ok']:
            continue
        for doc, explanation in row['improved'].get('candidate_explanations', {}).items():
            kind = explanation.get('query_constraints', {}).get('state_kind')
            observations = explanation.get('target_evidence', {}).get('observations', [])
            for obs in observations:
                if not isinstance(obs, dict) or not isinstance(obs.get('clause'), str):
                    continue
                key = (doc, canonical(obs['clause']), kind, scope_key(obs.get('claim_scope')))
                groups[key].append({'task_id': row['task_id'], 'observed_state': obs.get('observed_state'),
                                    'state': obs.get('state'), 'fit': obs.get('fit'), 'query': row['query']})
                if obs.get('observed_state') != obs.get('state'):
                    aliases.append({'task_id': row['task_id'], 'doc_id': doc, 'observation': obs})
    repeated = [(key, values) for key, values in groups.items() if len({v['task_id'] for v in values}) > 1]
    conflicts = [{'doc_id': key[0], 'canonical_clause': key[1], 'state_kind': key[2], 'scope': json.loads(key[3]),
                  'occurrences': values} for key, values in repeated if len({v['observed_state'] for v in values}) > 1]
    return {'observed_groups': len(groups), 'repeated_across_queries': len(repeated), 'state_conflicts': conflicts,
            'state_alias_mismatches': aliases,
            'scope': 'Same saved document, canonical quotation, attribute and semantic scope across actual queries. This is observed consistency, not correctness or coverage.'}


def analyze(dataset, run):
    folder = ROOT / 'reports' / run
    summary = read(folder / 'summary.json')
    audit = read(folder / 'evidence-audit.json')
    rows = [json.loads(line) for line in (folder / 'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
    by_task = {row['task_id']: row for row in rows}
    used = [{'task_id': detail['task_id'], **item} for detail in audit['details'] for item in detail.get('used_evidence', [])]
    bad = [item for item in used if item['status'] != 'correct_target' or
           item['polarity']['status'] not in ('matched', 'unavailable') or
           item['claim_scope_check']['status'] not in ('matched', 'not_applicable', 'unavailable') or
           item['requirement_check']['status'] not in ('matched', 'not_applicable', 'unavailable')]
    counts = {k: v for k, v in audit.items() if k != 'details'}
    detail_by_id = {d['task_id']: d for d in audit['details']}
    trace = {}
    if dataset == 'dev':
        old_rows = [json.loads(line) for line in (ROOT.parent / '2026-11-12-02/reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines()]
        old = next(row for row in old_rows if row['task_id'] == 'Z028')
        new = by_task['Z028']
        trace = {'task_id': 'Z028', 'query': new['query'], 'gold': new['accepted_document_ids'],
                 'before_rank': old['improved']['rank'], 'after_rank': new['improved']['rank'], 'documents': {}}
        for doc in ('Y020', 'Y030'):
            trace['documents'][doc] = {
                'before': old['improved']['candidate_explanations'][doc],
                'after': new['improved']['candidate_explanations'][doc],
                'audit': [e for e in detail_by_id['Z028'].get('used_evidence', []) if e['doc_id'] == doc]}
    output = {'run': run, 'source_sha256': {name: sha(folder / name) for name in ('summary.json', 'evidence-audit.json', 'paired-results.jsonl')},
              'retrieval': {k: summary[k] for k in ('answerable_total', 'unanswerable_total', 'arms', 'pairs')},
              'counts': counts, 'invariance': invariance(rows), 'used_evidence_total': len(used),
              'used_completion_evidence': [e for e in used if e['polarity'].get('reference_action') == 'completion'],
              'issue_examples': bad,
              'reason_counts': {kind: dict(Counter(e[kind]['reason'] for e in used)) for kind in ('polarity', 'claim_scope_check', 'requirement_check')},
              'development_original_failure_trace': trace}
    lines = [f'# {dataset} 인용 상태·전체/부분 조건 점검 — {run}', '',
             '저장된 후보 설명과 동결된 주석 검사 결과만 요약했다. 검색·서비스 호출 0회. matched는 해당 참조와 일치했다는 뜻이며, 인용 누락과 주석 완전성까지 보증하지 않는다.', '',
             '질의 수, 후보 문서 수, 중복 제거된 인용 수의 분모를 섞지 않는다. 전체 문서 조건 집계도 실제 사용한 인용에 한정하며, 사용 근거가 0개면 unavailable이다.', '',
             '| 구분 | 저장된 검사 집계 |', '| --- | --- |']
    for key in ('applicable_tasks', 'focus_status_counts', 'used_evidence_counts', 'polarity_counts', 'requested_scope_status_counts',
                'scope_counts', 'requirement_fit_counts', 'requirement_summary_counts', 'state_alias_counts',
                'gold_reference_evidence_tasks', 'gold_correct_evidence_tasks', 'gold_wrong_evidence_tasks', 'gold_no_evidence_tasks'):
        lines.append('| ' + clean(key) + ' | ' + clean(json.dumps(audit[key], ensure_ascii=False)) + ' |')
    lines += ['', '## 실제 출력의 질의 간 일관성', '', '```json', json.dumps(output['invariance'], ensure_ascii=False, indent=2), '```', '',
              '## 사용한 인용 전수', '',
              '| 질문/문서 | 정답 문서 | 인용 상태 | 수행 범위 | 업무 / 상태 / 범위 검사 | 기대 → 출력 조건 | 조건 검사 | 인용 |',
              '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for item in used:
        check = item['requirement_check']
        cells = [item['task_id'] + '/' + item['doc_id'], item['is_gold_document'], ','.join(str(v) for v in item['declared_states']),
                 scope_display(item.get('claim_scope')), '/'.join((item['status'], item['polarity']['status'], item['claim_scope_check']['status'])),
                 str(check.get('expected_status')) + ' → ' + str(check.get('actual_status')), check['status'], item['clause']]
        lines.append('| ' + ' | '.join(clean(cell) for cell in cells) + ' |')
    lines += ['', '## 질문별 범위 추출과 근거 누락', '',
              '| 질문 | 요청 범위 검사 | 정답 근거 있음 | 정답 같은 업무 사용 | 정답 다른 업무 사용 | 정답 인용 미사용 |',
              '| --- | --- | --- | --- | --- | --- |']
    for detail in audit['details']:
        if detail['status'] != 'applicable':
            continue
        cells = [detail['task_id'], detail['requested_scope_status'], detail['gold_reference_evidence_available'],
                 detail['gold_correct_evidence_used'], detail['gold_wrong_evidence_used'], detail['gold_no_evidence_used']]
        lines.append('| ' + ' | '.join(clean(cell) for cell in cells) + ' |')
    lines += ['', '## 문서 조건 집계의 불일치', '', '근거가 미검증인 문서는 집계 성공으로 세지 않는다. 전체 unavailable 수는 위 표에 포함된다.', '']
    for detail in audit['details']:
        issues = [c for c in detail.get('requirement_summary_checks', []) if c['status'] not in ('matched', 'unavailable', 'not_applicable')]
        if issues:
            lines += [f"- {detail['task_id']}: " + clean(json.dumps(issues, ensure_ascii=False))]
    if trace:
        lines += ['', '## 직전 오류 Z028의 저장 출력 대조', '',
                  '앞 네 개 완료라는 인용 사실과 전체 완료/미완료 조건을 분리했다. 명시된 전체 미완료 절을 실제로 추출했는지는 별도로 남는다.', '',
                  '```json', json.dumps(trace, ensure_ascii=False, indent=2), '```']
    lines += ['', '## 원자료', '', f'- [검사 JSON]({run}/evidence-audit.json)',
              f'- [후보 설명 원본]({run}/paired-results.jsonl)', '- [진단 JSON](saved-result-diagnostics.json)', '']
    save(ROOT / f'reports/{dataset}-scope-results.md', '\n'.join(lines))
    return output


def main():
    seal = read(ROOT / 'code-manifest.json')
    result = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'service_calls': 0,
              'datasets': {dataset: analyze(dataset, run) for dataset, run in
                           (('dev', Path(seal['development_run']).name), ('holdout', 'holdout-01'))}}
    save(ROOT / 'reports/saved-result-diagnostics.json', json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'service_calls': 0, 'datasets': {k: {'run': v['run'], 'used': v['used_evidence_total'],
        'repeated_fact_groups': v['invariance']['repeated_across_queries'], 'state_conflicts': len(v['invariance']['state_conflicts'])}
        for k, v in result['datasets'].items()}}, ensure_ascii=False))


if __name__ == '__main__':
    main()

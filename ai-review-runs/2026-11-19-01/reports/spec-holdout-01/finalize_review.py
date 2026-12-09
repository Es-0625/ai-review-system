"""Serialize independent saved-output judgments; never runs search or audit CLI."""
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from closure_artifacts import code_files, sha
from closure_audit import review_semantics
from manual_judgments import REVIEWS
from truth_anchors import ANCHORS


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def text_sha(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def norm(value):
    return re.sub(r'\s+', ' ', value).strip()


def sentence_span(body, phrase):
    # Retain a map to original PDF-extracted offsets; normalize whitespace only.
    chars, starts, ends = [], [], []
    for m in re.finditer(r'\s+|\S', body):
        chars.append(' ' if m.group().isspace() else m.group())
        starts.append(m.start())
        ends.append(m.end())
    joined = ''.join(chars)
    assert joined.count(phrase) == 1, (phrase, joined.count(phrase))
    a = joined.index(phrase)
    b = a + len(phrase)
    first, last = starts[a], ends[b - 1]
    first = body.rfind('.', 0, first) + 1
    next_dot = body.find('.', last)
    last = next_dot + 1 if next_dot >= 0 else len(body)
    while first < last and body[first].isspace():
        first += 1
    return {'start': first, 'end': last, 'quote': body[first:last]}


run = ROOT / 'reports/holdout-01'
prepared = load(OUT / 'prepared.json')
manifest = load(run / 'run-input-manifest.json')
summary = load(run / 'summary.json')
paired = {r['task_id']: r for r in (json.loads(line) for line in
          (run / 'paired-results.jsonl').read_text(encoding='utf-8').splitlines())}
tasks = {r['task_id']: r for r in load(ROOT / 'holdout/bundle/tasks.json')}
docs = {r['doc_id']: r for r in load(ROOT / 'holdout/bundle/assets/documents.json')}
metadata = {r['doc_id']: r['recorded_ai_response'] for r in
            load(ROOT / 'holdout/bundle/assets/metadata.json')}
focus = {r['task_id']: r for r in load(ROOT / 'holdout/annotations/task-focus.json')['rows']}
catalog = load(ROOT / 'holdout/annotations/evidence-catalog.json')
bindings = {name: sha(run / name) for name in ('run-input-manifest.json', 'paired-results.jsonl')}
assert bindings == prepared['bindings']
assert summary['run_input_manifest_sha256'] == bindings['run-input-manifest.json']
assert set(REVIEWS) == set(tasks) == set(paired) == set(focus) and len(tasks) == 72
assert summary['status'] == 'completed' and not (run / 'failure.json').exists()

sealed_code = {r['path']: r['sha256'] for r in load(ROOT / 'reports/closure-code-seal.json')['files']}
current_code = {p.relative_to(ROOT).as_posix(): sha(p) for p in code_files(ROOT)}
assert len(current_code) == 144 and current_code == sealed_code
inventory = {r['path']: r for r in manifest['files']}
inputs = {p.relative_to(ROOT).as_posix() for directory in ('holdout/bundle', 'holdout/annotations')
          for p in (ROOT / directory).rglob('*') if p.is_file()}
assert len(inputs) == 43 and set(inventory) == inputs | set(current_code)
assert all(sha(ROOT / p) == inventory[p]['sha256'] for p in inputs)
assert all(inventory[p]['sha256'] == value for p, value in current_code.items())
assert current_code == load(ROOT / 'reports/specification-02/review.json')['approval_bindings']['code_sha256']
assert all(norm(e['quote']) in norm(docs[e['doc_id']]['expected_text']) for e in catalog['entries'])
assert len(catalog['entries']) == 89
build = load(ROOT / 'reports/closure-input-build.json')
assert build['passed'] is True and len(build['pdf_checks']) == 36
assert all(row['text_exact'] and row['tokens_unchanged'] for row in build['pdf_checks'])

public = {tid: row['improved']['response']['data']['results'] for tid, row in paired.items()}
conflicts = {tid: row['improved']['response']['data'].get('conflicts', []) for tid, row in paired.items()}
semantic = {'schema_version': 1, 'dataset': 'holdout', 'reviewer': 'closure_spec_19',
            'independent_from_implementation': True, 'bindings': bindings, 'rows': []}
counts = Counter()
span_ledger = []


def inspect_spans(value, body, tid, did, lane, path):
    if isinstance(value, dict):
        if {'quote', 'start', 'end'} <= value.keys():
            assert body[value['start']:value['end']] == value['quote'], (tid, did, path)
            counts[lane + '_all_body_spans'] += 1
            span_ledger.append({'task_id': tid, 'doc_id': did, 'lane': lane, 'path': path,
                                'start': value['start'], 'end': value['end'], 'quote': value['quote']})
        for key, sub in value.items():
            inspect_spans(sub, body, tid, did, lane, path + '.' + key)
    elif isinstance(value, list):
        for i, sub in enumerate(value):
            inspect_spans(sub, body, tid, did, lane, f'{path}[{i}]')


for tid in tasks:
    manual = REVIEWS[tid]
    row = {'task_id': tid, 'scope_correct': manual['scope'], 'results': [], 'conflicts': []}
    for lane, data in (('results', public[tid]), ('conflicts', conflicts[tid])):
        assert set(manual[lane]) == {r['doc_id'] for r in data}, (tid, lane)
        counts[lane + '_task_document_pairs'] += len(data)
        for item in data:
            did = item['doc_id']
            doc = docs[did]
            assert doc['owner'] == tasks[tid]['actor']
            assert item['version'] == item['indexed_version'] == doc['version'] == 1
            assert item['metadata'] == metadata[did]
            assertions = manual[lane][did]
            assert len(assertions) == len(item['evidence'])
            counts[lane + '_direct_evidence'] += len(assertions)
            inspect_spans(item['evidence'], doc['expected_text'], tid, did, lane, 'evidence')
            row[lane].append({'doc_id': did, 'evidence': [
                {'index': i, 'supported': ok, 'critical_fact': critical, 'reason': reason}
                for i, (ok, critical, reason) in enumerate(assertions)]})
    semantic['rows'].append(row)

metrics = review_semantics('holdout', semantic, bindings, tasks, focus, public, conflicts)
assert metrics['covered_tasks'] == 72
assert (metrics['covered_evidence'], metrics['covered_conflict_evidence']) == (56, 4)
assert metrics['unsupported_evidence_count'] == 11
assert (metrics['scope_correct'], metrics['scope_total']) == (13, 22)
assert (metrics['explicit_filter_correct'], metrics['explicit_filter_total']) == (1, 12)
assert (metrics['critical_state_correct'], metrics['critical_state_total']) == (4, 36)
for lane in ('results', 'conflicts'):
    counts[lane + '_nested_body_spans'] = counts[lane + '_all_body_spans'] - counts[lane + '_direct_evidence']
assert counts['results_nested_body_spans'] == 5 and counts['conflicts_nested_body_spans'] == 7

answerable = {tid for tid, t in tasks.items() if t['answerability'] == 'answerable'}
unanswerable = set(tasks) - answerable
correct = {tid for tid in answerable if any(e[0] for evidence in REVIEWS[tid]['results'].values() for e in evidence)}
misses = answerable - correct
empty = {tid for tid in answerable if not public[tid]}
wrong_only = misses - empty
falsepositive = {tid for tid in unanswerable if public[tid]}
assert len(correct) == 10 and len(misses) == 50 and len(empty) == 44 and len(wrong_only) == 6
assert falsepositive == {'BD023'} and set(ANCHORS) == misses | falsepositive
assert wrong_only == {'BD016', 'BD017', 'BD025', 'BD040', 'BD048', 'BD071'}
assert {tid for tid in empty if conflicts[tid]} == {'BD005', 'BD072'}

assessments = []
for tid, task in tasks.items():
    manual = REVIEWS[tid]
    data = paired[tid]['improved']['response']['data']
    explanations = paired[tid]['improved']['candidate_explanations']
    query_constraints = [e['query_constraints'] for e in explanations.values()]
    assert all(c == query_constraints[0] for c in query_constraints)
    source_refs = [{'doc_id': did, 'pdf_path': 'holdout/bundle/' + docs[did]['path'],
                    'pdf_sha256': docs[did]['sha256'],
                    'reviewed_extracted_text_sha256': text_sha(docs[did]['expected_text'])}
                   for did in manual['source']]
    quotes = []
    for did, phrase in ANCHORS.get(tid, []):
        assert did in manual['source']
        quote = sentence_span(docs[did]['expected_text'], phrase)
        if not any(q['doc_id'] == did and q['start'] == quote['start'] and q['end'] == quote['end'] for q in quotes):
            quotes.append({'doc_id': did, **quote})
    diagnostics = []
    for did in task['accepted_document_ids']:
        e = explanations[did]
        diagnostics.append({'doc_id': did, 'decision': e['decision'], 'answer_type': e['answer_type'],
                            'parser_status': e['parser_status'],
                            'state': {k: e['state'].get(k) for k in ('status', 'reason')},
                            'time': {k: e['time'].get(k) for k in ('status', 'reason')},
                            'candidate_rank': next((i+1 for i, r in enumerate(data['candidates']) if r['doc_id'] == did), None)})
    category = ('wrong_public_answer' if tid in wrong_only else 'empty_with_spurious_conflict' if tid in empty and conflicts[tid]
                else 'empty_positive' if tid in empty else 'unanswerable_false_positive' if tid in falsepositive
                else 'correct_public_answer' if tid in correct else 'correct_unanswerable_abstention')
    assessments.append({'task_id': tid, 'query': task['query'], 'actor': task['actor'],
        'kind': task['kind'], 'question_form': task['question_form'], 'requested_state': task['requested_state'],
        'answerability': task['answerability'], 'accepted_document_ids_unchanged': task['accepted_document_ids'],
        'category': category,
        'source_answer_kind': ('explicitly_unconfirmed_fact_is_the_answer' if tid in {'BD037','BD041','BD067'}
                               else 'requested_information_absent_in_owner_corpus' if tid in unanswerable
                               else 'answer_present_in_source'),
        'source_answer': manual['truth'], 'source_references': source_refs, 'source_quotes': quotes,
        'expected_requested_scope_unchanged': focus[tid].get('requested_scope'),
        'actual_query_constraints': query_constraints[0], 'scope_correct': manual['scope'],
        'actual_answer_status': data['answer_status'], 'actual_query_mode': data['query_mode'],
        'public_document_ids': [r['doc_id'] for r in public[tid]],
        'conflict_document_ids': [r['doc_id'] for r in conflicts[tid]],
        'observed_failure_class': manual['cause'], 'independent_note': manual['note'],
        'saved_gold_candidate_diagnostics': diagnostics,
        'diagnostic_limit': 'Saved parser classifications and public outputs describe the observed failure. No new search, ablation, patch, or algorithmic root-cause proof was run.'})

artifacts = {name: sha(ROOT / name) for name in (
    'PLAN.md', 'SCOPE.md', 'EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md',
    'reports/closure-code-seal.json', 'reports/closure-holdout-first-open.json',
    'reports/closure-input-build.json', 'reports/closure-input-seal.json', 'reports/closure-holdout-attempt.json',
    'reports/holdout-01/summary.json', 'holdout/bundle/assets/documents.json',
    'holdout/bundle/assets/metadata.json', 'holdout/bundle/tasks.json',
    'holdout/annotations/evidence-catalog.json', 'holdout/annotations/task-focus.json',
    'reports/specification-02/review.json', 'reports/spec-holdout-01/prepared.json',
    'reports/spec-holdout-01/manual_judgments.py', 'reports/spec-holdout-01/truth_anchors.py')}
numerical = {'answerable_total': 60, 'unanswerable_total': 12,
             'public': summary['arms'], 'candidate': summary['candidate_metrics']['arms'],
             'by_kind_public': {k: {'answerable_total': v['answerable_total'], 'improved': v['arms']['improved']}
                                for k, v in summary['by_kind'].items()},
             'saved_limited_diagnostics': {k: v for k, v in summary['semantic_diagnostics'].items() if k != 'details'}}
coverage = {'tasks': 72, 'source_documents_read': 36, 'source_metadata_records_read': 36,
            'annotation_entries_read': 89, 'focus_annotations_read': 72,
            'public_result_tasks': sum(bool(v) for v in public.values()),
            'public_conflict_tasks': sum(bool(v) for v in conflicts.values()), **dict(counts),
            'all_public_and_nested_spans_exact': True, 'all_returned_metadata_equal_input': True,
            'all_public_owner_and_version_fields_match': True}
failed_gates = [
    {'criterion': 'public_hit1_at_least_48_of_60', 'actual': 10, 'required': 48},
    {'criterion': 'public_hit3_at_least_54_of_60', 'actual': 10, 'required': 54},
    {'criterion': 'all_12_unanswerable_public_results_empty', 'actual': 11, 'required': 12, 'false_positive_ids': ['BD023']},
    {'criterion': 'each_answerable_kind_public_hit3_at_least_two_thirds',
     'failed_kinds': ['direct_fact', 'status_version', 'temporal', 'token_variant']},
    {'criterion': 'form_and_direction_at_least_90_percent', 'actual': '19/36', 'measurement': 'unchanged saved limited form diagnostic'},
    {'criterion': 'requested_scope_at_least_80_percent', 'actual': '13/22'},
    {'criterion': 'explicit_state_filter_public_correct_at_least_80_percent', 'actual': '1/12'},
    {'criterion': 'critical_state_fact_public_correct_at_least_80_percent', 'actual': '4/36'},
    {'criterion': 'unsupported_public_or_conflict_evidence_zero', 'actual': 11, 'required': 0},
]
limitations = [
    'This is a complete independent semantic review of the fixed improved arm of holdout-01, with unchanged baseline/candidate numeric comparisons. It is not the final audit or an approval.',
    'The parent will perform the actual saved-output audit once. This reviewer ran no search API, trial CLI, or audit CLI and changed no source, source document, expected label, original run, or earlier report.',
    'All 36 source texts were read from frozen PDF-extracted expected_text. The input-build proof reports 36/36 exact PDF text/token checks and current PDF hashes are covered by the run inventory. No new PDF extraction or visual layout review was performed.',
    'Cause classes describe source/query/output discrepancies and saved parser diagnostics. Specific code-branch causality was not proved by reruns or ablations.',
    'Original 67,519-file preservation was not rehashed here; the completed specification-01 proof and later parent audit own that separate obligation. This review rechecked current 144 code and 43 run input hashes only.',
    'The 72 tasks and six fictional businesses do not establish general Korean-language quality or production readiness. A failed fresh run is preserved; any later development result is a separate evaluation category.',
]

semantic_path = ROOT / 'reports/semantic-holdout-01.json'
write_new(semantic_path, semantic)
write_new(OUT / 'task-assessments.json', {'schema_version': 1, 'dataset': 'holdout', 'bindings': bindings, 'rows': assessments})
write_new(OUT / 'positive-misses.json', {'schema_version': 1, 'dataset': 'holdout', 'bindings': bindings,
    'count': 50, 'empty_count': 44, 'empty_with_spurious_conflict_count': 2, 'wrong_public_count': 6,
    'rows': [r for r in assessments if r['task_id'] in misses]})
write_new(OUT / 'false-positive.json', {'schema_version': 1, 'dataset': 'holdout', 'bindings': bindings,
    'rows': [r for r in assessments if r['task_id'] in falsepositive]})
write_new(OUT / 'span-check.json', {'bindings': bindings, 'coverage': coverage, 'rows': span_ledger})
report = {'schema_version': 1, 'passed': False, 'review_complete': True,
    'independent_from_implementation': True, 'reviewer': 'closure_spec_19', 'dataset': 'holdout',
    'candidate': 'holdout-01', 'created_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Single frozen first holdout run; independent source and actual public-output semantics only. No final audit claim.',
    'bindings': bindings, 'code_sha256': current_code, 'changed_source_hashes': [],
    'semantic_review': {'path': 'reports/semantic-holdout-01.json', 'sha256': sha(semantic_path)},
    'checked_artifacts_sha256': artifacts, 'coverage': coverage, 'semantic_metrics': metrics,
    'numeric_results_preserved': numerical, 'failed_semantic_or_numeric_requirements': failed_gates,
    'known_blockers': [
        {'id': 'HOLDOUT-PUBLIC-RECALL', 'positive_misses': 50, 'empty': 44, 'wrong_public': 6, 'ids': sorted(misses)},
        {'id': 'HOLDOUT-FALSE-POSITIVE', 'ids': ['BD023']},
        {'id': 'HOLDOUT-UNSUPPORTED', 'result_evidence': 7, 'conflict_evidence': 4, 'items': metrics['unsupported_evidence']},
        {'id': 'HOLDOUT-SCOPE', 'correct': 13, 'total': 22, 'incorrect_ids': sorted(t for t, r in REVIEWS.items() if r['scope'] is False)},
        {'id': 'HOLDOUT-STATE', 'explicit_filter_correct': 1, 'explicit_filter_total': 12,
         'critical_fact_correct': 4, 'critical_fact_total': 36}],
    'source_answer_uncertainty_is_itself_requested_answer_ids': ['BD037','BD041','BD067'],
    'source_uncertainty_note': 'These three are answerable because the source explicitly reports lack of confirmation. Their empty results remain misses; the other 47 positive failures are not relabeled as source uncertainty.',
    'diagnostic_scope_note': 'Saved wrong_target_supported 0/12 and filter_gold_supported 2/12 are limited candidate diagnostics, not actual public semantic success. Preserve them alongside public unsupported 11 and explicit-filter public 1/12.',
    'support_judgment_rule': 'Every actual direct evidence index was judged with all nested spans, source context, requested roles, scope, polarity, and structured values. Gold membership never determines supported. False conflict judgments also reject irrelevant conflict presentation even where an isolated approval sentence is true.',
    'search_or_audit_calls': 0, 'annotations_or_expectations_changed': False,
    'limitations': limitations,
    'report_artifacts_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in
        (OUT/'task-assessments.json', OUT/'positive-misses.json', OUT/'false-positive.json', OUT/'span-check.json')},
    'checker_execution_notes': ['An initial in-memory coverage probe used data[conflicts] and stopped with KeyError because absent conflict lanes are omitted. No report or original data was written. The reader now uses data.get(conflicts, []), matching the original API schema. No expected semantic judgment changed.']}
write_new(OUT / 'review.json', report)

def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')

lines = [
    '# 독립 첫 holdout 의미 검토 — 실패 보존', '',
    '`passed: false`, `review_complete: true`. 동결한 `holdout-01`의 72문항·36개 원문을 전수 대조했다. 실제 공개와 충돌 근거에 부적합 11개가 있어 승인할 수 없다. 이 보고서는 단발 원응답의 독립 의미 판정이며, root가 이후 실행할 실제 감사 결과를 선행 주장하지 않는다.', '',
    '| 항목 | 실제 결과 | 고정 기준 |', '| --- | --- | --- |',
    '| 개선 공개 첫 정답 / 상위 3개 | 10/60 · 10/60 | 48/60 · 54/60 이상 |',
    '| 본문 / 기존 메타데이터 공개 비교 | 31/43 · 32/48 (각 첫/상위 3개, 분모 60) | 원결과 보존 |',
    '| 개선 참고 후보 첫 / 상위 3개 | 47/60 · 56/60 | 공개 답변과 별도 |',
    '| 무정답 공개 결과가 빈 문항 | 11/12 | 12/12 |',
    '| 문의·조건 및 상태 방향 (저장 제한 진단) | 19/36 | 90% 이상 |',
    '| 완료 요청 범위 | 13/22 | 80% 이상 |',
    '| 정답 있는 명시 상태 필터의 실제 공개 정답 | 1/12 | 80% 이상 |',
    '| 핵심 상태 사실의 실제 공개 정답 | 4/36 | 80% 이상 |',
    '| 부적합 실제 공개 / 충돌 직접 인용 | 7 / 4, 합계 11 | 0 |', '',
    '정답 10문항 중 5개는 넓은 자료 탐색이고, 5개는 구체 정보 요청이다. 상태 핵심 사실은 BD026·BD044·BD046·BD064의 네 문항이다. BD034는 비용 배분 기준을 인용에서 올바르게 답하지만 고정 분류가 other이므로 상태 분모에 합산하지 않았다. 명시 상태 필터 정답은 BD026 한 건이다.', '',
    '| 실제 검토 단위 | results | conflicts |', '| --- | ---: | ---: |',
    '| 결과가 있는 문항 | 17 | 2 |', '| 문항–문서 쌍 | 56 | 2 |',
    '| 직접 evidence 인용 | 56 | 4 |', '| 그 안의 중첩 인용 | 5 | 7 |',
    '| 원문 구간 합계 | 61 | 11 |', '',
    '위 합계 72개 원문 구간의 오프셋·문자열은 전부 정확하다. 직접 인용 60개와 중첩 12개를 각각 검토했다. 인용이 원문에 존재한다는 무결성과 질문을 뒷받침한다는 의미 적합성은 별개다. 36개 메타데이터도 원문과 읽어 대조했고 실제 반환 값·소유자·버전은 고정 입력과 일치한다. 점수나 gold 문서 포함 여부로 supported를 채우지 않았다.', '',
    '부적합 공개 근거는 다음과 같다. 각 실제 evidence index와 모든 중첩 대상·문맥 판단은 semantic JSON에 있다.', '',
    '| 문항 / 문서 | 원문·요구와 실제 공개의 차이 |', '| --- | --- |',
    '| BD016 / BC036 | 일곱 개 전체 미완료 조건에 전체 완료를 공개. 기존 query_constraints는 not_done을 보존하지만 verified_source_event는 done을 supported로 표시한다. |',
    '| BD017 / BC032 | 다른 대상인 반납함·통로 배치 그림의 승인 범위 제외를 공동구매 정산 자체의 미승인으로 전이. 중첩 문맥도 이 연결을 지지하지 않는다. |',
    '| BD023 / BC016 | 실제 물 사용량(리터)이 원문에 없는데 선반 전체 미완료 상태를 답으로 공개. 원문은 물을 측정하지 않았다고 명시한다. |',
    '| BD025 / BC017 | 위쪽 4/9장 완료 요청을 잃고 전체 9장 완료로 대체. whole→part 추론은 계약 범위 밖이다. |',
    '| BD040 / BC036 | 서쪽 2/7개 수행일 11월 11일 대신 전체 완료일 11월 15일을 공개. |',
    '| BD048 / BC013 | 허용된 기록만 요구했으나 아직 미허가인 기록을 공개. 결정 대기를 refused로도 과장했다. |',
    '| BD071 / BC022 | 계량표 승인 철회 이유 대신 배경 업무인 선반 세척 불허 이유를 공개. |',
    '| BD005 / BC013, 인용 2개 | 미허가를 작업 미완료로, 목표 날짜와 완료 기록의 명시 부정을 실제 완료로 바꿔 거짓 충돌을 구성. |',
    '| BD072 / BC032, 인용 2개 | 지급 수단·장부 단위 질문을 승인 충돌로 처리. 정산 허가는 사실이나 배치 그림 제외와 모순되지 않으므로 두 인용 모두 실제 충돌 응답의 근거로 부적합. |', '',
    '범위 오판 9문항은 BD021·BD025·BD027·BD032·BD036·BD040·BD058·BD069·BD070이다. BD027은 어느 부분까지 됐는지를 묻는 범위 정보 문의에 part 조건을 추가했다. 나머지는 명시 전체 또는 도료·석식란·서쪽·위쪽·서식 용도와 같은 부분 정보를 잃었다.', '',
    '양성 60문항 중 정답 공개가 없는 50문항을 아래에 남긴다. 이 가운데 결과 배열이 빈 문항은 44개이며 BD005·BD072는 그 안에서 잘못된 충돌을 표시했다. 나머지 6개는 다른 문서를 공개했다. 50개 모두 원문 답·질문 요구·저장 파서 진단을 분리한 `positive-misses.json`에 있으며, 무정답 오공개 BD023은 `false-positive.json`에 따로 있다.', '',
    '| 문항 | 실제 결과 | 원문에 있는 답 또는 명시된 불확실성 | 관찰된 실패 |',
    '| --- | --- | --- | --- |',
]
for row in assessments:
    if row['task_id'] in misses:
        label = {'empty_positive':'빈 결과','empty_with_spurious_conflict':'빈 결과 + 잘못된 충돌',
                 'wrong_public_answer':'잘못된 문서 공개'}[row['category']]
        lines.append('| ' + ' | '.join(cell(v) for v in (row['task_id'], label, row['source_answer'], row['observed_failure_class'])) + ' |')
lines += ['',
    'BD037·BD041·BD067은 원문이 해당 완료·취소 소식을 확인하지 못했다고 명시하므로 그 미확인 판단이 정답이다. 이 세 문항도 답을 제시하지 못한 회수 실패로 남긴다. 다른 47개 양성 실패를 원문 불확실성으로 바꾸지 않았다. 대부분 후보에는 올바른 자료가 있지만 요구 정보·역할·범위·상태를 연결해 공개하는 과정에서 누락되었으며, 구체 코드 분기 원인은 새 실행이나 패치로 입증하지 않았다.', '',
    '원 summary의 제한 진단은 다른 대상 지원 0/12, 필터 gold 지원 2/12다. 지정된 일부 후보의 진단으로서 실제 공개 전수 의미 판정인 부적합 11개·필터 정답 1/12와 분모가 다르다. 원 진단을 바꾸거나 전수 통과 지표로 사용하지 않았다.', '',
    f'실행 binding은 manifest `{bindings["run-input-manifest.json"]}`, paired `{bindings["paired-results.jsonl"]}`다. 현재 144개 코드와 실제 실행의 43개 입력 해시를 확인했고 코드 고정·명세02와 일치한다. `semantic-holdout-01.json` SHA-256은 `{sha(semantic_path)}`다.', '',
    'PDF 추출 원문 expected_text를 읽었고 입력 생성의 36/36 텍스트·토큰 일치 증명 및 현재 PDF 해시를 참조했다. 새 PDF 추출·검색·감사 CLI 실행은 0회다. 원본 67,519개 보존의 전량 재해시는 여기서 반복하지 않았다. 소스·원본·기존 결과·정답·주석·기존 보고서는 수정하지 않았다. 최종 실제 감사와 그 후 원장 캡처는 root의 별도 단계다.', '',
    '일부 local 검증 probe가 선택 필드 conflicts를 필수 키로 읽어 KeyError로 멈춘 기록은 review.json에 남겼다. 원자료와 판정 기대값은 바꾸지 않았고, 선택 필드를 빈 목록으로 읽도록 검토기만 보정했다. 이 오류는 서비스 실행 실패나 holdout 재실행이 아니다.', '',
    '첫 작업 완료 조건을 충족하지 못했다. 이 단발 실패 자료와 의미 판정을 보존한 채 이후 개발과 새 독립 평가를 구별해야 한다.',
]
with (OUT / 'review.md').open('x', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(lines) + '\n')

verification = {'validation_passed': True, 'semantic_and_numeric_passed': False,
    'bindings': bindings, 'coverage': coverage, 'semantic_metrics': metrics,
    'manual_task_count': len(REVIEWS), 'positive_misses': 50, 'false_positives': 1,
    'current_code_files': 144, 'current_run_inputs': 43,
    'code_and_inputs_unchanged': True, 'search_or_audit_calls': 0,
    'artifacts': {p.relative_to(ROOT).as_posix(): sha(p) for p in
        (semantic_path, OUT/'review.json', OUT/'review.md', OUT/'task-assessments.json',
         OUT/'positive-misses.json', OUT/'false-positive.json', OUT/'span-check.json')}}
write_new(OUT / 'verification.json', verification)
print(json.dumps({'validation_passed': True, 'review_passed': False,
                  'semantic_sha256': sha(semantic_path), 'review_json_sha256': sha(OUT/'review.json'),
                  'review_md_sha256': sha(OUT/'review.md'), 'coverage': coverage,
                  'scope': [13,22], 'filters': [1,12], 'critical': [4,36],
                  'unsupported': 11, 'positive_misses': 50}, ensure_ascii=False))

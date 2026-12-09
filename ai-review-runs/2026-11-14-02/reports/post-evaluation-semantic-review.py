"""Saved-output semantic review. Standard library only; never imports or calls evaluators.

Writes only its own two new report files, using exclusive creation. It does not
execute service, search, scoring, validators, tests, or the post-run auditor.
Manual source judgments are explicit below; arithmetic aggregates saved fields.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / '2026-11-14-01'
OUT = ROOT / 'reports'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines() if line]


def canon(s):
    return re.sub(r'\s+', '', s)


# These are bounded source-based diagnoses of the saved outputs, not patched labels.
MISS_NOTES = {
    'AH003': ('context_in_target', '질문의 상담 당시에서 상담이 업무명에 남아 예정 보고와 미확인 소문 두 절이 모두 다른 대상으로 제외된다. 원문은 실제 완료의 확정 근거가 아니라 보고 확인 여부에 대한 답이다.'),
    'AH004': ('alias_and_missing_negative', '부분 보고의 푸른별 덮개 제작은 원문 첫머리에서 정의한 약칭이지만 연결되지 않는다. 전체의 끝내지 못했다는 별도 부정 절은 관찰/제외 어디에도 없다. 부분 완료 회수와 전체 상태 답은 구별해야 한다.'),
    'AH005': ('spacing_variant', '백운 바람 관측소·풍향계보정이라는 질문의 띄어쓰기와 붙임이 원문의 바람관측소·풍향계 보정과 연결되지 않아 두 실제 완료보고가 대상 연결에서 제외된다.'),
    'AH007': ('conditional_not_observed', '미확인 전언 ER042는 회수했지만 마쳤다면 다음 날 보고서를 내자는 조건부 ER041은 관찰/제외 어디에도 없다. 이 조건문 누락은 확정 완료를 놓친 경우와 다르다.'),
    'AH010': ('particle_alias_and_missing_negative', '날짜 제거 뒤 에가 질문 대상에 남는다. 정의된 돌담 선반 재배치 약칭, 전체 부정, 작업 쪽지의 다른 동작 선택이 각각 연결을 방해한다. 21일까지 마치지 못했다/못했다고 두 부정 절은 관찰/제외 어디에도 없다.'),
    'AH011': ('context_and_repeated_action', '상담에서의 상담이 대상에 남고, 반복 교체 절에서는 실제 업무명 대신 먹이통만 명시 대상으로 잡힌다. 예정 보고와 미확인 전언 모두 제외된다.'),
    'AH012': ('wrong_state_kind', '확정한 건지를 승인 문의로 선택해 state_kind=approved가 된다. 실제 질문은 완료보고 접수설의 확인 여부다. 두 완료 참조는 관찰/제외되지 않는다. 문의 형식 통과만으로 이 속성 선택을 확인할 수 없다.'),
    'AH014': ('missing_negative_question_intent', '교체하지 못한 기록을 상태 필터로 인식하지 않아 question_mode=none, state_kind=null이다. 배경 문장도 대상에 남고 정답 문서의 세 완료 참조는 관찰/제외되지 않는다.'),
    'AH022': ('spacing_alias_and_part', '새벽제분소·원료 표지 변형과 원문 정의 약칭이 연결되지 않는다. 출입구 부분명은 요청 범위로 해석되지 않고 대상에 남는다. 반복 교체의 앞 업무명이 탈락한 관찰과 전체 미완료 절도 제외된다.'),
    'AH025': ('generic_approval_target', '실제 동백 업무명 대신 시행만 대상으로 남는다. AG013의 같은 업무 절은 uncertain으로 사용하지만 AG019의 시행안 승인 절은 시행과의 대상 불일치로 제외된다. 다른 업무 승인 관찰 열 개도 함께 사용된다.'),
    'AH027': ('generic_approval_target', '질문 대상은 시행뿐이다. 정답의 별숲 정비 승인 절에서는 정비가 repair 동작으로 선택되어 명시 대상에서 시행이 빠져 제외된다. 정답 1위와 달리 같은 업무 근거 사용은 0이다.'),
    'AH029': ('alias_and_part_boundary', 'AG004의 가람 난간 도색 약칭은 원문에서 정의되지만 연결되지 않는다. 전체 부정 절에는 요청의 동측 부분명이 없어 제외된다. AG010의 같은 부분은 사용하되 두 구역을 부분명으로 잘못 잡아 수량·전체량·동측을 보존하지 못한다.'),
    'AH039': ('spacing_variant', '초롱 기록 공방·필름상자재포장 변형이 원문의 기록공방·필름 상자 재포장과 연결되지 않아 두 전체 완료 참조가 제외된다.'),
    'AH040': ('missing_negative_question_intent', '교체하지 못한 기록을 상태 필터로 읽지 않아 state_kind=null이다. 배경 문장이 대상에 남으며 전체 미완료 두 절과 정답 문서의 별도 부분 완료 절 모두 관찰/제외되지 않는다.'),
    'AH042': ('residual_particle_target', '5월 7일에도 제거 후 에도가 대상 표현, 에가 대상 단어로 남아 실제 온실길 업무명을 잃는다. 실제 미승인 절은 다른 대상으로 제외된다.'),
    'AH043': ('context_and_repeated_action', '접수 기록을 기준으로의 접수가 업무명에 남고, 반복 교체 절에서 앞 업무명을 잃어 촉각판만 명시 대상으로 남는다. 두 실제 전체 완료보고가 제외된다.'),
    'AH047': ('report_subject_loss', '질문 대상에 에와 완료보고가 남는다. 원문의 부인 문장은 당시 고정 완료 여부는 모른다고 밝혔다라는 뒤 절로 분할되어 업무 주체를 잃고 제외된다. 이는 실제로 불확실한 상태를 답할 참조의 누락이다.'),
    'AH052': ('alias_part_and_relative_time', '원문에 정의된 초롱 상자 재포장 약칭과 흑백편 부분이 연결되지 않는다. 전날 완료/9월 8일 보고에서 수행일 7일을 잇지 못하고 다른 업무의 7일 미승인이 time=contradicted를 만든다. 정답 문서의 전체 마치지 못했다 절도 미관찰이다.'),
    'AH054': ('context_in_target', '검토 메모 당시의 검토·메모가 실제 업무명에 남아 향후 계획과 미확인 전언 두 절 모두 제외된다.'),
    'AH055': ('spacing_alias_particle_part', '야간 선착장·난간도색 변형과 날짜 뒤 에, 동측 부분이 동시에 대상 단어에 남는다. 원문 정의 약칭/전체 상태/다른 문서의 명시 부분 완료가 모두 연결에서 제외된다.'),
    'AH056': ('context_unit_and_report_subject', '접수된 보고를 기준으로가 대상에 남고 일곱 조의 단위도 요청 범위에 보존되지 않는다. 선행 대상이 뒤 보고명에 있는 AG010과 전체 이름이 앞에 있는 AG012 모두 연결에서 제외된다.'),
    'AH059': ('context_alias_and_part', '보고에서의 보고가 대상에 남는다. 원문 정의 은방울 커튼 제작 약칭과 창가 네 폭 부분을 연결하지 못하고, 전체 미완료 대조 절도 제외된다.'),
    'AH065': ('negative_approval_and_empty_target', '승인이 나지 않은을 approved 필터로 뒤집고 날짜 뒤 까지만 대상 표현으로 남겨 대상 단어가 비었다. 실제 백운 미승인 절은 query_target_unresolved로 제외된다.'),
    'AH067': ('spacing_variant', '방염 커튼제작 변형을 방염커튼 제작과 연결하지 못해 실제 인명 보고와 직접 전체 완료 서술을 모두 제외한다.'),
    'AH070': ('spacing_alias_and_part', '치즈 숙성실·선반재배치 변형과 입구 부분이 대상 단어에 섞인다. 8줄 중 입구 2줄도 요청 범위로 읽지 못해 명시 이름·정의 약칭의 부분 완료와 전체 대조 절 모두 제외된다.'),
    'AH071': ('discourse_marker_target', '지금은이 질문 대상 표현, 지금이 유일한 대상 단어가 되어 실제 해솔 업무명을 잃는다. 여덟 편 단위도 요청 범위에서 사라지고 두 전체 완료 참조가 제외된다.'),
}

STATE_NOTES = {
    ('AH004', 'AG027'): '실제 인명 고하린이 뒤에 붙은 9월 12일 보고. 원문은 11일 전체 완료를 보고했다고 확정하지만 파서는 uncertain이다. 이 질문의 정답은 8일 상태라 이 문서는 비정답이다.',
    ('AH013', 'AG027'): '같은 ER105를 보고자 이름 질문에서 다시 사용한 관찰이다. 원문은 보고자 고하린을 명시한다. 10건 중 이 원문은 두 질문에서 반복된다.',
    ('AH025', 'AG013'): '시행 승인이 내려졌다는 명시 승인 서술을 uncertain으로 읽는다. 요청 필터 충족도 supported에서 unknown이 된다.',
    ('AH034', 'AG014'): '7월 7일까지 승인이 없었다는 확정 미승인 기간을 uncertain으로 읽는다. 3일 승인 여부 질문을 뒷받침한다.',
    ('AH034', 'AG019'): '7월 3일 승인이 나지 않았다는 명시 부정을 uncertain으로 읽는다.',
    ('AH037', 'AG016'): '전체 완료보고가 도서관에 7월 14일 접수됐다는 실제 수령 사실이다. 닫힌 보고 장소 문법 밖의 도서관에와 연관된 미지원 경로로 보인다.',
    ('AH037', 'AG018'): '전체 완료보고가 실제로 들어왔다는 실제 접수를 uncertain으로 읽는다. 원문 자체의 불확실성이 아니다.',
    ('AH050', 'AG002'): '시행 승인이 나지 않은 상태였다는 명시 미승인을 uncertain으로 읽는다. 질문은 3일 미승인 사유라 7일 상태만 적힌 이 문서는 비정답이다.',
    ('AH057', 'AG011'): '시행 승인이 있었다고 적었다는 확정 기록을 uncertain으로 읽는다.',
    ('AH069', 'AG015'): '공방 방문을 맡은 전우림이라는 수식된 인명 보고자가 붙은 실제 완료보고다. 수행일 11일과 보고일 12일을 함께 명시한다.',
}

RANK_NOTES = {
    'AH035': '실제 20일 다섯 면 정비 쪽지 AG018은 time=unknown이다. 20일 전체 완료 뒤 보고하려는 일정안 AG017은 time=supported를 받아 앞선다. 질문 대상에 추가 쪽지/몇 면이 남아 실제 근거도 제외된다. 예정 표현이 state=done으로 승격된 결과는 아니며 시간 점수와 연결 누락의 결합이다.',
    'AH037': 'AG016·AG018의 실제 전체 완료보고를 모두 uncertain/unknown으로 읽으므로, 보고할 수 있을지 묻는 AG014와 같은 상태 등급이 된다. AG014의 고유 단어 일치 11개가 AG016의 9개보다 많아 앞선다. hypothetical 문장을 완료로 확정한 것은 아니다.',
    'AH046': '명시 상태/숫자 날짜 조건을 잡지 않아 모든 후보의 상태·시간이 unknown이다. AG003·AG004·AG005·AG011이 5.333333333333333으로 공동 최고점이고 정답 AG004는 2위다. AG003은 월포 승인 날짜와 다른 업무 완료보고만 담는다. 보고일/작성일의 역할을 구분하지 못하는 동점 실패다.',
    'AH052': 'AG032의 전날 수행과 8일 보고, 정의된 약칭 및 흑백편 범위를 연결하지 못한다. 관련없는 백운 7일 미승인이 해당 문서 time=contradicted를 만들고, AG026의 다른 업무 7일 언급은 supported를 받아 정답이 4위로 밀린다. 문서 차원의 날짜 일치를 사건의 업무·날짜 역할과 결합하지 못한다.',
    'AH058': '정답 AG024의 두 줄/7월 20일 작업 쪽지 날짜가 저장된 시간 근거에서 누락되어 time=contradicted다. 다른 업무 별숲의 20일 정비를 담은 AG018은 supported로 1위다. 상태 근거가 없는 직접 사실 질문에서 문서 차원의 시간 등급이 더 많은 어휘 일치(AG024 10 대 AG018 8)를 앞선다.',
}

FORM_NOTES = {
    'AH014': '교체하지 못한을 완료 부정 필터로 읽지 못해 none/null이 된다.',
    'AH040': '같은 교체하지 못한 구문을 완료 부정 필터로 읽지 못해 none/null이 된다.',
    'AH065': '승인이 나지 않은을 미승인 대신 approved 필터로 읽는다.',
}


def main():
    outputs = [OUT / 'post-evaluation-semantic-review.json', OUT / 'post-evaluation-semantic-review.md']
    if any(p.exists() for p in outputs):
        raise FileExistsError('Preserve prior semantic reports; refusing to overwrite.')
    relative_inputs = [
        'holdout/authoring/documents-raw.json', 'holdout/authoring/queries-reviewed.json',
        'holdout/authoring/evidence-catalog-reviewed.json', 'holdout/authoring/task-focus-reviewed.json',
        'holdout/authoring/QA-NOTES.md', 'holdout/authoring/qa-adjudications.json',
        'holdout/authoring/qa-closeout.json', 'holdout/authoring/qa-preflight-01.json',
        'holdout/authoring/qa-preflight-02.json', 'holdout/authoring/gold-review.json',
        'reports/holdout-01/summary.json', 'reports/holdout-01/paired-results.jsonl',
        'reports/holdout-01/evidence-audit.json', 'reports/saved-result-diagnostics.json',
        'reports/dev-02/summary.json', 'reports/dev-02/paired-results.jsonl',
        'reports/dev-02/evidence-audit.json', 'dev/bundle/assets/documents.json',
        'reports/development-regression-cases.json', 'DEVELOPMENT.md', 'IMPLEMENTATION.md',
        'reports/post-run-audit-01.json', 'reports/post-run-audit-01-completion.json',
        'service/doc_service/search_scope.py', 'service/doc_service/search_focus.py',
        'service/doc_service/search_intent.py', 'evidence_validation.py',
    ]
    input_paths = {r: ROOT / r for r in relative_inputs}
    for name in ('summary.json', 'paired-results.jsonl', 'evidence-audit.json'):
        input_paths['../2026-11-14-01/reports/holdout-01/' + name] = BASE / 'reports/holdout-01' / name
    before_hashes = {name: sha(path) for name, path in input_paths.items()}

    paired_list = rows(ROOT / 'reports/holdout-01/paired-results.jsonl')
    paired = {r['task_id']: r for r in paired_list}
    source = {r['doc_id']: r for r in read(ROOT / 'holdout/authoring/documents-raw.json')['documents']}
    catalog = read(ROOT / 'holdout/authoring/evidence-catalog-reviewed.json')
    refs = {e['evidence_id']: e for e in catalog['entries']}
    focus = {r['task_id']: r for r in read(ROOT / 'holdout/authoring/task-focus-reviewed.json')['rows']}
    queries = {r['task_id']: r for r in read(ROOT / 'holdout/authoring/queries-reviewed.json')['rows']}
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    audit = read(ROOT / 'reports/holdout-01/evidence-audit.json')
    diag = read(ROOT / 'reports/saved-result-diagnostics.json')
    hdiag = diag['datasets']['holdout']
    devdiag = diag['datasets']['dev']
    details = {d['task_id']: d for d in audit['details']}
    applicable = [d for d in audit['details'] if d['status'] == 'applicable']
    used = [(d['task_id'], u) for d in applicable for u in d['used_evidence']]
    verified_anchors = []
    for e in refs.values():
        occurrence_count = source[e['doc_id']]['text'].count(e['quote'])
        assert occurrence_count == 1, e['evidence_id']
        verified_anchors.append({'evidence_id': e['evidence_id'], 'doc_id': e['doc_id'], 'exact_source_occurrences': occurrence_count})
    for t, u in used:
        assert canon(u['clause']) in canon(source[u['doc_id']]['text']), (t, u['doc_id'])
    assert len(paired) == 72 and len(source) == 36 and len(refs) == 144
    assert all(paired[t]['query'] == queries[t]['query'] and paired[t]['accepted_document_ids'] == queries[t]['accepted_document_ids'] for t in paired)

    # Reconcile saved flags/ranks; do not call any search or metric evaluator.
    arms = {}
    answerable = [r for r in paired_list if r['answerability'] == 'answerable']
    unanswerable = [r for r in paired_list if r['answerability'] == 'unanswerable']
    for arm in ('body', 'metadata', 'improved'):
        result = {'hit1_correct': sum(r[arm]['hit1'] for r in answerable),
                  'hit3_correct': sum(r[arm]['hit3'] for r in answerable),
                  'false_positive': sum(r[arm]['false_positive'] for r in unanswerable),
                  'execution_failures': sum(not r[arm]['execution_ok'] for r in paired_list),
                  'answerable_denominator': len(answerable), 'unanswerable_denominator': len(unanswerable)}
        for key in ('hit1_correct', 'hit3_correct', 'false_positive', 'execution_failures'):
            assert result[key] == summary['arms'][arm][key]
        arms[arm] = result
    assert [arms[a]['hit1_correct'] for a in arms] == [34, 32, 47]
    assert [arms[a]['hit3_correct'] for a in arms] == [55, 51, 57]
    assert all(arms[a]['false_positive'] == 12 for a in arms)

    aggregate_keys = {'used_evidence_counts': 'status', 'polarity_counts': 'polarity',
                      'scope_counts': 'claim_scope_check', 'requirement_fit_counts': 'requirement_check'}
    reconciled = {}
    for label, field in aggregate_keys.items():
        c = Counter(u[field] if field == 'status' else u[field]['status'] for _, u in used)
        assert all(c.get(k, 0) == v for k, v in audit[label].items()), label
        reconciled[label] = dict(c)
    basis = dict(Counter(d['basis'] for d in applicable))
    assert basis == {'labelled_state_question': 41, 'returned_state_evidence': 7}
    assert len(used) == 93
    wrong = [(t, u) for t, u in used if u['status'] == 'wrong_target']
    state_bad = [(t, u) for t, u in used if u['polarity']['status'] == 'mismatched']
    fit_bad = [(t, u) for t, u in used if u['requirement_check']['status'] == 'mismatched']
    scope_bad = [(t, u) for t, u in used if u['claim_scope_check']['status'] == 'mismatched']
    assert len(wrong) == 37 and len(state_bad) == 10 and len(fit_bad) == 3 and len(scope_bad) == 8
    assert {(t, u['doc_id']) for t, u in state_bad} == set(STATE_NOTES)
    assert all(u['declared_states'] == ['uncertain'] for _, u in state_bad)
    assert all(u['requirement_check']['expected_status'] == 'supported' and u['requirement_check']['actual_status'] == 'unknown' for _, u in fit_bad)

    # The existing diagnostic cohort is independently enumerated from frozen
    # labels/catalog, then its stored stages are counted without re-running it.
    cohort_ids = {t for t, q in queries.items() if q['question_form'] != 'other'}
    expected_pairs = set()
    for t in cohort_ids:
        action = 'approval' if queries[t]['question_form'].startswith('approval_') else 'completion'
        for e in refs.values():
            if e['doc_id'] in queries[t]['accepted_document_ids'] and e['business_id'] == focus[t]['business_id'] and e['action'] == action:
                expected_pairs.add((t, e['evidence_id']))
    assert expected_pairs == {(r['task_id'], r['evidence_id']) for r in hdiag['references']}
    assert len(expected_pairs) == 74 and len({t for t, _ in expected_pairs}) == 36
    stages = Counter(r['stage'] for r in hdiag['references'])
    assert stages == {'used_verified_business': 20, 'excluded_at_binding': 41, 'not_observed_or_excluded': 13}
    per_task = []
    for t in sorted({t for t, _ in expected_pairs}):
        tr = [r for r in hdiag['references'] if r['task_id'] == t]
        used_count = sum(r['stage'] == 'used_verified_business' for r in tr)
        if used_count != len(tr):
            cause, note = MISS_NOTES[t]
        else:
            cause, note = None, '모든 참조를 같은 업무로 회수했다는 뜻이다. 상태·범위·조건의 정확성은 별도로 확인해야 한다.'
        per_task.append({'task_id': t, 'query': queries[t]['query'], 'gold': queries[t]['accepted_document_ids'],
                         'gold_rationale': queries[t]['gold_rationale'], 'reference_count': len(tr),
                         'used_verified_business': used_count, 'excluded_at_binding': sum(r['stage'] == 'excluded_at_binding' for r in tr),
                         'not_observed_or_excluded': sum(r['stage'] == 'not_observed_or_excluded' for r in tr),
                         'primary_failure_type': cause, 'source_based_diagnosis': note,
                         'constraints': tr[0]['constraints'],
                         'references': [{'evidence_id': r['evidence_id'], 'doc_id': r['doc_id'], 'stage': r['stage'],
                                         'reference': refs[r['evidence_id']], 'observed': r['observed'],
                                         'excluded': r['excluded'],
                                         'verified_used_checks': [{'polarity': u['polarity'], 'scope': u['claim_scope_check'], 'fit': u['requirement_check']} for u in r['verified_used']]}
                                        for r in tr]})
    uncovered = [x for x in per_task if x['used_verified_business'] < x['reference_count']]
    assert {x['task_id'] for x in uncovered} == set(MISS_NOTES)
    assert sum(x['used_verified_business'] > 0 for x in per_task) == 13
    assert sum(x['used_verified_business'] == 0 for x in per_task) == 23
    assert len(uncovered) == 26
    twenty_checks = [u for r in hdiag['references'] if r['stage'] == 'used_verified_business' for u in r['verified_used']]
    assert len(twenty_checks) == 20

    wrong_tasks = []
    for t in sorted({t for t, _ in wrong}):
        e = paired[t]['improved']['candidate_explanations']
        c = next(iter(e.values()))['query_constraints']
        assert c['target_terms'] == ['시행'] and c['action'] is None
        wrong_tasks.append({'task_id': t, 'query': paired[t]['query'], 'gold': paired[t]['accepted_document_ids'],
                            'rank': paired[t]['improved']['rank'], 'query_constraints': c,
                            'counts': details[t]['counts'], 'source_based_diagnosis': '상태 수식 앞의 시행만 대상으로 남아 다른 업무의 시행 승인도 같은 대상처럼 사용한다. 정답 순위 성공은 이 잘못된 연결을 면제하지 않는다.',
                            'all_used_evidence': details[t]['used_evidence']})
    assert [d['counts']['wrong_target'] for d in wrong_tasks] == [9, 10, 11, 7]

    state_reviews = []
    for t, u in state_bad:
        state_reviews.append({'task_id': t, 'query': paired[t]['query'], **u,
                              'source_references': [refs[e] for e in u['matched_evidence_ids']],
                              'source_based_diagnosis': STATE_NOTES[(t, u['doc_id'])]})
    extra_source_errors = []
    for t, u in scope_bad:
        if (t, u['doc_id']) in [('AH019', 'AG021'), ('AH072', 'AG003')]:
            extra_source_errors.append({'task_id': t, **u, 'source_references': [refs[e] for e in u['matched_evidence_ids']],
                                        'source_based_diagnosis': '원문은 명시적으로 실제 전체 완료를 보고했다고 말한다. uncertain은 파서의 미지원 보고자 구문이다. 공식 상태 불일치 집계에는 범위 미검증 때문에 들어가지 않으므로 별도 원문 관찰로만 기록한다.'})
    assert len(extra_source_errors) == 2

    losses = [r['task_id'] for r in answerable if r['body']['hit1'] and not r['improved']['hit1']]
    assert set(losses) == set(RANK_NOTES)
    rank_reviews = []
    for t in losses:
        row = paired[t]
        top = row['improved']['response']['data']['results'][0]['doc_id']
        cases = []
        for doc in dict.fromkeys([top] + row['accepted_document_ids']):
            e = row['improved']['candidate_explanations'][doc]
            cases.append({'doc_id': doc, 'is_gold': doc in row['accepted_document_ids'], 'source_text': source[doc]['text'],
                          'score': e['score'], 'lexical_unique_matches': e['lexical_unique_matches'],
                          'state_status': e['state']['status'], 'time': e['time'], 'target_evidence': e['target_evidence']})
        rank_reviews.append({'task_id': t, 'query': row['query'], 'gold': row['accepted_document_ids'],
                             'gold_rationale': row['gold_rationale'], 'ranks': {a: row[a]['rank'] for a in arms},
                             'top_tie_ids': row['improved']['top_tie_ids'],
                             'constraints': next(iter(row['improved']['candidate_explanations'].values()))['query_constraints'],
                             'source_based_diagnosis': RANK_NOTES[t], 'documents': cases})

    sem = summary['semantic_diagnostics']
    form_errors = [{**x, 'source_based_diagnosis': FORM_NOTES[x['task_id']]} for x in sem['details'] if not x['form_correct']]
    assert len(form_errors) == 3 and sem['form_correct'] == 38 and sem['form_total'] == 41
    a12 = next(x for x in sem['details'] if x['task_id'] == 'AH012')
    assert a12['form_correct'] and a12['actual'][0]['state_kind'] == 'approved'

    actual_audit = read(ROOT / 'reports/post-run-audit-01.json')
    completion = read(ROOT / 'reports/post-run-audit-01-completion.json')
    assert actual_audit['passed'] and actual_audit['checks'] == 22706 and not actual_audit['failures']
    assert completion['exit_code'] == 0 and completion['report_sha256'] == before_hashes['reports/post-run-audit-01.json']
    qa = read(ROOT / 'holdout/authoring/qa-adjudications.json')
    for adj in qa['adjudications'] + qa['structural_corrections']:
        for q in adj['source_quotes']:
            assert q['quote'] in source[q['doc_id']]['text']

    dev_source = {d['doc_id']: d['expected_text'] for d in read(ROOT / 'dev/bundle/assets/documents.json')}
    dev_audit = read(ROOT / 'reports/dev-02/evidence-audit.json')
    dev_errors = [{'task_id': d['task_id'], **u} for d in dev_audit['details'] for u in d.get('used_evidence', []) if u['polarity']['status'] == 'mismatched']
    assert len(dev_errors) == 6
    for u in dev_errors:
        assert canon(u['clause']) in canon(dev_source[u['doc_id']])
    fixed = read(ROOT / 'reports/development-regression-cases.json')
    dev_fixed = {period: [x for x in fixed[period]['cases'] if (x['task_id'], x['doc_id']) in [('AF024', 'AE010'), ('AF026', 'AE016'), ('AF064', 'AE034')]] for period in ('before', 'after')}
    for x in dev_fixed['after']:
        assert not x['is_gold_document']
        assert all(u['polarity']['status'] == 'matched' for u in x['used_reference_checks'])
        for u in x['used_reference_checks']:
            assert canon(u['clause']) in canon(dev_source[u['doc_id']])

    after_hashes = {name: sha(path) for name, path in input_paths.items()}
    assert before_hashes == after_hashes
    data = {
        'status': 'completed_saved_output_review', 'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'reviewer': 'independent recall15_semantic subagent',
        'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'evaluator_calls': 0, 'test_runs': 0,
        'writes': ['reports/post-evaluation-semantic-review.py', 'reports/post-evaluation-semantic-review.json', 'reports/post-evaluation-semantic-review.md'],
        'method': 'Read frozen saved outputs and raw fictional source statements. Reaggregate stored flags and evidence checks, verify exact source anchors, and manually assess every wrong-target task, every audited state/fit/scope mismatch, all 74 labelled gold-reference occurrences, and all five body-to-improved Hit@1 losses. No service, score, search, validator, or auditor execution. This is not a second blind gold adjudication.',
        'saved_input_sha256': before_hashes, 'saved_inputs_unchanged_during_review': before_hashes == after_hashes,
        'generator_sha256': sha(Path(__file__)),
        'conclusion': '이번 독립 가상 평가의 순위는 개선됐지만 근거 의미 해석은 미완성이다. 정답 1위 네 질문에서도 다른 업무 근거가 37회 사용됐고, 실제 확정 원문이 uncertain으로 내려가며, 같은 업무 정답 참조 74쌍 중 20쌍만 사용됐다. 감사 통과는 기록의 일치와 실행 무결성으로 해석해야 한다.',
        'covered_scope': {'paired_tasks': 72, 'documents': 36, 'catalog_exact_source_anchors': 144,
                          'used_observation_source_anchors': 93, 'broad_applicable_tasks': 48,
                          'labelled_state_tasks': 41, 'labelled_tasks_with_gold_references': 36,
                          'labelled_gold_reference_occurrences': 74, 'incomplete_reference_tasks_manually_diagnosed': 26,
                          'wrong_target_tasks': 4, 'audited_state_mismatch_observations': 10,
                          'audited_fit_mismatch_observations': 3, 'audited_scope_mismatch_observations': 8,
                          'body_to_improved_hit1_losses': 5, 'all_864_gold_decisions_re_adjudicated': False},
        'trial': {'actual_holdout_runs_per_arm': 1, 'ranking': arms, 'pairs': summary['pairs'],
                  'top_tie_count_improved': 16, 'ranking_metric_denominator': '60 answerable tasks; false positives use 12 unanswerable tasks. This is document retrieval, not answer generation or entailment.'},
        'verified_counts': {'broad_basis': basis, 'used_observations': 93, **reconciled,
                            'requested_scope_status_counts': audit['requested_scope_status_counts'],
                            'strict_labelled_reference_cohort': {'tasks': 36, 'occurrences': 74, 'stages': dict(stages),
                                                                 'tasks_with_any_verified_business_reference': 13,
                                                                 'tasks_with_none': 23, 'tasks_with_all': 10, 'tasks_with_some': 3,
                                                                 'among_20_business_used_state_checks': dict(Counter(u['polarity']['status'] for u in twenty_checks)),
                                                                 'among_20_business_used_scope_checks': dict(Counter(u['claim_scope_check']['status'] for u in twenty_checks))},
                            'state_unavailable_decomposition': {'wrong_business': 37, 'completion_scope_mismatch': 8},
                            'form': {'correct': 38, 'total': 41}, 'filter_gold_supported_tasks': 5,
                            'filter_gold_all_unknown_tasks': 13, 'filter_total': 18,
                            'designated_wrong_target_supported': 3, 'designated_wrong_target_checked': 12},
        'denominator_notes': [
            '93 observations are deduplicated within each task/document/clause across explanation channels, but the same source fact may recur in different tasks. They cover all candidate explanations, not just the top result.',
            '48 applicable tasks = 41 prelabelled state questions + 7 other-form tasks with returned state evidence. The 7 latter tasks contribute 19 observations. Do not compare 19/43 broad gold-correct tasks with 13/36 labelled-cohort recall as if the cohort were identical.',
            'The 74 denominator is task/reference occurrences: same business and action in accepted documents. It includes partial/whole contrasts and different-date facts in those documents, not only individually answer-satisfying claims. 20/74 is business-linked use, not fully correct semantics.',
            '41 binding exclusions and 13 unobserved references are not missing documents. Every answerable task retrieved an accepted document in every arm; missing reference means its saved semantic observation was not used.',
            'Among 20 business-used references, only 11 audited state checks match; 6 mismatch and 3 are unavailable. Scope checks are 3 matched, 3 mismatched and 14 approval/not-applicable. Inquiry unknown/unknown fit matches do not prove a positive completed/approved answer.',
            '45 unavailable state/fit checks have source anchors: 37 belong to another business and 8 have an unverified completion scope. The generic validator reason source_or_business_not_verified also covers that scope gate.',
            'The official 10 state mismatches represent 9 distinct source references because ER105 is used by AH004 and AH013. The two extra source-level errors behind scope gating remain separate from the official total.',
            'Form correctness checks inquiry/filter mode and requested state; AH012 demonstrates that it does not certify the approval/completion state_kind.',
            'Broad gold_no_evidence_tasks=23 and labelled tasks_with_no_verified_gold_reference=23 happen to have the same number but are different predicates/cohorts.',
        ],
        'wrong_target_reviews': wrong_tasks,
        'state_mismatch_reviews': state_reviews,
        'fit_mismatch_reviews': [{'task_id': t, **u} for t, u in fit_bad],
        'scope_mismatch_reviews': [{'task_id': t, **u, 'source_references': [refs[e] for e in u['matched_evidence_ids']]} for t, u in scope_bad],
        'additional_source_state_errors_excluded_by_scope_gate': extra_source_errors,
        'form_errors': form_errors, 'form_metric_blind_spot_AH012': a12,
        'all_labelled_reference_tasks': per_task,
        'ranking_loss_reviews': rank_reviews,
        'development': {'scope': 'Same prior holdout promoted to development; this is reuse, not independent generalization evidence.',
                        'before': diag['development_before_after']['before'], 'after': diag['development_before_after']['after'],
                        'after_reference_coverage': devdiag['coverage'],
                        'newly_exposed_state_mismatches': dev_errors,
                        'fixed_three_prior_non_gold_cases': dev_fixed,
                        'interpretation': 'Development improves Hit@1 50→55 and Hit@3 56→60, and business-reference use 7/34→26/34. The three prior observed state errors now match source claims, but all three are non-gold for their questions. Six actual source state errors remain in dev-02; do not equate parser unknown with uncertain source.'},
        'qa_context': {'semantic_adjudications': qa['adjudications'], 'structural_corrections': qa['structural_corrections'],
                       'preflight_results': qa['preflight_results'],
                       'reviewer_assessment': '두 날짜 보정은 원문의 명시적인 기한까지 부정 표현으로 뒷받침된다. 이후 양성 상태를 임의로 과거에 적용한 것이 아니다. 첫 preflight 실패와 그 뒤 AH010 distractor 수정은 평가 동결 전에 보존된 별개 사건이다. 이번 검토는 정답이나 원문을 바꾸지 않는다.'},
        'audit_integrity_separate_from_semantics': {'actual_attempt': 1, 'passed': actual_audit['passed'],
                                                  'checks': actual_audit['checks'], 'failures': len(actual_audit['failures']),
                                                  'exit_code': completion['exit_code'], 'source': 'reports/post-run-audit-01.json',
                                                  'completed_at_utc': actual_audit['completed_at_utc'],
                                                  'meaning': '저장 기록·해시·실행 수·제한된 독립 집계의 일치. 검색 또는 의미 해석 완성의 증명이 아니다.'},
        'remaining_work': [
            '이번 holdout을 개발 자료로 명시적으로 전환한 다음, 날짜/시행/지금/자료 위치가 실제 업무 이름을 대신하지 않도록 질문 대상과 상태 종류를 별도 검증한다.',
            '원문에서 정의한 약칭과 띄어쓰기 변형을 연결하고, 반복 동작의 앞 업무명/보고 주체/상속 관계를 보존한다. 임의 별칭이나 다른 업무를 합치지 않는 반례가 필요하다.',
            '실제 인명·수식 보고자·보고 장소·접수 구문 및 승인 부정/양성 서술을 확대하되 예정·조건·부인·미확인 경계는 유지한다.',
            '가닥·편·조·구역 등 단위, 자유 부분명과 수량/전체량을 보존한다. 질문 범위·인용 범위·상태·조건 충족을 따로 검증한다.',
            '수행일/보고일/작성일/기한/전날을 업무별 사건에 묶고 다른 업무의 날짜가 시간 적합도를 대신하지 못하게 한다.',
            '정보형 질문과 동점, 무정답 보류를 별도 개선하고 새 독립 자료로 평가한다. 이번 12/12 거짓 양성은 해결되지 않았다.',
        ],
        'limits': [
            'Synthetic Korean source records, 36 documents/72 tasks, one actual trial per arm; no claim about unrestricted language, real-world users, statistical significance, throughput, or latency stability.',
            'Source review evaluates what the fictional records assert, not whether events occurred in the external world.',
            'No second independent blind authoring or full 864-pair semantic adjudication was performed here; recorded QA provenance is not proof of OS-level isolation or all rationale truth.',
            'Root-cause labels infer parser failure mechanisms from preserved constraints/explanations and bounded source-code inspection. No counterfactual patch or rerun was used to prove repair.',
            'New holdout findings were documented only. No source, labels, gold, validators, scoring rules, service code, previous outputs, or old run artifacts were changed.',
        ],
        'source_anchor_checks': verified_anchors,
    }

    # Compact readable report; the JSON carries every source/ref/candidate record.
    md = [
        '# 저장 결과의 독립 의미 검토', '',
        '이번 새 가상 평가에서는 개선 검색의 정답 1위가 **47/60**으로 본문 34/60, 기존 메타데이터 32/60보다 높았다. 그러나 **의미 해석은 미완성**이다. 정답 1위인 네 질문에서 다른 업무 근거 37개가 사용됐고, 상태 질문의 정답 참조 74쌍 중 같은 업무로 사용한 것은 20쌍이다. 실제 확정 원문을 uncertain으로 읽는 오류도 남았다.', '',
        '이 검토는 저장된 출력과 원문만 읽었다. 서비스·검색·점수 계산·평가기·시험·감사 재실행은 모두 0회다. 평가 후 코드·정답·원문은 수정하지 않았다. 전체 입력 SHA-256, 인용과 판정은 [JSON](post-evaluation-semantic-review.json), 생성/검증 절차는 [저장 파일 전용 도구](post-evaluation-semantic-review.py)에 있다.', '',
        '## 순위와 의미의 분모', '',
        '| 검색 | 정답 1위 / 60 | 상위 3개 / 60 | 무정답인데 결과 반환 / 12 |',
        '| --- | ---: | ---: | ---: |',
    ]
    for a, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선')]:
        md.append(f'| {label} | {arms[a]["hit1_correct"]} | {arms[a]["hit3_correct"]} | {arms[a]["false_positive"]} |')
    md += [
        '', '각 방식의 실제 holdout 실행은 1회다. 본문 대비 1위 개선 18건·악화 5건이며, 세 방식 모두 정답 있는 60질문의 허용 문서를 결과 어딘가에 포함했다. 이는 정답 문서 검색이며 생성 답변·시간 추론·근거 정확성은 별개다. 개선 검색 16질문에는 최고점 동점이 있었다.', '',
        '| 의미 검사 축 | 확인된 집계 |', '| --- | --- |',
        '| 적용 질문 | 48 = 사전 상태 질문 41 + 다른 형식에서 실제 상태 근거 반환 7 |',
        '| 사용 관찰 | 93 = 같은 업무 56 + 다른 업무 37 |',
        '| 상태 | 일치 38 · 불일치 10 · 검증 불가 45 |',
        '| 완료 인용 범위 | 일치 14 · 불일치 8 · 승인이라 제외 71 |',
        '| 요청 범위 | 일치 14 · 불일치 12 · 해당 없음 22 |',
        '| 질문 조건 충족 판정 | 일치 28 · 불일치 3 · 검증 불가 45 · 다른 질문 형식 17 |',
        '| 상태 질문 형식 | 38/41; 형식 통과가 상태 속성까지 확인하지는 않음 |',
        '| 완료/승인 필터 | 18질문 중 정답 문서가 supported인 질문 5, 모두 unknown인 질문 13 |',
        '', '93개는 모든 후보 문서 설명의 사용 절을 질문·문서별로 중복 제거한 관찰이다. 같은 원문은 다른 질문에서 다시 셀 수 있다. 검증 불가 45개는 **다른 업무 37 + 완료 범위 불일치 8**이다. 원문이 없다는 뜻이 아니다. 문의의 unknown/unknown 일치는 긍정 완료·승인 답의 성공도 아니다.', '',
        '## 다른 업무의 근거를 사용한 네 질문', '',
        '네 질문 모두 실제 업무명 대신 **시행**만 대상으로 남고 동작은 null이었다. 원문에서 다른 업무임이 명시된 승인도 같은 대상처럼 사용된다. 네 질문 모두 정답 문서 1위이므로 순위 수치만 보면 이 실패가 가려진다.', '',
        '| 질문 | 같은 업무 / 다른 업무 관찰 | 원문·출력 확인 |', '| --- | ---: | --- |',
    ]
    summaries = {
        'AH006': '해솔 승인 요청에 다래·월포·가람·온실길 승인/미승인까지 사용. 정답 AG007에서는 다른 업무의 미승인이 문서 상태를 unknown으로 만들기도 한다.',
        'AH025': '동백 요청에 은방울·누리마루·파란마루·돌담 사용. 같은 동백 AG013의 내려졌다는 uncertain, AG019의 시행안 승인은 제외.',
        'AH027': '별숲 승인 요청에서 같은 업무 사용 0. 정답 AG015의 누리마루 승인만 사용하고 별숲 승인 절은 제외. AG021 돌담 승인을 supported로 판정.',
        'AH028': '소리재 승인 요청에 푸른별·초롱·백운 사용. AG027에서는 백운 주체가 떨어진 9월 10일 시행 승인을 받았다 절도 supported.',
    }
    for x in wrong_tasks:
        c = x['counts']
        md.append(f'| {x["task_id"]} | {c["correct_target"]} / {c["wrong_target"]} | {summaries[x["task_id"]]} |')
    md += [
        '', '지정된 혼동 문서 검사에서도 AH025/AG015, AH027/AG021, AH028/AG027 세 건이 supported였다(검사 12건). 같은 문서 안에 정답 업무가 있더라도 다른 업무 인용을 질문의 지지 근거로 삼을 수 없다.', '',
        '## 원문이 확정인데 uncertain으로 읽힌 상태 오류', '',
        '공식 불일치 10관찰은 모두 uncertain으로 낮춘 경우다. 완료 5관찰·승인 5관찰이며 원문 참조는 9개다(ER105를 두 질문에서 사용). 지원하지 못한 구문을 원문의 불확실성으로 해석하면 안 된다.', '',
        '| 질문 / 문서 / 참조 | 원문 상태 | 확인한 구문과 영향 |', '| --- | --- | --- |',
    ]
    for x in state_reviews:
        md.append(f'| {x["task_id"]} / {x["doc_id"]} / {",".join(x["matched_evidence_ids"])} | {"/".join(x["polarity"]["reference_states"])} | {x["source_based_diagnosis"]} |')
    md += [
        '', '조건 충족 불일치 3개는 **AH025/AG013, AH037/AG016·AG018**이며 모두 원문상 supported인 조건을 unknown으로 읽었다. 승인/완료 문의의 나머지 상태 오류는 fit가 unknown/unknown으로 일치할 수 있으므로 두 축을 합치지 않는다.', '',
        '범위 검증 때문에 공식 상태 검사에서 제외된 8관찰도 원문을 읽었다. 이 중 **AH019/AG021/ER081**의 바다작업지원실 보고와 **AH072/AG003/ER009**의 서한결 보고 역시 실제 완료인데 uncertain이다. 이는 공식 10개를 바꾸지 않는 **추가 원문 관찰 2개**다. 나머지 여섯 관찰의 상태 단어는 원문과 맞더라도 수량·전체량·부분명 손실 때문에 범위까지 맞는 근거로 인정할 수 없다.', '',
        '범위 오류는 AH007의 출입구 세 장, AH019의 열 가닥, AH029의 동측 두 구역, AH072의 여덟 편에 나타났다. 두 구역을 부분명으로 읽거나 전체만 남겨 수량/단위가 없어지는 형태다. 상세 8관찰은 JSON에 모두 보존했다.', '',
        '## 정답 참조 회수와 미회수 전체 범위', '',
        '**사전 상태 질문 중 정답 참조가 있는 36질문/74질문·참조쌍**을 전부 확인했다. 사용 20, 연결 단계 제외 41, 관찰·제외 양쪽 없음 13이다. 적어도 하나 사용 13질문, 전혀 사용하지 않음 23질문, 전부 사용 10질문, 일부 사용 3질문이다.', '',
        '이 74쌍은 허용 정답 문서에 있는 같은 업무·같은 속성의 참조다. 일부 완료와 전체 미완료, 다른 날짜의 대조 사실도 포함하므로 각각 독립적인 정답 지지 사실 74개라는 뜻은 아니다. 사용 20개 중 상태는 일치 11·불일치 6·검증 불가 3이며, 완료 범위는 일치 3·불일치 3·승인 제외 14다. 따라서 업무 연결 20/74를 완전한 의미 정확도로 표현할 수 없다.', '',
        '아래 26질문이 미회수 54쌍을 모두 포함한다. 괄호 수는 사용 / 연결 제외 / 미관찰이다. 인용 전문과 대상/상태/범위 출력은 JSON의 all_labelled_reference_tasks에 36질문 모두 들어 있다.', '',
        '| 질문 | 사용 / 제외 / 미관찰 | 원문과 저장 출력에 따른 원인 |', '| --- | ---: | --- |',
    ]
    for x in uncovered:
        md.append(f'| {x["task_id"]} | {x["used_verified_business"]} / {x["excluded_at_binding"]} / {x["not_observed_or_excluded"]} | {x["source_based_diagnosis"]} |')
    md += [
        '', '미관찰 13쌍은 구분해야 한다. AH014·AH040의 상태 종류 null 때문에 6쌍, AH012의 승인 종류 오선택 때문에 2쌍, 끝내지/마치지 못했다 계열 미관찰 4쌍(AH004 1, AH010 2, AH052 1), 조건부 마쳤다면 1쌍(AH007)이다. 조건부/미확인 참조의 회수는 그것을 실제 완료로 승격하는 일이 아니다.', '',
        '## 질문 형식과 형식 지표의 한계', '',
        '공식 형식 오류는 AH014·AH040의 교체하지 못한 필터 누락과 AH065의 승인이 나지 않은을 approved로 읽은 오류다. 추가로 AH012는 문의 모드/상태 요구 없음은 맞아 형식 검사에 통과하지만, 확정한 건지를 승인 종류로 읽는다. 실제로는 완료보고 접수설 확인 질문이므로 두 완료 참조가 전혀 처리되지 않는다. **38/41은 전체 의도 이해 정확도가 아니다.**', '',
        '## 본문보다 정답 1위가 나빠진 다섯 질문', '',
        '| 질문 | 본문 → 개선 정답 순위 | 원문·저장 점수의 설명 |', '| --- | ---: | --- |',
    ]
    for x in rank_reviews:
        md.append(f'| {x["task_id"]} | {x["ranks"]["body"]} → {x["ranks"]["improved"]} | {x["source_based_diagnosis"]} |')
    md += [
        '', '이는 저장된 점수·대상·시간 증거에서 확인한 실패 경로다. 원인별 패치를 적용해 반사실 비교를 재실행한 결과는 아니다. 특히 시간 출력 자체가 explicit_time_mentions_not_full_event_chronology라고 경계를 표시한다.', '',
        '## 개발 결과와 QA·감사를 분리한 해석', '',
        '직전 평가 자료를 개발용으로 전환한 동일 자료에서는 개선 검색이 1위 50→55/60, 상위 3개 56→60/60으로 바뀌었고 같은 업무 참조는 7→26/34로 늘었다. 이 결과는 재사용한 개발 자료의 성과다. 직전 오류 AF024/AE010, AF026/AE016, AF064/AE034는 이번 저장 출력에서 원문 상태와 맞지만 모두 해당 질문의 비정답 문서다. 수량/부분 요구의 충족으로 확대하면 안 된다.', '',
        'dev-02에도 확정 원문을 uncertain으로 읽는 6개가 남는다: AF024/AE007, AF027/AE014·AE015·AE017, AF028/AE018, AF038/AE021. 완료 5·승인 1개이며 조직명·보고 장소·접수 사실·기록 꼬리 등의 제한과 연결된다. IMPLEMENTATION의 닫힌 보고자/조직 문법, 미지원 자유 약칭·단위·부분명·시간 역할 경계와 일치한다. 개발의 사용 근거 분모가 21→64로 변했으므로 상태 오류 3→6만으로 동일 조건의 정확도 하락이라 계산하지 않는다.', '',
        'QA의 AH010/AG018·AG024 및 AH034/AG014 추가는 원문의 21일까지 미완료, 7일까지 미승인이라는 명시 기한 부정에 근거한다. 이후의 양성 상태만으로 과거를 역추정한 것이 아니다. 첫 preflight는 AH010의 새 정답 AG018이 여전히 distractor에 남아 실패했고, 원문상 전체 답을 주지 않는 AG016으로 distractor만 바꾼 다음 두 번째 preflight가 통과했다. 이전 판본·실패 기록은 보존됐으며 이번 검토는 이 기록을 수정하지 않았다.', '',
        '실제 사후 감사 **attempt 1**은 종료코드 0, **22,706검사·실패 0**이다. 이 값은 저장된 actual audit 결과에서 확인했다. 준비 시험 55개나 서비스/전체 시험 통과와 섞지 않는다. 감사 통과는 저장 기록의 무결성과 제한된 집계 일치이며 의미 오류 부재를 뜻하지 않는다.', '',
        '## 남은 작업과 확인 한계', '',
        '다음 개발에서는 질문 대상·상태 종류, 정의된 약칭/띄어쓰기, 실제 보고/승인 술어, 단위·부분 범위, 업무별 사건 날짜, 직접 정보 질문/동점, 무정답 보류를 각각 보완하고 새 독립 자료로 평가해야 한다. 이번 평가 이후 이 코드를 수정하거나 holdout을 재실행하지 않았다.', '',
        '원문 인용 144개가 각각 해당 raw 문서에 정확히 한 번 있으며 사용 관찰 93개도 원문 구간임을 확인했다. 모든 입력 30개 파일의 SHA-256이 검토 전후 동일했다. 36문서·72질문의 한 번 실행이며, 한국어 일반 구문·실제 사용자 환경·통계적 유의성·처리량·지연 안정성은 확인하지 않았다. 전체 864후보 정답 판정을 다시 블라인드 심사한 것도 아니다. 가상 원문의 주장과 외부 세계의 실제 사건은 구분한다.', '',
    ]
    # Keep the prose input count derived instead of hardcoding a stale manifest count.
    md[-2] = md[-2].replace('30개 파일', f'{len(input_paths)}개 파일')
    with outputs[0].open('x', encoding='utf8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    with outputs[1].open('x', encoding='utf8') as stream:
        stream.write('\n'.join(md))
    print(json.dumps({'status': data['status'], 'output_files': [str(p) for p in outputs],
                      'input_files': len(input_paths), 'inputs_unchanged': before_hashes == after_hashes,
                      'source_anchors': len(verified_anchors), 'used_observations': len(used),
                      'reference_occurrences': len(expected_pairs), 'unused_reference_occurrences': stages['excluded_at_binding'] + stages['not_observed_or_excluded'],
                      'incomplete_reference_tasks': len(uncovered), 'state_mismatches': len(state_bad),
                      'scope_mismatches': len(scope_bad), 'fit_mismatches': len(fit_bad), 'rank_losses': len(rank_reviews),
                      'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'evaluator_calls': 0}, ensure_ascii=False))


if __name__ == '__main__':
    main()

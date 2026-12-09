"""Read-only final specification bindings; writes only this exclusive report folder.

Does not run search, full tests, an actual audit, a seal, or open fresh BE/BF data.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PARENT = ROOT.parent / '2026-11-19-01'
sys.path.insert(0, str(ROOT))
from closure_artifacts import code_files
from closure_generation import REQUIRED_DEVELOPMENT_GATES
from closure_audit import review_semantics

def load(p):
    return json.loads(p.read_text('utf8'))

def rows(p):
    return [json.loads(line) for line in p.read_text('utf8').splitlines() if line.strip()]

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def ref(p):
    return {'path': str(p.resolve()), 'sha256': sha(p)}

def save(name, obj):
    with (OUT/name).open('x', encoding='utf8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')

def index(entries):
    result = {r['path'].replace('\\', '/'): r for r in entries}
    assert len(result) == len(entries)
    return result

def quote_count(value):
    if isinstance(value, dict):
        return int({'quote', 'start', 'end'} <= value.keys()) + sum(quote_count(v) for v in value.values())
    if isinstance(value, list):
        return sum(quote_count(v) for v in value)
    return 0

def verify_hold(name):
    p = ROOT/name
    value = load(p)
    for item in value['files']:
        assert sha(Path(item['path'])) == item['sha256'], item['path']
    return {'manifest': ref(p), 'verified_files': len(value['files'])}

code = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size}
        for p in code_files(ROOT)]
code_index = index(code)
code_hashes = {name: r['sha256'] for name, r in code_index.items()}
assert len(code) == 160

contract_path = ROOT/'reports/successor-contract-freeze.json'
contract = load(contract_path)
datasets = [('current-dev', 'development'), ('promoted-dev', 'promoted'),
            ('expanded-dev', 'expanded'), ('recovery-dev', 'recovery')]
assert contract['development_datasets'] == [d for d, _ in datasets]
assert set(contract['files']) == {'PLAN.md', 'SCOPE.md', 'EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md'}
assert all(code_hashes[n] == h for n, h in contract['files'].items())
assert contract['fresh_semantic_contents_opened_by_root_or_implementer'] is False

held = [verify_hold(n) for n in ('reports/spec-harness-01/held-files.json',
        'reports/spec-service-preflight-04/held-files.json',
        'reports/spec-recovery-prepare-01/held-files.json')]
service = load(ROOT/'reports/spec-service-preflight-04/review.json')
assert service['passed'] and service['normal_api_calls'] == service['independently_correct_cases'] == 22
assert service['known_blockers'] == []
service_manifest_path = ROOT/'reports/implementation-23/source-sha256.json'
assert sha(service_manifest_path) == service['source_manifest_sha256']
assert all(code_hashes[r['path'].replace('\\', '/')] == r['sha256'] for r in load(service_manifest_path))
assert all(code_hashes[r['path']] == r['current_sha256'] == r['held_sha256'] for r in service['source_bindings'])

harness_path = ROOT/'reports/harness-hold-02.json'
harness = load(harness_path)
assert sha(harness_path) == '161ef972d1ecc6a075dc5ba16b1dbf3b9f7528ae52c831487257302b69270876'
assert all(code_hashes[r['path']] == r['sha256'] for r in harness['source_manifest'])
old_harness = load(ROOT/'reports/spec-harness-01/review.json')
assert old_harness['passed'] and old_harness['actual_checks']['independent_targeted_checks_passed'] == 17
anchor_before = old_harness['held_harness_source_sha256']['closure_successor.py']
anchor_bytes = (ROOT/'closure_successor.py').read_bytes()
old_anchor_bytes = anchor_bytes.replace(b'FIXED_PARENT_COUNT = 6923', b'FIXED_PARENT_COUNT = None').replace(
    b"FIXED_PARENT_SHA256 = '29d7c34b056796c7043a51b474898bb9e23c8ba9e48a54dd6a8ce83b78ae5a33'",
    b'FIXED_PARENT_SHA256 = None')
assert old_anchor_bytes != anchor_bytes and hashlib.sha256(old_anchor_bytes).hexdigest() == anchor_before
assert all(code_hashes[n] == h for n, h in old_harness['held_harness_source_sha256'].items() if n != 'closure_successor.py')
anchor_binding_path = ROOT/'reports/parent-anchor-binding-01.json'
anchor_binding = load(anchor_binding_path)
assert sha(anchor_binding_path) == harness['actual_parent_binding_sha256'] and anchor_binding['passed']
for entry in harness['tests']:
    path = ROOT/entry['path']
    t = load(path)
    assert sha(path) == entry['sha256'] and t['passed'] == t['executed'] == entry['passed']

test_results = {}
test_sources = {}
for name, expected in [('search', 1239), ('service', 61)]:
    directory = ROOT/'reports'/('final-'+name+'-01')
    result = load(directory/'result.json')
    provenance = load(directory/'source-provenance.json')
    successful = set(result['successful_tests'])
    assert len(successful) == len(result['successful_tests']) == result['passed'] == result['executed'] == expected
    assert not result['failures'] and not result['errors'] and not result['skipped']
    assert provenance['exit_code'] == 0 and provenance['unchanged'] is True and provenance['source_failure'] is None
    assert sha(directory/'result.json') == provenance['result_sha256']
    assert set(provenance['code_paths']) == set(code_hashes)
    files = index(provenance['files'])
    assert len(files) == 1226
    assert all(files[n] == r for n, r in code_index.items())
    test_sources[name] = files
    test_results[name] = {'result': ref(directory/'result.json'), 'provenance': ref(directory/'source-provenance.json'),
                          'passed': expected, 'unique_successful_ids': expected, 'recorded_source_files_unchanged': 1226,
                          'current_code_paths_matched': len(code), 'rerun_by_this_final_review': False}
    if name == 'search':
        search_ids = successful
    else:
        service_ids = successful
assert test_sources['search'] == test_sources['service']
ids1128 = set(load(ROOT/'reports/parent-inherited-tests.json')['successful_tests'])
ids1195 = set(load(ROOT/'reports/parent1901-inherited-tests.json')['successful_tests'])
ids61 = set(load(ROOT/'reports/parent1901-inherited-service-tests.json')['successful_tests'])
assert len(ids1128) == 1128 and len(ids1195) == 1195 and len(ids61) == 61
assert ids1128 <= ids1195 <= search_ids and ids61 == service_ids
parent_code_path = PARENT/'reports/closure-code-seal.json'
parent_code = index(load(parent_code_path)['files'])
inherited_test_sources = {n: r for n, r in parent_code.items()
                          if n.endswith('.py') and n.startswith(('tests/', 'service/tests/'))}
assert len(inherited_test_sources) == 60
assert all(code_index[n] == r for n, r in inherited_test_sources.items())

proof_path = ROOT/'reports/known-errors-proof-01.json'
proof = load(proof_path)
assert proof['bindings']['search-test-result.json'] == test_results['search']['result']['sha256']
assert proof['bindings']['paired-results.jsonl'] == sha(ROOT/'reports/development-01/paired-results.jsonl')
assert len(proof['cases']) == 7
for case in proof['cases'].values():
    assert case['passed'] and set(case['test_ids']) <= search_ids and all(case['saved_output_checks'].values())

development = []
approvals = {}
for dataset, stem in datasets:
    run = ROOT/'reports'/(stem+'-01')
    bindings = {n: sha(run/n) for n in ('run-input-manifest.json', 'paired-results.jsonl')}
    manifest = load(run/'run-input-manifest.json')
    manifest_index = index(manifest['files'])
    input_files = [p for directory in ('bundle', 'annotations') for p in sorted((ROOT/dataset/directory).rglob('*')) if p.is_file()]
    inputs = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size} for p in input_files]
    assert len(inputs) == 43 and manifest['dataset'] == dataset and manifest_index == index(code+inputs)
    assert all(sha(run/'code-snapshot'/n) == digest for n, digest in code_hashes.items())
    assert all(test_sources['search'][row['path']] == row for row in inputs)
    summary = load(run/'summary.json')
    assert summary['status'] == 'completed' and summary['dataset'] == dataset and not (run/'failure.json').exists()
    assert summary['run_input_manifest_sha256'] == bindings['run-input-manifest.json'] and summary['live_service_ai_calls'] == 0
    paired = rows(run/'paired-results.jsonl')
    actual = {r['task_id']: r for r in paired}
    tasks = {r['task_id']: r for r in load(ROOT/dataset/'bundle/tasks.json')}
    focus = {r['task_id']: r for r in load(ROOT/dataset/'annotations/task-focus.json')['rows']}
    assert len(paired) == len(actual) == len(tasks) == 72 and actual.keys() == tasks.keys()
    stage23 = {r['id']: r for r in load(ROOT/'reports/implementation-23'/(dataset+'.json'))}
    for tid, task in tasks.items():
        assert all(actual[tid][key] == value for key, value in task.items())
        assert actual[tid]['improved']['response']['data'] == stage23[tid]['data']
    public = {tid: r['improved']['response']['data']['results'] for tid, r in actual.items()}
    conflicts = {tid: r['improved']['response']['data'].get('conflicts', []) for tid, r in actual.items()}
    noanswer = [tid for tid, task in tasks.items() if task['answerability'] == 'unanswerable']
    assert len(noanswer) == 12 and all(not public[tid] and not conflicts[tid] for tid in noanswer)
    semantic_path = ROOT/'reports'/('semantic-'+stem+'-01.json')
    semantic = load(semantic_path)
    assert semantic['bindings'] == bindings and semantic['independent_from_implementation']
    validation = review_semantics(dataset, semantic, bindings, tasks, focus, public, conflicts)
    audit_path = ROOT/'reports'/(stem+'-audit-01.json')
    audit = load(audit_path)
    assert audit['dataset'] == dataset and audit['bindings'] == bindings
    assert audit['passed'] and audit['numeric_passed'] and audit['semantic_available']
    required = REQUIRED_DEVELOPMENT_GATES | ({'known_error_regression_proof'} if dataset == 'current-dev' else set())
    assert required <= audit['gates'].keys() and all(g['passed'] for g in audit['gates'].values())
    assert audit['semantic_review'] == validation
    assert audit['tests']['sha256'] == test_results['search']['result']['sha256']
    assert audit['tests']['source_provenance_sha256'] == test_results['search']['provenance']['sha256']
    assert audit['service_tests']['sha256'] == test_results['service']['result']['sha256']
    assert audit['service_tests']['source_provenance_sha256'] == test_results['service']['provenance']['sha256']
    direct = sum(len(doc['evidence']) for docs in public.values() for doc in docs)
    total_spans = sum(quote_count(e) for docs in public.values() for doc in docs for e in doc['evidence'])
    assert validation['covered_evidence'] == direct and validation['unsupported_evidence_count'] == 0
    assert total_spans == audit['gates']['source_evidence_exact_offsets']['checked']
    assert validation['covered_conflict_evidence'] == 0
    lead = '' if dataset == 'current-dev' else stem+'_'
    approvals.update({lead+'dataset': dataset, lead+'candidate': run.name,
                      lead+'approval_bindings': {**bindings, 'code_sha256': code_hashes}})
    development.append({'dataset': dataset, 'candidate': run.name, 'manifest': ref(run/'run-input-manifest.json'),
        'paired': ref(run/'paired-results.jsonl'), 'summary': ref(run/'summary.json'), 'semantic': ref(semantic_path),
        'audit': ref(audit_path), 'audit_passed': True, 'failed_gates': [], 'gate_count': len(audit['gates']),
        'source_and_inputs_verified': len(manifest_index), 'code_snapshot_files_exact': len(code),
        'input_files_exact': len(inputs), 'stage23_full_response_data_exact': 72,
        'public_metrics': audit['public_metrics']['arms']['improved'],
        'candidate_metrics': audit['candidate_metrics']['arms']['improved'],
        'form_correct': audit['form_diagnostics']['correct'], 'form_total': audit['form_diagnostics']['total'],
        'public_document_pairs': sum(map(len, public.values())), 'direct_citations': direct,
        'nested_citations': total_spans-direct, 'conflict_citations': 0,
        'semantic_validation': validation, 'noanswer_empty_ids': noanswer,
        'complete_answerable_misses': [tid for tid, task in tasks.items() if task['answerability'] == 'answerable' and not public[tid]]})

transfer_path = ROOT/'reports/spec-semantic-transfer-01/transfer-proof.json'
transfer = load(transfer_path)
assert len(transfer['datasets']) == 3
for item in transfer['datasets']:
    assert sha(Path(item['new_review']['path'])) == item['new_review']['sha256']
    assert sha(Path(item['parent_review']['path'])) == item['parent_review']['sha256']
    assert len(item['inputs']) == 43 and len(item['comparisons']) == 72
    assert all(r['all_improved_response_data_exact'] and r['body_and_metadata_data_exact'] and r['inputs_exact'] for r in item['comparisons'])
recovery_path = ROOT/'reports/spec-recovery-prepare-01/merged-verification.json'
recovery = load(recovery_path)
assert sha(Path(recovery['review']['path'])) == recovery['review']['sha256']
assert recovery['pure_schema_validation'] == development[3]['semantic_validation']
assert recovery['legacy_recovered_questions'] == 49 and recovery['remaining_question_miss'] == 'BD021'
assert recovery['missing_accepted_document_pairs'] == 17 and recovery['auxiliary_query_findings'] == 6

parent_summary_path = ROOT/'reports/parent1901-artifact-summary.json'
parent_summary = load(parent_summary_path)
parent_ledger_path = ROOT/'reports/parent1901-artifact-ledger.json'
parent_ledger = load(parent_ledger_path)
assert parent_summary['files'] == len(parent_ledger) == anchor_binding['fixed_count'] == 6923
assert sha(parent_ledger_path) == parent_summary['ledger_sha256'] == anchor_binding['fixed_sha256']
parent_refs = {}
for name, value in parent_summary['references'].items():
    p = PARENT/value['path']
    assert sha(p) == value['sha256']
    parent_refs[name] = ref(p)
old_audit = load(PARENT/'reports/holdout-audit-01.json')
assert old_audit['passed'] is False
assert old_audit['verified_original_artifacts'] == 54894 and old_audit['verified_parent09_artifacts'] == 12625
assert all(old_audit['gates'][name]['passed'] for name in ('prior_artifact_preservation', 'parent09_artifact_preservation'))
assert load(PARENT/'reports/failure-delivery-verification-01.json')['passed'] is True
preservation = {'prior_original_count': 54894, 'parent09_count': 12625, 'final_parent1901_count': 6923,
    'total_required_next_actual_preservation': 74442, 'parent_summary': ref(parent_summary_path),
    'parent_ledger': ref(parent_ledger_path), 'parent_anchor_binding': ref(anchor_binding_path),
    'parent_final_evidence_hashes_verified': parent_refs,
    'reused_completed_full_hash_evidence': 'Parent actual failed audit verified54894+12625; capture-parent1901-01 captured all6923 after final failure records. Exact evidence/ledger hashes verified here; all74442 target contents are not rehashed by this final review.',
    'new_full_preservation_run_by_this_review': False,
    'next_actual_holdout_audit_requires_all_three_ledgers': True}

criteria = [
    {'id': 'PLAN-1', 'status': 'passed_development', 'finding': 'All four public H1>=48/60,H3>=54/60 and each-kind H3>=2/3; all48 noanswer public results/conflicts empty.', 'evidence': 'Four actual audits and the exact72-row semantic reviews.'},
    {'id': 'PLAN-2', 'status': 'passed_development', 'finding': 'Candidate rankings remain separate; all four fixed minima pass. No candidate item is promoted to supported answer without source evidence.', 'evidence': 'Per-dataset public/candidate metrics and all public semantics.'},
    {'id': 'PLAN-3', 'status': 'passed_development_with_recorded_limits', 'finding': 'Fixed form/direction, completion scope, explicit state filters and critical facts meet thresholds. BD35/36 critical includes the real BD021 miss; six other-form/private diagnostic limits remain.', 'evidence': 'Audit denominators and recovery partitions; no changed annotations.'},
    {'id': 'PLAN-4', 'status': 'passed_development', 'finding': '288 tasks covered; all direct,nested,conflict and structured public evidence reviewed independently or inherited only on exact full-data/input identity. Unsupported0.', 'evidence': 'Four semantic files, transfer-proof, partition judgments and traces.'},
    {'id': 'PLAN-5', 'status': 'passed_development', 'finding': 'Seven AX error proof passes with saved actual evidence+successful inherited IDs; all inherited tests/expected bytes remain. Original Q1/7 boundary controls and stage23 owner/genitive22 pass. BB recovered facts and original BD11 bad citations retain source support; BD023 empty.', 'evidence': 'known-errors-proof,1239/61,preflight04,legacy-recovery,exact AX/AZ/BB transfer.'},
    {'id': 'PLAN-6', 'status': 'passed_analysis_with_known_miss', 'finding': 'All original50 BD positive misses mapped to source and prior cause;49 now have supported answers. BD021 source answer remains definite and unrecovered. Additional accepted-doc17 pairs are distinct from question hits.', 'evidence': 'legacy-recovery.json and the72 original source judgments.'},
    {'id': 'PLAN-7', 'status': 'specification_stage_passed_quality_pending', 'finding': '1128 subset1195 subset1239 IDs and service61 preserved; inherited60 test source files exact. Four runs/semantics/actual audits share current160 inventory. Separate independent quality approval is still required.', 'evidence': 'This exact four-way approval and test/source verification.'},
    {'id': 'PLAN-8', 'status': 'protocol_review_passed_actual_fresh_pending', 'finding': 'Four-development and three-ledger gates, actual ROOT hard pin, canonical shared preflight/build/QA, NFKC/internal-ID guards and once-only trial/audit markers remain. Anchor-only update verified. No fresh sequence executed by reviewer.', 'evidence': 'Independent harness17, inherited142 and successor23 evidence, final unchanged harness02.'},
    {'id': 'PLAN-9', 'status': 'completion_gate_retained', 'finding': 'First task remains incomplete at this pre-fresh specification approval. Quality,code seal,fresh single trial,independent semantic review,actual preservation audit and final MD verification remain.', 'evidence': 'PLAN/SCOPE and explicit approval scope below.'},
    {'id': 'SCOPE', 'status': 'passed_development_scope', 'finding': 'Offline fictional PDF/fixed metadata/API-owner/version/request/quota contracts maintained; no runtime gold IDs/business annotations, external model request or deployment introduced. Same body/meta comparison data preserved; no universal Korean or production claim.', 'evidence': 'Original60 test files,service61,held source reviews,run live AI calls0 and historical response parity gates.'},
    {'id': 'EVIDENCE-CONTRACT', 'status': 'passed_bounded_review', 'finding': 'Observed state differs from requested condition; part/whole and unknown scope, numeric conservatism, source certainty versus parser omission, event/record/receipt/signature/date-role and same-work ownership are reviewed separately. Reasoned support does not use gold membership alone.', 'evidence': 'Unchanged contract bytes, inherited semantic judgments,preflight original22 and two recovery partitions.'},
    {'id': 'AUTHORING-CONTRACT', 'status': 'protocol_only_fresh_semantics_unread', 'finding': 'Separate source/metadata/question/blind QA roles and864 first-pass judgments before gold comparison are frozen; actual BE/BF meaning is outside this reviewer scope. Shared validators and exact QA binding were reviewed with synthetic fixtures.', 'evidence': 'Frozen four documents and independent harness preflight; no claim of fresh semantic approval.'}
]
limitations = [
    'BD021 remains an answerable public miss: BC035 states performed11/12, record/report delivery11/13; report-delivery date-role linkage is not recovered. Candidate rank1 is not a verified answer.',
    'Recovery accepted-document coverage misses17 pairs,16 on otherwise correctly answered questions plus BD021. This is not17 unsupported citations or17 failed questions.',
    'Private candidate query diagnostics retain six issues: BD042/057/072 spurious approval interpretation,BD058 lost work phrase,BD051/067 background separation. Current public facts are supported; internal causal irrelevance for all inputs was not proven.',
    'AX/AZ/BB full216 public data and129 input files are exactly unchanged from the previously independent reviewed parent final runs. Decisions are inherited on exact identity; this review does not claim a new direct reread of all216 sources. AZ030/AZ058 auxiliary inquiry corrections are separately explained.',
    'Recovery direct reading is partitioned: closure_spec_19 BD001-036; fresh_qa_1902 BD037-072. The integrating reviewer does not claim sole direct reading of all72.',
    'Original74442 content files were not redundantly rehashed here. Exact prior full-preservation/capture evidence and fixed ledger anchors are bound; the later actual fresh audit must perform mandatory full preservation.',
    'Passing full tests and four development audits does not establish fresh performance, general Korean understanding, real-user utility or production readiness. Separate quality and the once-only fresh sequence remain.',
    'No parent files, source, existing tests, inputs, gold, annotations or original responses were edited. Only this report folder is written; new BE/BF meaning remains unread.'
]

verification = {'created_utc': datetime.now(timezone.utc).isoformat(), 'passed': True,
    'source_inventory_count': len(code), 'current_code_matches_four_formal_manifests_and_snapshots': True,
    'four_dataset_inputs_verified': 172, 'stage23_formal_full_response_data_equal': 288,
    'test_id_chain': {'old1128_subset_parent1195': True, 'parent1195_subset_current1239': True,
                      'service61_same': True, 'new_search_ids': sorted(search_ids-ids1195)},
    'inherited_test_source_files_exact': 60, 'test_provenance': test_results,
    'service_held_source_files_exact': 7, 'harness_held_source_files_exact': 11,
    'anchor_only_reverse_substitution_sha256': anchor_before, 'prior_held_reports_verified': held,
    'known_error_proof': ref(proof_path), 'known_errors_passed': 7,
    'development': development, 'preservation': preservation,
    'actual_search_calls': 0, 'actual_audit_calls': 0, 'full_test_reruns': 0,
    'new_fresh_semantics_opened': False, 'parent_writes': 0, 'source_modifications': []}
save('current-code-inventory.json', code)
save('verification.json', verification)
report = {'schema_version': 1, 'reviewer': 'closure_spec_19', 'independent_from_implementation': True,
    'passed': True, 'review_complete': True, 'known_blockers': [], 'created_utc': datetime.now(timezone.utc).isoformat(),
    'approval_scope': 'Independent final specification approval of the exact held stage23/harness02 development candidate; pre-quality and pre-fresh evaluation only.',
    'first_search_task_completed': False, 'fresh_evaluation_approved_or_passed': False,
    'separate_quality_review_completed_by_this_reviewer': False,
    **approvals, 'current_code_inventory': ref(OUT/'current-code-inventory.json'),
    'verification': ref(OUT/'verification.json'), 'code_file_count': len(code),
    'contract_freeze': ref(contract_path), 'criteria': criteria, 'development_evidence': development,
    'service_preflight': ref(ROOT/'reports/spec-service-preflight-04/review.json'),
    'harness_preflight': ref(ROOT/'reports/spec-harness-01/review.json'),
    'harness_final_hold': ref(harness_path), 'parent_anchor': ref(anchor_binding_path),
    'semantic_transfer': ref(transfer_path), 'recovery_merge': ref(recovery_path),
    'recovery_detailed_analysis': ref(ROOT/'reports/spec-recovery-prepare-01/legacy-recovery.json'),
    'recovery_part2_delivery': ref(ROOT/'reports/spec-recovery-part2-01/part2-delivery.json'),
    'tests': test_results, 'known_error_proof': ref(proof_path), 'preservation': preservation,
    'changed_source_hashes_since_final_hold': [],
    'authorized_harness_anchor_transition': {'path': 'closure_successor.py', 'previous_sha256': anchor_before,
        'current_sha256': code_hashes['closure_successor.py'], 'only_fixed_parent_count_and_sha_changed': True},
    'remaining_limits': limitations,
    'required_next_steps': ['Separate independent quality review with the same160-code map and four run bindings.',
        'After both approvals, actual code seal; then authorized first-open/build and input seal.',
        'Once-only new BE/BF comparison, independent full semantic review, actual audit with all three preservation ledgers, final MD and record validation.',
        'Only if every final condition succeeds may the first task be marked complete.']}
save('review.json', report)
lines = ['# 최종 명세 승인 — 개발 후보 / 새 평가 전', '',
    '판정: **PASS**. 서비스 implementation-23와 하네스 HOLD02의 현재 전체160개 코드·시험·계약·고정 증거 목록을 네 정식 실행에 연결했다. 승인 범위의 새 차단은 없다. 별도 품질 승인·새 독립 평가·첫 작업 완료는 아직 아니다.', '',
    '| 개발 집합 | 공개 H1/H3 (/60) | 후보 H1/H3 (/60) | 무정답 빈 결과 | 직접/중첩 인용 | 범위 | 조건 | 핵심 사실 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|']
for d in development:
    p=d['public_metrics']; c=d['candidate_metrics']; s=d['semantic_validation']
    lines.append(f"| {d['dataset']} | {p['hit1_correct']}/{p['hit3_correct']} | {c['hit1_correct']}/{c['hit3_correct']} | 12/12 | {d['direct_citations']}/{d['nested_citations']} | {s['scope_correct']}/{s['scope_total']} | {s['explicit_filter_correct']}/{s['explicit_filter_total']} | {s['critical_state_correct']}/{s['critical_state_total']} |")
lines += ['', '네 실제 개발 감사 모두 passed/numeric_passed/semantic_available=true, 실패 gate0이다. 질문 형식/방향의 고정 분모는 AX27/27·AZ28/28·BB24/24·BD36/36이다. 288문항·직접423·중첩265 인용을 포괄하며 충돌 인용0·부적합 지원0이다. 직접 인용과 중첩 오프셋, 질문 적중과 후보 적중은 서로 다른 분모다.', '',
    '검색1239/1239·서비스61/61의 실제 결과와 각각1226파일 unchanged 출처 기록을 확인했다. 기존1128⊆1195⊆1239 및 서비스61 ID 동일, 부모 시험 소스60파일 바이트 동일을 직접 확인했다. 현재160개 전체 목록은 네 run manifest·code snapshot·시험 출처와 일치한다. 이 최종 검토에서 검색·시험·실제 감사는 다시 실행하지 않았다.', '',
    'AX/AZ/BB는 부모 최종 독립 판정의 입력129파일·전체216 response.data가 정확히 같아 기존 판정을 승계했다. AZ030/058의 보조 문의 해석 변경만 따로 설명했다. BD는 원문에 근거해 분담 판독했다: closure_spec_19가 BD001–036(직접68·중첩38), fresh_qa_1902가 BD037–072(직접65·중첩49). stage23와 정식288 response.data 전체 동일을 확인했다. 금번 통합자가 모든216+72문항을 새로 직접 판독했다고 표시하지 않는다.', '',
    '서비스 원22개 정상 API 대조22/22, 직접13·중첩9 인용과 정식명/가격 소유자·조사 의 경계 수정이 같은7 held source에 연결된다. 하네스는 독립17/17 경계 검토를 승계하고, 마지막 부모 count/hash 상수 두 개를 None으로 역치환한 바이트 SHA가 이전 검토본과 정확히 같음을 확인했다. 다른 하네스10파일은 동일하고, 고정 앵커 이후17+6시험과 실제 부모 연결 증거를 확인했다.', '',
    '원본 보존은 기존54,894·부모09의12,625·최종 부모19-01의6,923으로 다음 실제 감사의 전량 대상74,442개다. 부모 실패 실제 감사의67,519 보존 성공과 마지막6,923 캡처 원장 및 최종 실패 기록의 정확한 해시를 재연결했다. 이번 최종 검토에서74,442개 내용을 다시 전량 읽었다고 주장하지 않는다. 현재 세 원장 앵커를 고정하고 이후 실제 새 감사의 전량 확인 의무를 유지한다.', '',
    'BD 원50개 양성 미회수 중49개는 올바른 공개 답을 회수했다. **BD021은 정답BC035가 있는 미회수**다. 도료 영수증4장 정산11/12와 보고서 전달11/13의 날짜 역할 연결이 미회수이며 후보1을 정답으로 올리지 않는다. 명시 범위는 유지돼 scope22/22이고 핵심 사실은35/36이다. 문서쌍 누락17개 중16개는 다른 정답 문서가 공개된 질문이며, 문항 실패나 부적합 인용17개가 아니다.', '',
    '비공개 candidate_explanations.query_constraints의 BD042/057/072 승인 오분류, BD058 업무 표현 소실, BD051/067 배경 분리 한계6건은 남는다. 공개 data에는 해당 진단 필드가 없고 현재 공개값·인용은 지원된다. 내부 결정경로의 일반적 인과 무영향까지 검증한 것은 아니다. 부모11개 부적합 직접/충돌 인용은 원실패를 유지한 채 현재 판정에 연결했다.', '',
    'PLAN1–9·SCOPE·EVIDENCE-CONTRACT·AUTHORING-CONTRACT의 항목별 판정은 review.json.criteria에 있다. 부분/전체·숫자 보수성·날짜 역할·병렬 요구·원문 미확정과 파서 미회수·같은 업무 및 정보 종류를 독립 근거로 구분한다. gold 문서 소속만으로 supported를 채우지 않았다. 네 개발 생략 불가, 실제 ROOT 계약 삭제 시 fallback 불가, 공통 preflight/build/QA, 내부 ID 정규화와 단발 trial/audit 재시도 차단은 동결된 하네스 경계다.', '',
    '원본·소스·기존 시험·입력·정답·주석·원응답을 수정하지 않았다. 부모19-01에는 쓰지 않았고 새 BE/BF 의미를 읽지 않았다. 품질 검토와 코드 봉인 이후 새 단발 평가·독립 의미 판정·원본 보존 감사·기록 검증이 필요하다. 로컬 개발 통과를 새 평가 성공·전체 한국어 지원·실사용 또는 운영 준비 완료로 확대하지 않는다.', '',
    '정확한 파일 SHA와 네 dataset/candidate/approval_bindings는 review.json, 기계적 연결 근거는 verification.json, 전체160개 목록은 current-code-inventory.json에 있다. 모든 승인 맵은 같은 전체 목록이며 명세 보고서 자체는 별도 HOLD로 보존한다.', '']
with (OUT/'review.md').open('x', encoding='utf8') as f:
    f.write('\n'.join(lines))
assert {p.relative_to(ROOT).as_posix(): sha(p) for p in code_files(ROOT)} == code_hashes
assert load(OUT/'review.json')['approval_bindings']['code_sha256'] == code_hashes
save('held-files.json', {'status': 'HOLD', 'scope': 'Independent final specification approval before separate quality/fresh trial',
    'created_utc': datetime.now(timezone.utc).isoformat(),
    'files': [ref(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name != 'held-files.json']})
print(json.dumps({'passed': True, 'review': ref(OUT/'review.json'), 'markdown': ref(OUT/'review.md'),
                  'hold': ref(OUT/'held-files.json'), 'code_file_count': len(code),
                  'development_audits': 4, 'tests': [1239, 61]}, ensure_ascii=False))

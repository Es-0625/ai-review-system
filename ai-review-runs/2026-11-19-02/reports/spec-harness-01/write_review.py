"""Write the scoped harness review from completed source/probe evidence."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


probe = load(OUT/'probe-result.json')
assert probe['all_targeted_checks_passed'] and len(probe['checks']) == 17
held = load(ROOT/'reports/harness-hold-01.json')
assert all(sha(ROOT/name) == value for name,value in probe['held_harness_source_hashes'].items())
parent = ROOT.parent/'2026-11-19-01'
unchanged = {}
for name in ('closure_generation.py','closure_qa_check.py','evidence_validation.py','scope_validation.py','EVIDENCE-CONTRACT.md'):
    assert (ROOT/name).read_bytes() == (parent/name).read_bytes()
    unchanged[name] = sha(ROOT/name)
parent_seal = load(parent/'reports/closure-code-seal.json')
test_sources = {r['path']:r['sha256'] for r in parent_seal['files'] if r['path'].endswith('.py')
                and r['path'].startswith(('tests/','service/tests/'))}
assert len(test_sources) == 60 and all(sha(ROOT/name) == value for name,value in test_sources.items())
contract = load(ROOT/'reports/successor-contract-freeze.json')
assert all(sha(ROOT/name) == value for name,value in contract['files'].items())
source_check = {'held_harness_source_sha256': probe['held_harness_source_hashes'],
                'unchanged_from_parent_sha256': unchanged,
                'inherited_test_source_sha256': test_sources,
                'parent_code_seal_sha256': sha(parent/'reports/closure-code-seal.json'),
                'frozen_contract_documents_sha256': contract['files'],
                'changed_source_hashes': []}
write(OUT/'source-inventory-check.json',source_check)

criteria = [
 {'criterion':'four_development_datasets_cannot_be_omitted','passed':True,
  'evidence':['closure_successor.py:DEVELOPMENT_DATASETS/development_references/validate_generation_seal',
              'closure_seal.py:code stage requires recovery and recovery-audit',
              'Existing successor tests: missing fourth CLI/approval/reference/gate/output/source; new input additions rejected for all four'],
  'finding':'Every dataset manifest must exactly cover current code plus all dataset input files; both reviewers bind exact manifest, paired output, code map, dataset and candidate. All required audit gates must pass.'},
 {'criterion':'inherited_1195_and_61_test_ids_and_meanings_preserved','passed':True,
  'evidence':['closure_successor.py:verify_generation_parent/check_generation_test_coverage',
              'closure_continuation.py:validate_continuation_seal/verify_test_provenance',
              'source-inventory-check.json: 60 inherited Python test files byte-identical'],
  'finding':'Parent reports are bound to the fixed parent ledger, require exactly 1195/61 unique parent IDs, and current reports must contain every ID. Current tested code/provenance must match the seal. Test source bytes are separately required unchanged.'},
 {'criterion':'three_preservation_ledgers_and_parent_failure_are_mandatory','passed':True,
  'evidence':['closure_continuation.py:verify_prior_ledger fixed 54894 anchor',
              'closure_generation.py:verify_generation_parent fixed parent09 12625 anchor',
              'closure_successor.py:verify_generation_parent and closure_audit.py:preservation gates'],
  'finding':'Successor requires finalized parent1901 ledger count/hash, code/input seals, failed actual audit and attempt binding, final README/DEVELOPMENT, inherited reports and exact recovery copy. With preservation, complete parent file inventory and bytes are checked. Missing fixed parent1901 constants deliberately reject actual root now.'},
 {'criterion':'actual_root_cannot_delete_markers_to_choose_legacy','passed':True,
  'evidence':['closure_successor.py:successor_required uses resolved executable SOURCE_ROOT',
              'closure_generation.py:generation_required retains actual-root hard pin',
              'Existing missing-marker guard; independent actual-root selector and pending-anchor rejection'],
  'finding':'Production dispatch remains successor even without metadata markers and fails closed on missing contract/parent proof. Explicit legacy API default is retained for isolated historical fixtures.'},
 {'criterion':'fresh_BE_BF_generation_separated_from_legacy_BC_BD','passed':True,
  'evidence':['closure_successor.py:validate_fresh_identity/FRESH_DATASET/FRESH_SEED',
              'closure_input_validation.py:explicit generation parameter',
              'closure_build.py and preflight_inputs.py select generation from executable root',
              'Existing test_generation_four_is_explicit_while_legacy_default_remains_unchanged'],
  'finding':'Actual preflight/build enforce BE001..036/BF001..072, AE1..6, BG1..6, EH### and dataset -4/seed2026111902. Content cannot select its own generation. Legacy closure_generation and inherited tests retain exact bytes.'},
 {'criterion':'normalization_internal_identity_and_index_empty_query_boundary','passed':True,
  'evidence':['closure_input_validation.py:reject_internal_identity_hints and NFKC query normalization',
              'probe-result.json: five fullwidth/lowercase cross-identity cases, decomposed Hangul 문서, longer ASCII-word positive control'],
  'finding':'NFKC/casefold applies across all internal document/task/owner/family/business/evidence names in bodies, searchable metadata and generation-four questions. Korean particle adjacency does not hide IDs. Decomposed 문서-only query is empty after normalization/exclusion. PDF build retains tokenize(actual)==tokenize(source) check.'},
 {'criterion':'shared_preflight_build_and_blind_QA_contract','passed':True,
  'evidence':['closure_input_validation.py shared pure validator; closure_qa_check.py unchanged',
              'closure_build.py:QA hash chain and 72x12 first pass before output materialization',
              'Existing successor input tests: incomplete QA, changed first pass, alternate raw certification, output reuse rejected'],
  'finding':'Both entry points select generation four through the same validator. Final QA binds canonical reviewed inputs, full 864 decisions and first-pass hashes. AUTHORING-CONTRACT successor section explicitly resolves the inherited gold-review naming to qa-review.json.'},
 {'criterion':'single_trial_and_actual_audit_attempts_cannot_retry_after_failure','passed':True,
  'evidence':['closure_successor.py:record_first_open/claim_holdout; closure_artifacts.py:exclusive x writes',
              'closure_audit.py:claim_actual_holdout_audit exclusive marker before hashing; main claim before audit_run',
              'Existing BE36/BF72 PDF/input-seal/432-request synthetic test and output-renamed retry guard',
              'Independent synthetic hash-collection failure leaves durable marker and second output is FileExistsError'],
  'finding':'An actual trial attempt consumes the shared marker; output name changes do not bypass it. A failed actual audit claim consumes its marker even when collecting bindings raises. Production sequence was not invoked by this review.'},
]
refs = ['PLAN.md','SCOPE.md','AUTHORING-CONTRACT.md','EVIDENCE-CONTRACT.md',
        'reports/harness-hold-01.json','reports/successor-contract-freeze.json','reports/successor-parent.json',
        'reports/spec-harness-01/probe-result.json','reports/spec-harness-01/probe-execution-01.json',
        'reports/spec-harness-01/source-inventory-check.json',
        *[r['path'] for r in held['tests']]]
pending = [
 {'id':'PARENT1901_FINAL_ANCHOR_PENDING','expected':True,'prevents_actual_sealing':True,
  'details':'FIXED_PARENT_COUNT/FIXED_PARENT_SHA256 are None by design. Root must finish the parent failed audit/MD and capture the final exact ledger, then update only the fixed anchor and re-HOLD the changed harness source. This preflight does not certify the future anchor value.'},
 {'id':'FULL_CANDIDATE_REVIEW_PENDING','expected':True,'prevents_actual_sealing':True,
  'details':'Service development is concurrent. Final complete search/service verification, four official development runs, four independent semantic audits and exact-source specification/quality approvals remain required after all source is HOLD.'}]
review = {
 'schema_version':1,'review_kind':'harness_preflight','passed':True,
 'passed_scope':'Only the current held harness ownership and protocol boundaries; not full candidate or fresh evaluation approval.',
 'full_candidate_approved':False,'reviewer':'closure_spec_19','independent_from_implementation':True,
 'created_utc':datetime.now(timezone.utc).isoformat(),'known_blockers':[],
 'known_pending_conditions':pending,'criteria':criteria,
 'held_harness_source_sha256':probe['held_harness_source_hashes'],'changed_source_hashes':[],
 'actual_checks':{'independent_targeted_checks_passed':17,'independent_targeted_checks_total':17,
                 'existing_legacy_harness_passed':142,'existing_owned_successor_tests_passed':23,
                 'inherited_test_source_files_unchanged':60,
                 'full_test_suites_rerun':False,'production_seal_build_trial_audit_calls':0},
 'references_sha256':{name:sha(ROOT/name) for name in refs},
 'limitations':[
  'No service implementation source or new production holdout semantics were read. Schema provider imports for the pure validator do not instantiate a service.',
  'The 36-PDF/72-question/432-request success path is existing held protocol-test evidence, not a new execution or a semantic-quality claim about the currently changing service.',
  'No production fresh first-open, build, seal, evaluation or audit was invoked. Only generated temporary fixtures under this report directory were mutated and removed.',
  'The 54,894 and 12,625 parent inventories were reviewed through existing anchors and gate code; no unnecessary full preservation rehash was run. The new parent1901 anchor is deliberately unfinished.',
  'Programmatic guards bind recorded evidence. Author blindness is an assigned-role/process boundary, not an operating-system access barrier.',
  'This report is not shaped as a final dataset/candidate approval and contains no final four-development approval_bindings.'
 ],
 'reviewer_tool_errors_preserved':[
   {'artifact':'reports/spec-harness-01/probe-execution-01.json','meaning':'The first probe lacked an annotations directory in a minimal synthetic fixture. Original probe was preserved; probe-02 created that temporary parent and completed 17/17. No production artifact or expected result changed.'},
   {'meaning':'One read-only diff attempt used unresolved Path(.) and found no parent file. Resolving the working root fixed the read. No filesystem mutation or test execution occurred in that attempt.'}
 ]}
write(OUT/'review.json',review)

md = '''# 하네스 독립 명세 사전 검토

현재 HOLD된 하네스 범위는 통과했고 새 차단 결함은 발견하지 않았다. 독립 추가 대조 17/17이 예상대로 동작했다. **전체 후보 승인은 아니다.** 부모 19-01 최종 원장의 count/hash가 아직 None이므로 실제 봉인은 의도대로 거부되며, 서비스와 네 개발 묶음의 최종 검증은 별도 단계다.

| 검토 항목 | 확인 결과와 근거 |
| --- | --- |
| 네 개발 묶음 필수 | current/promoted/expanded/recovery 각각의 manifest·paired·전체 코드·입력·감사·명세/품질 승인을 연결한다. 네 번째 실행·감사·승인 누락, 실패 gate, 소스/출력 변경을 거부한다. 네 묶음 모두 승인 뒤 추가 입력 파일도 독립 대조에서 거부했다. |
| 상속 1195/61 | 부모 보고서를 고정 원장에 연결하고 정확한 1195/61 ID를 현재 시험이 포함하도록 검사한다. 실제 시험 provenance는 현재 코드와 연결된다. 상속 시험 소스 60파일의 내용 해시가 그대로임을 별도로 확인했다. |
| 원장 세 개 | 기존 54,894, 부모09 12,625, 새 부모1901 최종 원장을 각각 확인한다. 새 부모의 실패한 실제 감사와 attempt, 코드·입력 봉인, 최종 README/DEVELOPMENT, recovery 복사본을 고정한다. preservation에서는 부모 전체 파일 집합·내용을 검사한다. |
| 실제 ROOT 우회 거부 | 실행 파일의 SOURCE_ROOT를 직접 비교하므로 successor 계약/부모 marker 삭제로 legacy 선택에 돌아가지 않는다. 실제 경로에서 successor 선택과 미완성 anchor 거부를 읽기 전용으로 확인했다. |
| BC/BD와 BE/BF 분리 | legacy 기본 API·합성 fixtures는 보존한다. 실제 preflight/build는 코드 위치에서 generation4를 선택해 BE36/BF72·AE6·BG6·EH·dataset -4·seed2026111902를 요구한다. 입력 본문이 세대를 선택하지 못한다. |
| 정규화 | 본문·검색 메타데이터·질문에 NFKC/casefold된 내부 ID를 금지한다. 전각/소문자와 한국어 조사 결합, 다른 문서/질문/묶음/근거 ID를 독립 확인했다. 분해 한글 ‘문서’만 있는 질문은 정규화·제외 후 거부되고, 더 긴 일반 ASCII 단어는 허용됐다. |
| 공통 preflight/build/QA | 같은 pure validator를 사용하며 QA 최초·최종 72×12 판정과 해시를 연결한다. 기존 QA checker는 부모와 바이트 동일하다. canonical reviewed 입력 외 provenance 인증과 출력 덮어쓰기를 거부한다. 계약 후속 절은 실제 QA 파일명을 qa-review.json으로 명시한다. |
| 단발 평가·감사 | 최초 열람·입력·단발 trial의 고정 marker와 exclusive 파일 생성을 유지한다. 감사는 해시 수집 전에 marker를 만든다. 합성 해시 읽기 실패 후에도 marker가 남고 다른 출력명의 재시도가 FileExistsError로 거부됨을 독립 확인했다. |

기존 보고서의 하네스 시험은 142개와 새 ownership 23개가 통과했다. 마지막 보고서의 28개 중 서비스 소유 5개는 이번 하네스 승인 근거 수에 넣지 않았다. BE36/BF72의 PDF→입력 봉인→432요청→재시도 거부 성공 경로는 이미 통과한 합성 시험 증거로 확인했으며 다시 실행하지 않았다. 새로운 독립 17개 대조는 이 성공 경로 전체를 반복하지 않고 남은 경계에 한정했다.

검토 전후 하네스 HOLD 11파일은 해시가 동일하다. closure_generation.py, closure_qa_check.py, evidence_validation.py, scope_validation.py와 EVIDENCE-CONTRACT.md도 19-01과 바이트 동일하다. successor-contract-freeze의 네 MD 해시는 현재 문서와 같고 네 개발 묶음·새 세대 식별 값이 고정되어 있다. 19-01에는 어떤 파일도 쓰지 않았다.

알려진 미완료 조건은 다음 두 가지다.

1. root가 부모 19-01의 실제 실패 감사·MD·최종 원장을 완성한 뒤 FIXED_PARENT_COUNT/SHA256을 확정해야 한다. 지금의 실제 거부는 결함이 아니라 의도한 봉쇄다. 이 값 변경 후 해당 소스의 새 HOLD와 정확한 원장 연결 확인이 필요하다.
2. 서비스가 HOLD된 뒤 전체 시험, 네 실제 개발 실행·독립 의미 판정·감사, 명세·품질 승인을 최종 소스에 연결해야 한다. 이번 보고서는 이를 대신하지 않는다.

새 production 원문·질문·정답과 서비스 구현 소스는 읽지 않았다. production 최초 열람·빌드·봉인·검색·감사는 0회다. 기존 대규모 원본 해시 검사를 반복하지 않았다. 블라인드 역할 분리는 작업 절차의 경계이며 OS 차원의 접근 차단이라고 주장하지 않는다.

첫 독립 probe는 최소 합성 fixture의 annotations 디렉터리가 없어 준비 단계에서 중단됐다. 원 probe와 실패 기록을 보존하고 probe-02에서 해당 임시 디렉터리만 만든 후 17/17을 확인했다. 읽기 전용 diff의 상대 경로 해석 오류도 기록했다. 원소스·시험·입력·기대값은 바꾸지 않았다.

세부 대조와 오류 메시지는 probe-result.json, 소스 해시는 source-inventory-check.json, 승인 범위·미완료 조건·근거 해시는 review.json에 있다.
'''
with (OUT/'review.md').open('x',encoding='utf-8',newline='\n') as f:
    f.write(md)
assert load(OUT/'review.json')['passed'] is True
assert not load(OUT/'review.json')['full_candidate_approved']
write(OUT/'verification.json',{'report_saved_and_hashes_checked':True,
    'review_json_sha256':sha(OUT/'review.json'),'review_md_sha256':sha(OUT/'review.md'),
    'probe_result_sha256':sha(OUT/'probe-result.json'),
    'source_inventory_sha256':sha(OUT/'source-inventory-check.json'),
    'held_source_files_unchanged':11,'parent_1901_writes':0,'production_fresh_calls':0})
print(json.dumps({'harness_preflight_passed':True,'full_candidate_approved':False,'new_blockers':[],
    'pending_parent_anchor':True,'review_json_sha256':sha(OUT/'review.json'),
    'review_md_sha256':sha(OUT/'review.md')},ensure_ascii=False))

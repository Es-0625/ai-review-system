"""Independent final synthetic checks, with no trial or held-out reads."""
from pathlib import Path
from copy import deepcopy
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
from evidence_validation import audit_evidence, summarize_evidence, validate_annotations
from run_comparison import evidence_explanations, protected_code_files
from doc_service.search import explain

results = []

def check(name, condition, actual=None):
    results.append({'name': name, 'passed': bool(condition), 'actual': actual})

task = {'task_id': 'REVIEW-ONLY', 'actor': 'P01', 'query': '하늘 안내판 부착 완료 여부',
        'question_form': 'completion_inquiry', 'accepted_document_ids': ['D1']}
focus = {'business_id': 'B'}
docs = {'D1': '하늘 안내판 부착은 완료했다. 구름 소식지 배포는 완료했다.'}
catalog = {'businesses': [{'business_id': 'B', 'owner': 'P01', 'aliases': ['하늘 안내판']},
                          {'business_id': 'A', 'owner': 'P01', 'aliases': ['구름 소식지']},
                          {'business_id': 'X', 'owner': 'P02', 'aliases': ['하늘 안내판']}],
           'entries': [{'evidence_id': 'E1', 'doc_id': 'D1', 'business_id': 'B',
                        'action': 'completion', 'state': 'done', 'quote': '하늘 안내판 부착은 완료했다'},
                       {'evidence_id': 'E2', 'doc_id': 'D1', 'business_id': 'A',
                        'action': 'completion', 'state': 'done', 'quote': '구름 소식지 배포는 완료했다'}]}
base = {'query_constraints': {'target_terms': ['하늘', '안내판'], 'state_kind': 'done'},
        'state': {'status': 'unknown', 'evidence': []},
        'target_evidence': {'available': True, 'kind': 'done', 'observations': []}}

def audit(exp, current_task=None, current_catalog=None, current_focus=focus):
    return audit_evidence(current_task or task, exp, current_catalog or catalog, docs, current_focus)

def exp_with(clause, ranking=False):
    exp = deepcopy(base)
    target = exp['state']['evidence'] if ranking else exp['target_evidence']['observations']
    target.append({'clause': clause, 'state': 'done'})
    return {'D1': exp}

query = '모란 카드 정산은 완료됐나요?'
def doc(text):
    return {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}}
prefix = '업무 기록\n모란 카드 정산은 검토 중이다. '
positive = explain(query, doc(prefix + '소식지 비용을 정산했다.'))
negative = explain(query, doc(prefix + '소식지 비용을 정산하지 않았다.'))
check('R1 unrelated payment cannot add inquiry state bonus',
      positive['score'] == negative['score'] and positive['state']['status'] == 'unknown'
      and positive['query_constraints']['document_role_requirement'] is None,
      {'positive_score': positive['score'], 'negative_score': negative['score']})

missing_gold = audit({'D2': deepcopy(base)})
check('R2 wholly absent gold explanation is not evidence absence',
      missing_gold['gold_explanation_unavailable'] and not missing_gold['gold_no_evidence_used'])
missing_constraint = deepcopy(base)
missing_constraint.pop('query_constraints')
check('R3 missing focus output is unavailable',
      audit({'D1': missing_constraint})['focus_target_status'] == 'unavailable')
malformed = deepcopy(base)
malformed['state']['evidence'] = [{'state': 'done'}]
check('R4 malformed ranking assertion is counted', audit({'D1': malformed})['counts']['malformed'] == 1)
null_observations = deepcopy(base)
null_observations['target_evidence']['observations'] = None
null_result = audit({'D1': null_observations})
check('Null observation list is explicit malformed output',
      null_result['counts']['malformed'] == 1 and null_result['observation_fields_missing'] == 1)
check('Other-owner identical alias does not make focus ambiguous',
      audit({'D1': deepcopy(base)})['focus_target_status'] == 'matched')
same_owner_alias = deepcopy(catalog)
same_owner_alias['businesses'][-1]['owner'] = 'P01'
check('Same-owner identical alias remains ambiguous',
      audit({'D1': deepcopy(base)}, current_catalog=same_owner_alias)['focus_target_status'] == 'ambiguous')

other = {**task, 'question_form': 'other'}
wrong_quote = '구름 소식지 배포는 완료했다'
wrong_other = audit(exp_with(wrong_quote, ranking=True), current_task=other)
check('Other task with ranking state evidence is audited including gold document',
      wrong_other['status'] == 'applicable' and wrong_other['basis'] == 'returned_state_evidence'
      and wrong_other['counts']['wrong_target'] == 1 and wrong_other['gold_wrong_evidence_used'])
check('Other task with target observation is audited',
      audit(exp_with(wrong_quote), current_task=other)['counts']['wrong_target'] == 1)
check('Other task without state evidence remains not applicable',
      audit({'D1': deepcopy(base)}, current_task=other)['status'] == 'not_applicable')
check('Malformed observation container in other task is not a clean skip',
      audit({'D1': null_observations}, current_task=other)['counts']['malformed'] == 1)
check('Missing reference is explicit unavailable',
      audit(exp_with(wrong_quote), current_task=other, current_focus=None)['status'] == 'reference_unavailable')

multi_gold = {**task, 'accepted_document_ids': ['D1', 'D2']}
partial = audit({'D1': deepcopy(base)}, current_task=multi_gold)
check('Partial multiple-gold output can have both documented conditions',
      partial['gold_explanation_unavailable'] and partial['gold_no_evidence_used'])
failed = evidence_explanations({'improved': {'execution_ok': False,
                               'candidate_explanations': exp_with('하늘 안내판 부착은 완료했다')}})
failed_audit = audit(failed)
check('Failed response cannot turn offline correct explanation into audit success',
      failed == {} and not failed_audit['gold_correct_evidence_used']
      and failed_audit['gold_explanation_unavailable'])

duplicate = exp_with('하늘 안내판 부착은 완료했다')
duplicate['D1']['state']['evidence'] = [{'clause': '하늘 안내판 부착은 완료했다'}]
check('Duplicate observation/ranking quote counted once',
      audit(duplicate)['counts']['correct_target'] == 1)
check('Mixed gold-document quote is not counted as correct-only evidence',
      audit(exp_with(docs['D1']))['counts']['mixed_targets'] == 1)
role_only = deepcopy(base)
role_only['state']['evidence'] = ['구름 소식지 정산 기록']
check('Document-role strings do not become state assertions',
      audit({'D1': role_only}, current_task=other)['status'] == 'not_applicable')

summary = summarize_evidence([wrong_other, failed_audit, null_result, missing_gold])
check('Summary keeps wrong evidence, unavailable outputs, and malformed outputs separate',
      summary['gold_wrong_evidence_tasks'] == 1 and summary['gold_correct_evidence_tasks'] == 0
      and summary['gold_explanation_unavailable_tasks'] == 2
      and summary['used_evidence_counts']['malformed'] == 1, summary['used_evidence_counts'])

source_hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in protected_code_files()}
result = {'scope': 'Independent synthetic-only final checks; no held-out reads or service trial',
          'passed': all(r['passed'] for r in results), 'checks': results,
          'protected_source_sha256': source_hashes}
destination = Path(__file__).with_name('final-boundaries-01.json')
with destination.open('x', encoding='utf8') as output:
    json.dump(result, output, ensure_ascii=False, indent=2)
print(json.dumps({'passed': result['passed'], 'checks': len(results),
                  'failed': [r for r in results if not r['passed']]}, ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)

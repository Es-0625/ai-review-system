"""Independent synthetic-only probes; no held-out inputs or service trial."""
from pathlib import Path
import copy
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'service'))
from evidence_validation import audit_evidence
from doc_service.search import explain
from doc_service.search_intent import query_constraints

task = {'task_id': 'SYNTHETIC-Q', 'actor': 'P01', 'question_form': 'completion_inquiry',
        'accepted_document_ids': ['D1'], 'query': '하늘 안내판 부착은 끝났나요?'}
focus = {'business_id': 'B'}
docs = {'D1': '하늘 안내판 부착은 완료했다.', 'D2': '구름 소식지 배포는 완료했다.'}
catalog = {'businesses': [{'business_id': 'B', 'owner': 'P01', 'aliases': ['하늘 안내판']},
                          {'business_id': 'A', 'owner': 'P01', 'aliases': ['구름 소식지']}],
           'entries': [{'evidence_id': 'E1', 'doc_id': 'D1', 'business_id': 'B',
                        'action': 'completion', 'state': 'done', 'quote': docs['D1']},
                       {'evidence_id': 'E2', 'doc_id': 'D2', 'business_id': 'A',
                        'action': 'completion', 'state': 'done', 'quote': docs['D2']}]}
base = {'query_constraints': {'target_terms': ['하늘', '안내판']},
        'state': {'status': 'unknown', 'evidence': []},
        'target_evidence': {'available': True, 'kind': 'done', 'observations': []}}

def audit(explanations):
    return audit_evidence(task, explanations, catalog, docs, focus)

def doc(text):
    return {'text': text, 'metadata': {'title': '', 'category': '', 'tags': []}}

probes = {}
probes['gold_explanation_missing_with_other_candidate'] = audit({'D2': copy.deepcopy(base)})
missing_constraints = copy.deepcopy(base)
missing_constraints.pop('query_constraints')
probes['query_constraint_output_missing'] = audit({'D1': missing_constraints})
malformed_state = copy.deepcopy(base)
malformed_state['state']['evidence'] = [{'state': 'done'}]
probes['ranking_state_missing_clause'] = audit({'D1': malformed_state})
null_observations = copy.deepcopy(base)
null_observations['target_evidence']['observations'] = None
try:
    probes['null_observations'] = audit({'D1': null_observations})
except Exception as exc:
    probes['null_observations'] = {'raised': type(exc).__name__, 'message': str(exc)}

for name, query in [
    ('mixed_case_focus', 'ABC 보고가 왔는데, XYZ 안내판 부착은 끝났나요?'),
    ('normalization_focus', 'ＡＢＣ 보고가 왔는데, ＸＹＺ 안내판 부착은 끝났나요?'),
    ('same_target_payment_inquiry', '모란 카드 정산은 완료됐나요?'),
]:
    constraints = query_constraints(query)
    probes[name] = {'query': query, 'constraints': constraints,
                    'focus_is_raw_substring': constraints['focus_text'] in query}

query = '모란 카드 정산은 완료됐나요?'
for name, body in [
    ('unrelated_payment_positive', '업무 기록\n모란 카드 정산은 검토 중이다. 소식지 비용을 정산했다.'),
    ('unrelated_payment_negative', '업무 기록\n모란 카드 정산은 검토 중이다. 소식지 비용을 정산하지 않았다.'),
]:
    probes[name] = {'body': body, 'explanation': explain(query, doc(body))}

sources = ['evidence_validation.py', 'service/doc_service/search_focus.py',
           'service/doc_service/search_scope.py', 'service/doc_service/search_intent.py']
result = {'data_scope': 'Synthetic data authored inside this review only; no held-out reads',
          'source_sha256': {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
          'probes': probes}
destination = Path(__file__).with_name(sys.argv[1] if len(sys.argv) > 1 else 'probe-results-01.json')
with destination.open('x', encoding='utf8') as file:
    json.dump(result, file, ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False, indent=2))

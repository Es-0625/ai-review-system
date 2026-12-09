"""Independent synthetic review probes; no holdout or comparison-run access."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain
from doc_service.dispatcher import Service


def doc(text, title=None, tags=None):
    return {'text': text, 'metadata': {'title': title or text.splitlines()[0],
            'category': '업무보고', 'tags': tags or []}}


def summarize(query, text):
    result = explain(query, doc(text))
    return {'query': query, 'text': text, 'score': result['score'],
            'constraints': result['query_constraints'],
            'state': result['state'], 'time': result['time']}


examples = {
    'approval_future_heading': ('모란 최종 승인 문서', '모란 최종 승인 예정\n승인은 다음 주에 진행할 계획이다.'),
    'approval_contradicted_body': ('모란 최종 승인 문서', '모란 최종 승인\n승인하지 않았다. 아직 검토 중이다.'),
    'payment_future_heading': ('모란 실제 지급 정산', '모란 정산 계획\n대금을 다음 달에 지급할 예정이다.'),
    'payment_future_body': ('모란 실제 지급 정산', '모란 업무 기록\n실제 지급 예정일은 12월 5일이다.'),
    'same_clause_other_action': ('모란 배포 완료 기록', '모란 업무 기록\n배포를 준비하고 대금 지급을 완료했다.'),
    'partial_all': ('모란 교육을 모두 완료한 기록', '모란 교육 기록\n전체 교육의 일부 과정만 완료했다.'),
    'nonnegative_completion': ('모란 배포 완료 기록', '모란 배포 기록\n배포를 문제없이 완료했다.'),
    'question_done': ('모란 배포 완료 여부 기록', '모란 배포 기록\n배포를 완료했다.'),
    'question_pending': ('모란 배포 완료 여부 기록', '모란 배포 기록\n배포를 완료하지 않았다.'),
    'foreign_event_date': ('모란 3월 8일 배포 완료', '모란 배포 완료\n배포를 3월 9일 완료했다. 회의는 3월 8일 열었다.'),
    'same_event_date': ('모란 3월 8일 배포 완료', '모란 배포 완료\n배포를 3월 8일 완료했다. 회의는 3월 9일 열었다.'),
    'future_event_date': ('모란 3월 8일 배포 완료', '모란 배포 완료\n배포를 3월 9일 완료했다. 3월 8일은 배포 완료 예정일이었다.'),
    'year_not_matched': ('모란 2025년 3월 8일 배포 완료', '모란 배포 완료\n배포를 2026년 3월 8일 완료했다.'),
    'regex_name_boundary': ('모란 배포 완료 기록', '모란 배포 기록\n박완료 담당자가 참석했다.'),
}
output = {'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (ROOT / 'service/doc_service').glob('*.py')},
          'semantic': {name: summarize(*args) for name, args in examples.items()}}

base = doc('모란 일정\n모란 초기 제안을 작성했다.', tags=['모란 일정'])
repeat = copy.deepcopy(base)
repeat['text'] = '모란 일정\n모란 일정\n모란 일정\n모란 일정\n모란 초기 제안을 작성했다.'
output['body_duplicate_role_window'] = [explain('모란 초기 제안 초안', d) for d in (base, repeat)]
simple = doc('모란 배포\n배포를 완료했다.', tags=['모란 배포'])
repeat_simple = copy.deepcopy(simple)
repeat_simple['text'] += '\n배포를 완료했다.\n배포를 완료했다.'
repeat_simple['metadata']['title'] *= 10
repeat_simple['metadata']['tags'] *= 10
output['duplicate_same_evidence_scores'] = [explain(q, d)['score'] for q, d in (
    ('모란 배포 완료', simple), ('모란 배포 완료 완료', repeat_simple))]
nfd = copy.deepcopy(simple)
nfd['text'] = unicodedata.normalize('NFD', nfd['text'])
nfd['metadata']['title'] = unicodedata.normalize('NFD', nfd['metadata']['title'])
output['normalization_scores'] = [explain('모란 배포 완료', d)['score'] for d in (simple, nfd)]

output['service'] = {}
for mode in ('body', 'metadata', 'improved'):
    with tempfile.TemporaryDirectory(prefix='p1r-independent-review-') as temp:
        state = Path(temp) / 'state'
        svc = Service(ROOT / 'dev/bundle/assets', state, search_mode=mode)
        def call(rid, operation, args, token='synthetic-P01-token'):
            return svc.dispatch({'request_id': rid, 'token': token, 'op': operation, 'args': args})
        result = {}
        result['ingest'] = call('i', 'ingest', {'path': 'assets/pdf/R031.pdf', 'client_document_id': 'R031'})['ok']
        result['process'] = call('p', 'process', {'doc_id': 'R031', 'expected_version': 1})['ok']
        result['backup'] = call('b', 'backup', {'snapshot_name': 'review'})
        result['restore'] = call('r', 'restore', {'snapshot_name': 'review'})
        result['first_search'] = call('q', 'search', {'query': '해오름'})
        result['first_queries'] = svc.repo.usage('P01')['monthly_queries']
        result['retry_search'] = call('q', 'search', {'query': '해오름'})
        result['retry_queries'] = svc.repo.usage('P01')['monthly_queries']
        result['foreign_search'] = call('f', 'search', {'query': '해오름'}, 'synthetic-P02-token')
        result['invalid_token'] = call('bad', 'search', {'query': '해오름'}, 'not-a-token')
        svc.close()
        reopened = Service(ROOT / 'dev/bundle/assets', state, search_mode=mode)
        result['reopened_mode'] = reopened.search_mode
        result['reopened_index_count'] = len(reopened.repo.rows('search_index', 'P01'))
        reopened.close()
        try:
            switched = Service(ROOT / 'dev/bundle/assets', state, search_mode=('metadata' if mode != 'metadata' else 'improved'))
        except ValueError as exc:
            result['mode_switch_rejection'] = str(exc)
        else:
            switched.close()
            result['mode_switch_rejection'] = None
        output['service'][mode] = result

print(json.dumps(output, ensure_ascii=False, indent=2))

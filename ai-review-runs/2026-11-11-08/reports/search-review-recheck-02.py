"""Recheck initial findings and narrowly probe remaining support claims."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
buffer = io.StringIO()
with contextlib.redirect_stdout(buffer):
    runpy.run_path(str(ROOT / 'reports/search-review-probe-01.py'), run_name='__main__')
baseline = json.loads(buffer.getvalue())
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain, clauses


def case(query, text):
    result = explain(query, {'text': text, 'metadata': {'title': text.splitlines()[0], 'category': '업무', 'tags': []}})
    return {'query': query, 'text': text, 'clauses': clauses(text), 'result': result}


extra = {
    'approval_mixed': case('모란 최종 승인 문서', '모란 최종 승인\n설계안은 승인했다. 배포안은 승인하지 않았다.'),
    'approval_topic_is_not_assertion': case('모란 최종 승인 문서', '모란 최종 승인\n승인 담당자는 김담당이다. 승인하지 않았다.'),
    'completion_percentage': case('모란 교육을 모두 완료한 기록', '모란 교육 기록\n전체 교육 완료율은 40%이다.'),
    'completion_target': case('모란 배포 완료 기록', '모란 배포 기록\n이번 주의 완료 목표는 배포이다.'),
    'cross_year_binding': case('모란 2025년 3월 8일 배포 완료', '모란 배포 완료\n2025년 3월 9일 배포를 완료했다. 2026년 3월 8일 배포를 완료했다.'),
    'matching_year_binding': case('모란 2025년 3월 8일 배포 완료', '모란 배포 완료\n2025년 3월 8일 배포를 완료했다. 2026년 3월 9일 배포를 완료했다.'),
}
summary = {
    'source_sha256': baseline['source_sha256'],
    'initial_semantic_recheck': {k: {'score': v['score'], 'state': v['state']['status'], 'time': v['time']['status'],
                                    'query_state': v['constraints']['state']} for k, v in baseline['semantic'].items()},
    'initial_duplicate_role_recheck': [v['score'] for v in baseline['body_duplicate_role_window']],
    'initial_normalization_recheck': baseline['normalization_scores'],
    'initial_duplicates_recheck': baseline['duplicate_same_evidence_scores'],
    'restore_recheck': {mode: result['restore'] for mode, result in baseline['service'].items()},
    'additional_probes': extra,
}
output = ROOT / 'reports/search-review-recheck-02.json'
with output.open('x', encoding='utf-8') as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps(summary, ensure_ascii=False, indent=2))

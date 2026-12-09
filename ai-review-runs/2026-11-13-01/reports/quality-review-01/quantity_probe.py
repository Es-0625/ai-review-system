"""Independent exact-count grounding probes; no input fixtures are read."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'service'))
sys.path.insert(0, str(ROOT))
from doc_service.search_intent import explain
from scope_validation import valid_scope

CASES = [
    ('plain_integer_control', '수온 계기 교체 500대 전체를 완료한 기록', '수온 계기 교체 500대 전체는 완료했다.', 'supported'),
    ('grouped_integer_suffix', '수온 계기 교체 500대 전체를 완료한 기록', '수온 계기 교체 1,500대 전체는 완료했다.', 'unknown'),
    ('single_counter_range', '수온 계기 교체 4대 전체를 완료한 기록', '수온 계기 교체 3~4대 전체는 완료했다.', 'unknown'),
    ('negative_integer', '수온 계기 교체 5대 전체를 완료한 기록', '수온 계기 교체 -5대 전체는 완료했다.', 'unknown'),
    ('inconsistent_part_total', '수온 계기 열 대 중 앞 열두 대 교체를 완료한 기록', '수온 계기 열 대 중 앞 열두 대 교체는 완료했다.', 'unknown'),
]


def main():
    rows = []
    for name, query, body, expected in CASES:
        result = explain(query, dict(text=body, metadata=dict(title='', category='', tags=[])))
        observations = result['target_evidence']['observations']
        rows.append(dict(name=name, query=query, body=body, expected_status=expected,
                         actual_status=result['requirement_fit']['status'],
                         requested_scope=result['query_constraints']['requested_scope'],
                         observations=observations,
                         claimed_scopes_schema_valid=[valid_scope(item['claim_scope']) for item in observations],
                         passed=result['requirement_fit']['status'] == expected))
    output = dict(rows=rows, source_sha256={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                           for name in ('service/doc_service/completion_scope.py', 'service/doc_service/search_intent.py', 'scope_validation.py')})
    with Path(sys.argv[1]).open('x', encoding='utf-8') as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps([dict(name=r['name'], actual=r['actual_status'], expected=r['expected_status'],
                          passed=r['passed'], scopes_valid=r['claimed_scopes_schema_valid']) for r in rows], ensure_ascii=False))


if __name__ == '__main__':
    main()

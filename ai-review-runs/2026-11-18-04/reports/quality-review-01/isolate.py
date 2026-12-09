"""Run the same four controlled examples against old and new pure functions."""
import json
import sys
from pathlib import Path

d = Path(__file__).resolve().parent
root = d.parents[1]
version, = sys.argv[1:]
assert version in ('03', '04')
sys.path.insert(0, str(root.parent / ('2026-11-18-' + version) / 'service'))
from doc_service.search_intent import query_constraints, target_evidence, scoped_state_fit

rows = []
for club in ('연극 모임', '연극 교실'):
    for place in ('작은 마당', '중앙 마당'):
        q = f'{club}이 {place}을 써도 된다고 허가받은 자료를 보내 주세요.'
        body = f'아람 {club}에게 8월 12일자로 {place} 사용 허가를 내줬습니다.'
        req = query_constraints(q)
        evidence = target_evidence(req, body)
        rows.append(dict(q=q, body=body, target=req['target_expression'], desired=req['state_requirement'],
                         source_facts=[i['source_approval'] for field in ('observations','excluded_evidence')
                                       for i in evidence[field] if 'source_approval' in i],
                         status=scoped_state_fit(req, body, evidence)['status']))
with (d / ('isolation-' + version + '.json')).open('x', encoding='utf8') as file:
    json.dump(rows,file,ensure_ascii=False,indent=2)
print([(r['desired'], len(r['source_facts']), r['status']) for r in rows])

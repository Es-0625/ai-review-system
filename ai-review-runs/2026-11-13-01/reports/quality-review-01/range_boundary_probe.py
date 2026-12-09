"""Residual range guard probes, using supported numbers and counter tokens."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import explain

CASES = ['세~네 대', '세 ~ 네 대', '3~네 대', '세~4대', '세 대~네 대', '3대~4대']

rows = []
for expression in CASES:
    query = '수온 계기 교체 전체를 완료한 기록'
    body = f'수온 계기 교체 {expression} 전체는 완료했다.'
    result = explain(query, dict(text=body, metadata=dict(title='', category='', tags=[])))
    observations = result['target_evidence']['observations']
    valid = (len(observations) == 1 and observations[0]['observed_state'] == 'done'
             and observations[0]['claim_scope']['extent'] == 'unspecified'
             and expression in observations[0]['claim_scope']['expression']
             and result['requirement_fit']['status'] == 'unknown')
    rows.append(dict(expression=expression, query=query, body=body,
                     fit=result['requirement_fit']['status'], observations=observations, passed=valid))
with Path(sys.argv[1]).open('x', encoding='utf-8') as stream:
    json.dump(rows, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps([dict(expression=row['expression'], fit=row['fit'], passed=row['passed']) for row in rows], ensure_ascii=False))

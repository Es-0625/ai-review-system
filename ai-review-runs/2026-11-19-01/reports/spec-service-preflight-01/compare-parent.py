"""Isolated import of the immutable parent09 service for regression attribution."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True
REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
PARENT = ROOT.parent/'2026-11-18-09'
sys.path.insert(0,str(PARENT/'service'))
from doc_service.search import explain
import doc_service.search

source = json.loads((REPORT/'probe-results.json').read_text(encoding='utf8'))
rows = []
for item in source['rows']:
    result = explain(item['query'],{'text':item['body'],
                     'metadata':{'category':'미분류','title':'가상 경계 대조','tags':[]}})
    rows.append({'case':item['case'], 'parent_decision':result['decision'],
                 'current_decision':item['response']['data']['answer_status'],
                 'parent_evidence':result['evidence'],
                 'current_evidence':item['explanation']['evidence'],
                 'expected_public':item['expected_public'],
                 'decision_changed':result['decision'] != item['response']['data']['answer_status']})
with (REPORT/'parent09-comparison.json').open('x',encoding='utf8') as dest:
    json.dump({'parent_module':doc_service.search.__file__, 'fresh_semantic_contents_read':False,
               'rows':rows, 'scope':'Pure saved-text comparison; no parent search API run or parent writes.'}, dest,
              ensure_ascii=False,indent=2)
print(json.dumps([{'case':r['case'],'parent':r['parent_decision'],'current':r['current_decision']}
                  for r in rows if r['decision_changed'] or not r['expected_public']],ensure_ascii=False))

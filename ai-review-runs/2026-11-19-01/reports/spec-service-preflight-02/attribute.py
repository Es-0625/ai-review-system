"""Attribute only the newly found parent/sub-operation boundary to old sources."""
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
mode=sys.argv[1]
assert mode in ('parent09','stage15')
source=ROOT.parent/'2026-11-18-09' if mode=='parent09' else ROOT/'reports/implementation-15/source'
sys.path.insert(0,str(source/'service'))
from doc_service.search import explain
import doc_service.search
data=json.loads((REPORT/'recheck-result.json').read_text('utf8'))
rows=[]
for case in data['rows']:
    if case['case'] not in ('explicit_suboperation_positive','suboperation_not_parent_completion'):continue
    result=explain(case['query'],{'text':case['body'],
                   'metadata':{'category':'미분류','title':'가상 경계 대조','tags':[]}})
    rows.append({'case':case['case'],'decision':result['decision'],'evidence':result['evidence']})
report={'module':doc_service.search.__file__,'source':mode,'rows':rows,
        'scope':'Pure function attribution only; no parent or development search and no source writes.'}
with (REPORT/(mode+'-suboperation.json')).open('x',encoding='utf8') as dest:
    json.dump(report,dest,ensure_ascii=False,indent=2)
print(json.dumps({'source':mode,'decisions':[(r['case'],r['decision']) for r in rows]},ensure_ascii=False))

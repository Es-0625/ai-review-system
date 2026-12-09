"""Explicit totals with newly supported names, using immutable initial code."""
import importlib,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def load(name,root):
    spec=importlib.util.spec_from_file_location(name,root/'service/doc_service/__init__.py',submodule_search_locations=[str(root/'service/doc_service')])
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m)
    return importlib.import_module(name+'.completion_scope'),importlib.import_module(name+'.search_intent')
new,new_intent=load('numeric_snapshot',ROOT/'reports/dev-01/code-snapshot')
old,old_intent=load('numeric_old',ROOT.parent/'2026-11-13-01')
texts=['열 묶음 중 하류 세 묶음','세 묶음 중 하류 네 묶음','열 칸 중 하류 여덟 권',
       '세 개 중 a구역 네 개','열 개 중 a구역 세 개']
rows=[]
for text in texts:
    q='은하 표찰 대조에서 '+text+'을 완료한 기록'
    doc={'text':'은하 표찰 대조에서 '+text+'을 완료했다.','metadata':{'title':'','category':'','tags':[]}}
    rows.append({'text':text,'new_scope':new.extract_scope(text),'old_scope':old.extract_scope(text),
                 'new_explain':new_intent.explain(q,doc),'old_explain':old_intent.explain(q,doc)})
with (OUT/'numeric-results.json').open('x',encoding='utf8') as f:json.dump(rows,f,ensure_ascii=False,indent=2)
for r in rows:print(r['text'],r['new_scope'],'fit',r['new_explain']['requirement_fit']['status'],'old',r['old_scope'])

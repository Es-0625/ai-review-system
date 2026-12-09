"""Probe the immutable pre-fix dev snapshot, plus authorized dev evidence."""
import importlib,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from evidence_validation import audit_evidence
def package(name,root):
    spec=importlib.util.spec_from_file_location(name,root/'service/doc_service/__init__.py',submodule_search_locations=[str(root/'service/doc_service')])
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    return importlib.import_module(name+'.search_intent'),importlib.import_module(name+'.completion_scope'),importlib.import_module(name+'.search_focus')
new,scope,focus_parser=package('review_snapshot',ROOT/'reports/dev-01/code-snapshot')
old,old_scope,old_focus=package('review_old2',ROOT.parent/'2026-11-13-01')
def read(path):return json.loads(path.read_text(encoding='utf8'))
docs={d['doc_id']:d for d in read(ROOT/'dev/bundle/assets/documents.json')}
tasks={t['task_id']:t for t in read(ROOT/'dev/bundle/tasks.json')}
focus={f['task_id']:f for f in read(ROOT/'dev/annotations/task-focus.json')['rows']}
catalog=read(ROOT/'dev/annotations/evidence-catalog.json')
texts={d['doc_id']:d['expected_text'] for d in docs.values()}
result={'code_source':'reports/dev-01/code-snapshot','holdout_reads':0,'search_calls':0,'dev':[]}
for task_id,doc_id in [('AB016','AA012'),('AB041','AA020')]:
    q=tasks[task_id]['query'];source=docs[doc_id]['expected_text'];doc={'text':source,'metadata':{'title':'','category':'','tags':[]}}
    now=new.explain(q,doc);prior=old.explain(q,doc)
    result['dev'].append({'task_id':task_id,'doc_id':doc_id,'query':q,'source':source,
      'new':now,'old':prior,'parsed_scope_new':scope.extract_scope(q),'parsed_scope_old':old_scope.extract_scope(q),
      'neutral_new':scope.scope_neutral_text(q),'neutral_old':old_scope.scope_neutral_text(q),
      'focus':focus_parser.question_focus(q),'annotation':focus[task_id],
      'audit_new':audit_evidence(tasks[task_id],{doc_id:now},catalog,texts,focus[task_id]),
      'catalog':[e for e in catalog['entries'] if e['doc_id']==doc_id]})
with (OUT/'followup-results.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
for d in result['dev']:
    print(d['task_id'],d['query'])
    print('neutral new',d['neutral_new'],'old',d['neutral_old'])
    print('scope new',d['parsed_scope_new'],'old',d['parsed_scope_old'])
    print('focus',d['focus'])
    print('constraints',d['new']['query_constraints'])
    for o in d['new']['target_evidence']['observations']:print('observation',o)
    print('audit',d['audit_new'])

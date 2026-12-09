"""Independent specification probes. Reads only code and authorized dev copies."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-13-01'
OUT = Path(__file__).resolve().parent


def package(name, root):
    spec = importlib.util.spec_from_file_location(name, root/'service/doc_service/__init__.py',
        submodule_search_locations=[str(root/'service/doc_service')])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return importlib.import_module(name+'.search_intent'), importlib.import_module(name+'.completion_scope')


NEW, SCOPE = package('review_new', ROOT)
PREV, PREV_SCOPE = package('review_previous', OLD)


def document(text):
    return {'text':text, 'metadata':{'title':'','category':'','tags':[]}}


def explain(module, query, text):
    result = module.explain(query, document(text))
    return {key:result[key] for key in ('target_evidence','requirement_fit','query_constraints')}


alias = '은하 표찰 대조를 별표라고 부른다. '
query = '은하 표찰 대조를 완료한 문서'
cases = [
    ('alias_direct', query, alias+'별표를 완료했다.', 'done'),
    ('alias_reference_other_subject', query, alias+'달빛 목록은 별표를 참고해 대조를 마쳤다.', 'no_target_observation'),
    ('alias_relative_modifier_other_subject', query, alias+'별표를 관리하는 달빛 목록 대조를 완료했다.', 'no_target_observation'),
    ('alias_comparison_other_subject', query, alias+'별표와 비교한 달빛 목록 대조를 완료했다.', 'no_target_observation'),
    ('alias_two_subjects', query, alias+'별표와 달빛 목록 대조 가운데 하나를 완료했다.', 'unknown'),
    ('alias_declared_but_new_action', query, alias+'별표 검수를 완료했다.', 'no_target_observation'),
    ('adjacent_parallel_comma', query, '은하 표찰, 달빛 목록 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.', 'no_target_observation'),
    ('adjacent_but_other_scope', query, '은하 표찰 대조를 완료했다. 다른 기관의 앞 세 묶음을 대조 완료했다.', 'no_added_target_observation'),
    ('reported_direct', query, '은하 표찰 대조를 마쳤다고 기록이 있다.', 'done'),
    ('reported_unverified', query, '은하 표찰 대조를 마쳤다고 기록이 있으나 확인되지 않았다.', 'uncertain'),
    ('reported_unreliable', query, '은하 표찰 대조를 마쳤다고 적혀 있다 해도 믿을 수 없다.', 'uncertain'),
    ('reported_hypothetical', query, '은하 표찰 대조를 마쳤다고 보고했다 치자.', 'uncertain'),
    ('reported_counterfactual', query, '은하 표찰 대조를 마쳤다고 보고했다 하더라도 사실이 아니다.', 'uncertain'),
]
probes = []
for name, question, source, expected in cases:
    probes.append({'name':name,'query':question,'source':source,'expected_semantic_boundary':expected,
                   'new':explain(NEW,question,source),'old':explain(PREV,question,source)})

numeric = []
for text in ('1,000묶음 전부','2.5칸 모두','-3권 전체','한~세 구간 전부','0종 모두',
             '열 칸 중 여덟 권','세 묶음 중 네 묶음', '열 묶음 중 앞 세 묶음',
             '열 묶음 중 젖은씨 구역 세 묶음','열 묶음 중 앞쪽 세 묶음',
             '열 묶음 중 하류 세 묶음','1e3권 전부','1:3권 전부','1_000권 전부'):
    numeric.append({'text':text,'new':SCOPE.extract_scope(text),'old':PREV_SCOPE.extract_scope(text)})

docs={d['doc_id']:d for d in json.loads((ROOT/'dev/bundle/assets/documents.json').read_text(encoding='utf8'))}
tasks={t['task_id']:t for t in json.loads((ROOT/'dev/bundle/tasks.json').read_text(encoding='utf8'))}
dev=[]
for task_id, doc_id in [('AB004','AA006'),('AB018','AA012'),('AB041','AA020')]:
    dev.append({'task_id':task_id,'doc_id':doc_id,'query':tasks[task_id]['query'],
                'source':docs[doc_id]['expected_text'],
                'new':explain(NEW,tasks[task_id]['query'],docs[doc_id]['expected_text']),
                'old':explain(PREV,tasks[task_id]['query'],docs[doc_id]['expected_text'])})

result={'probes':probes,'numeric':numeric,'dev':dev,'holdout_reads':0,'search_dispatch_calls':0}
with (OUT/'probe-results.json').open('x',encoding='utf8') as stream:
    json.dump(result,stream,ensure_ascii=False,indent=2)
for row in probes:
    print(row['name'], 'new',[(x['observed_state'],x['scope']['reason']) for x in row['new']['target_evidence']['observations']],
          'old',[(x['observed_state'],x['scope']['reason']) for x in row['old']['target_evidence']['observations']])
for row in numeric:
    print(row['text'], row['new'])

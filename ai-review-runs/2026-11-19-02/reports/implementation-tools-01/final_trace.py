import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'service'))
from doc_service.search import explain
stage=Path(sys.argv[1])
def read(path):return json.loads(Path(path).read_text('utf8'))
def write(file,obj):
    with (stage/file).open('x',encoding='utf8') as f:json.dump(obj,f,ensure_ascii=False,indent=1)
parent=Path('../2026-11-19-01/reports')
prior=read(parent/'implementation-24/original-priorities.json')
docs={d['doc_id']:d['expected_text'] for d in read('dev/bundle/assets/documents.json')}
md={d['doc_id']:d['recorded_ai_response'] for d in read('dev/bundle/assets/metadata.json')}
for old in prior:
    d=old['doc'];current=explain(old['query'],{'text':docs[d],'metadata':md[d]})
    old.update(matched_decision=current['decision']==old['decision'],matched_evidence=json.loads(json.dumps(current['evidence']))==old['evidence'])
assert all(r['matched_decision'] and r['matched_evidence'] for r in prior)
write('original-priorities.json',prior)
analysis=read(parent/'implementation-postfresh-analysis-01.json')
byid={r['id']:r for r in read(stage/'recovery-dev.json')}
traces=[{'id':t['id'],'query':t['query'],'prior_group':t['analysis_group'],'prior_source':t['exact_source_spans'],'first_accepted_public':byid[t['id']]['rank'],'first_accepted_candidate':byid[t['id']]['candidate_rank'],'pub_evidence':byid[t['id']]['data']['results']} for t in analysis['positive_misses']]
write('recovery-50-trace.json',traces)
print(len(traces),sum(t['first_accepted_public']==1 for t in traces),[r['task'] for r in prior])

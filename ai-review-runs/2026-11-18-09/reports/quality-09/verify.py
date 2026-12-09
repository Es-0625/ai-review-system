"""Verify immutable source, ranks, provenance, and exact public and nested citations."""
import hashlib,json
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2)
R=ROOT/'reports'
spec=read(R/'specification-09/review.json')
assert sha(R/'specification-09/review.json')=='05b7cfb19f0817e85d848e611047188e9aeadbd81cae66e747036641ff0a3bf5' and spec['passed']
hr=read(R/'harness-quality-04/review.json')
for n,h in hr['inspected_snapshot_sha256'].items():assert sha(ROOT/n)==h
out={'reused_harness_files':len(hr['inspected_snapshot_sha256']),'sets':{},'suites':{}}
for dataset,name,field in [('current-dev','development','approval_bindings'),('promoted-dev','promoted','promoted_approval_bindings')]:
    D=R/(name+'-09')
    m=read(D/'run-input-manifest.json')
    assert m['dataset']==dataset
    b={n:sha(D/n) for n in ['run-input-manifest.json','paired-results.jsonl']}
    indexed={e['path']:e['sha256'] for e in m['files']}
    code={p.relative_to(D/'code-snapshot').as_posix():sha(p) for p in (D/'code-snapshot').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    assert len(code)==127 and all(indexed[n]==h for n,h in code.items())
    assert {**b,'code_sha256':code}==spec[field]
    sem=read(R/f'semantic-{name}-09.json');audit=read(R/f'{name}-audit-09.json')
    assert b==sem['bindings']==audit['bindings'] and all(v['passed'] for v in audit['gates'].values())
    book={s['task_id']:s for s in sem['rows']}
    docs={s['doc_id']:s for s in read(ROOT/dataset/'bundle/assets/documents.json')}
    md={s['doc_id']:s['recorded_ai_response'] for s in read(ROOT/dataset/'bundle/assets/metadata.json')}
    paired=[json.loads(s) for s in (D/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
    assert len(book)==len(paired)==72
    count=Counter()
    for x in paired:
        res=x['improved']['response']
        assert all(x[arm]['response']['ok'] for arm in ('body','metadata','improved'))
        d=res['data']
        for lane in ('results','candidates'):
            ids=[row['doc_id'] for row in d[lane]]
            assert all(docs[n]['owner']==x['actor'] for n in ids)
            if x['answerability']=='answerable':
                for k in [1,3]:
                    count[f'{lane}_hit{k}']+=int(bool(set(ids[:k])&set(x['accepted_document_ids'])))
            elif lane=='results':count['noanswer_empty']+=int(not ids)
        assert [v['doc_id'] for v in book[x['task_id']]['results']]==[v['doc_id'] for v in d['results']]
        for row,judged in zip(d['results'],book[x['task_id']]['results']):
            doc=docs[row['doc_id']]
            assert row['doc_id'] in x['accepted_document_ids']
            def walk(e,nested):
                if isinstance(e,list):
                    for v in e:walk(v,nested)
                elif isinstance(e,dict):
                    if 'quote' in e:
                        source=md[row['doc_id']]['tags'][e['metadata_index']] if e.get('source')=='metadata.tags' else doc['expected_text']
                        assert source[e['start']:e['end']]==e['quote']
                        count['nested' if nested else 'public']+=1
                    for v in e.values():
                        if isinstance(v,(list,dict)):walk(v,True)
            assert len(row['evidence'])==len(judged['evidence']) and all(e['supported'] for e in judged['evidence'])
            walk(row['evidence'],False)
    out['sets'][dataset]={'candidate':D.name,'counts':dict(count),'audit_gates':len(audit['gates']),'semantic_bindings':b,
                          'protected_files':len(code),'active_source_changes_after_initial_api':sorted(n for n,h in code.items() if sha(ROOT/n)!=h)}
for suite in ('search','service'):
    d=R/f'final-{suite}-09'
    result=read(d/'result.json');provenance=read(d/'source-provenance.json')
    assert provenance['unchanged'] and provenance['exit_code']==0 and provenance['result_sha256']==sha(d/'result.json')
    files={v['path']:v['sha256'] for v in provenance['files']}
    assert set(provenance['code_paths'])==set(code) and all(files[n]==h for n,h in code.items())
    assert result['executed']==result['passed']==len(set(result['successful_tests']))==len(result['successful_tests'])
    out['suites'][suite]={'passed':result['passed'],'protected_source_and_fixture_count':len(files),'result_sha256':sha(d/'result.json')}
proof=read(R/'known-errors-proof-09.json')
assert len(proof['cases'])==7 and all(v['passed'] for v in proof['cases'].values())
assert proof['bindings']['paired-results.jsonl']==out['sets']['current-dev']['semantic_bindings']['paired-results.jsonl']
assert proof['bindings']['search-test-result.json']==out['suites']['search']['result_sha256']
out['known_errors']=7
write(P/'verification.json',out)
print(out)







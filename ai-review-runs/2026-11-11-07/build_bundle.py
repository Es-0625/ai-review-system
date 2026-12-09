"""Materialize the reviewed, pre-search fictional packet; no performance tuning."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import textwrap
import sys
import pymupdf

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.provider import validate_metadata
from doc_service.search import tokenize

def load(path):return json.loads(path.read_text(encoding='utf8'))
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_inputs(source,metadata,tasks):
    assert len(source)==len(metadata)==36 and len(tasks)==60
    documents={d['doc_id']:d for d in source}
    assert set(documents)=={m['doc_id'] for m in metadata}
    for m in metadata:
        validate_metadata(m['recorded_ai_response'])
        assert 3<=len(m['recorded_ai_response']['tags'])<=5
        assert m['version']==1
        assert not any(doc_id in json.dumps(m['recorded_ai_response'],ensure_ascii=False) for doc_id in documents)
    expected_kinds={'direct_fact':2,'status_version':2,'purpose_paraphrase':2,'terse_ambiguous':1,'token_variant':1,'unanswerable':2}
    assert len({t['task_id'] for t in tasks})==60
    for family in {d['family_id'] for d in source}:
        subset=[t for t in tasks if t['family_id']==family]
        assert Counter(t['kind'] for t in subset)==expected_kinds
    assert Counter(t['actor'] for t in tasks)=={'P01':20,'P02':20,'P03':20}
    answer_counts=Counter(t['answerability'] for t in tasks)
    assert answer_counts=={'answerable':48,'unanswerable':12}, 'answerability distribution'
    for t in tasks:
        assert tokenize(t['query']) and not any(i in t['query'] for i in documents)
        accepted=t['accepted_document_ids']
        assert len(accepted)==len(set(accepted))
        assert bool(accepted)==(t['answerability']=='answerable')
        assert (t['kind']=='unanswerable')==(t['answerability']=='unanswerable')
        assert all(documents[i]['owner']==t['actor'] for i in accepted)
        if t['kind']=='terse_ambiguous':assert len(accepted)>=2
        assert t['gold_rationale'] and t['intent']
    return {'documents':len(source),'metadata':len(metadata),'tasks':len(tasks),
            'answerable':answer_counts['answerable'],'unanswerable':answer_counts['unanswerable']}

def main():
    bundle=ROOT/'bundle'
    if bundle.exists():raise SystemExit('Preserve existing materialized bundle; do not rebuild over it')
    source=load(ROOT/'authoring/documents-source.json')['documents']
    metadata=load(ROOT/'authoring/metadata-raw.json')['rows']
    tasks=load(ROOT/'authoring/queries-reviewed.json')['rows']
    counts=validate_inputs(source,metadata,tasks)
    (bundle/'assets/pdf').mkdir(parents=True)
    runtime=load(ROOT.parent/'2026-11-11-06/bundle/runtime-contract.json')
    write(bundle/'runtime-contract.json',{'runtime_id':'P1R-SIMSEARCH-1-runtime','source_runtime_sha256':sha(ROOT.parent/'2026-11-11-06/bundle/runtime-contract.json'),
        'token_map':runtime['token_map'],'test_admin_token':runtime['test_admin_token'],'configuration':runtime['configuration'],
        'scope':'Same functional tokens, quotas and clock as C v4; new fictional documents for paired comparison.'})
    font=Path('C:/Windows/Fonts/malgun.ttf')
    assert font.is_file()
    pdf_rows=[];checks=[]
    for doc in source:
        wrapped='\n'.join('\n'.join(textwrap.wrap(line,width=46,break_long_words=False,break_on_hyphens=False)) for line in doc['text'].splitlines())
        path=bundle/'assets/pdf'/f"{doc['doc_id']}.pdf"
        with pymupdf.open() as pdf:
            page=pdf.new_page(width=595,height=842)
            page.insert_text((44,55),wrapped,fontname='SyntheticKorean',fontfile=str(font),fontsize=10,lineheight=1.65)
            pdf.set_metadata({'title':doc['source_label'],'author':'Synthetic retrieval comparison','subject':'Fictional P1R-SIMSEARCH-1'})
            pdf.subset_fonts();pdf.save(path,garbage=4,deflate=True)
        with pymupdf.open(path) as pdf:
            actual='\n'.join(p.get_text('text').strip() for p in pdf)
            assert actual==wrapped, f"PDF text mismatch: {doc['doc_id']}"
            assert pdf.page_count==1 and path.stat().st_size<=5242880
        pdf_rows.append({'doc_id':doc['doc_id'],'owner':doc['owner'],'version':1,'path':f"assets/pdf/{doc['doc_id']}.pdf",'filename':path.name,
                         'mime':'application/pdf','expected_text':wrapped,'sha256':sha(path),'family_id':doc['family_id']})
        checks.append({'doc_id':doc['doc_id'],'pages':1,'bytes':path.stat().st_size,'text_exact':True,'source_tokens_unchanged':tokenize(wrapped)==tokenize(doc['text'])})
    assert all(c['source_tokens_unchanged'] for c in checks)
    write(bundle/'assets/documents.json',pdf_rows)
    write(bundle/'assets/metadata.json',[{k:m[k] for k in ('doc_id','version','recorded_ai_response')} for m in metadata])
    write(bundle/'assets/unsupported_inputs.json',[])
    write(bundle/'tasks.json',tasks)
    write(ROOT/'reports/input-validation.json',{'passed':True,**counts,
          'family_kind_balance':True,'owner_balance':True,'metadata_schema_valid':True,'query_ids_not_doc_ids':True,
          'gold_ownership_valid':True,'pdf_checks':checks,'font':str(font),'font_sha256':sha(font),
          'semantics_review':'authoring/query-review.md and authoring/pre-freeze-review.md; structural validation is not independent real-user truth'})
    print(json.dumps({'documents':len(pdf_rows),'tasks':len(tasks),'pdf_text_exact':len(checks)}))

if __name__=='__main__':main()

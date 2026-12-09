"""Materialize held-out inputs only AFTER the implementation is sealed."""
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
import json,re,sys,textwrap
import pymupdf

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'service'))
from doc_service.provider import validate_metadata
from doc_service.search import tokenize
from run_comparison import check_manifest,protected_code_files,read,write,sha
from evidence_validation import validate_annotations

DATASET_ID = 'P1R-SIGNED-RECORD-AUTHORITY-HOLDOUT-1'

def validate(source,metadata,tasks):
    assert len(source)==len(metadata)==36 and len(tasks)==72
    documents={d['doc_id']:d for d in source}
    assert set(documents)=={f'AW{i:03d}' for i in range(1,37)}
    assert len({m['doc_id'] for m in metadata})==36
    assert set(documents)=={m['doc_id'] for m in metadata}
    assert Counter(d['owner'] for d in source)=={'P01':12,'P02':12,'P03':12}
    assert Counter(d['family_id'] for d in source)=={f'AA{i}':6 for i in range(1,7)}
    for d in source:
        assert d['text'].strip() and '가상' in d['text']
        assert d['doc_id'] not in d['text'] and d['owner'] not in d['text']
    for m in metadata:
        validate_metadata(m['recorded_ai_response'])
        assert m['version']==1 and 3<=len(m['recorded_ai_response']['tags'])<=5
        assert not any(i in json.dumps(m['recorded_ai_response'],ensure_ascii=False) for i in documents)
        assert m['grounding']
    assert {t['task_id'] for t in tasks}=={f'AX{i:03d}' for i in range(1,73)}
    assert Counter(t['actor'] for t in tasks)=={'P01':24,'P02':24,'P03':24}
    assert Counter(t['answerability'] for t in tasks)=={'answerable':60,'unanswerable':12}
    for family in {d['family_id'] for d in source}:
        assert Counter(t['kind'] for t in tasks if t['family_id']==family)=={
            'status_version':4,'temporal':2,'direct_fact':2,'terse_ambiguous':1,'token_variant':1,'unanswerable':2}
    for t in tasks:
        gold=t['accepted_document_ids']
        assert len(gold)==len(set(gold)) and bool(gold)==(t['answerability']=='answerable')
        assert (t['kind']=='unanswerable')==(t['answerability']=='unanswerable')
        assert all(i in documents and documents[i]['owner']==t['actor'] for i in gold)
        assert tokenize(t['query']) and not any(i in t['query'] for i in documents)
        assert t['intent'] and t['gold_rationale']
        if t['kind']=='terse_ambiguous':assert len(gold)>=2
        forms={'approval_inquiry','approval_filter','completion_inquiry','completion_filter','other'}
        assert t['question_form'] in forms and t['target_description']
        form=t['question_form'];requested=t['requested_state']
        assert (requested in ('approved','not_approved') if form=='approval_filter' else
                requested in ('done','not_done') if form=='completion_filter' else requested is None)
        assert all(i in documents and documents[i]['owner']==t['actor'] and i not in gold
                   and documents[i]['family_id']!=t['family_id'] for i in t['wrong_target_document_ids'])
        if t['kind']=='status_version':assert t['question_form']!='other' and t['wrong_target_document_ids']
    for family in {d['family_id'] for d in source}:
        assert Counter(t['question_form'] for t in tasks if t['family_id']==family and t['kind']=='status_version')=={
            'approval_inquiry':1,'approval_filter':1,'completion_inquiry':1,'completion_filter':1}
    return {'documents':len(source),'metadata':len(metadata),'tasks':len(tasks),'answerable':60,'unanswerable':12}


def validate_source_identity(source, catalog):
    assert source['dataset'] == DATASET_ID and source['fictional'] is True
    assert all(re.fullmatch(r'BAA[1-9][0-9]*', row['business_id']) for row in catalog['businesses'])
    assert all(re.fullmatch(r'EAA[0-9]{3}', row['evidence_id']) for row in catalog['entries'])


def validate_qa_records(directory,source,tasks):
    """Check QA packaging before the single search; not a full audit execution."""
    import post_run_audit as audit
    start_checks=sum(audit.CHECKS.values());start_failures=len(audit.FAILURES)
    raw_tasks=read(directory/'queries-raw.json')['rows']
    blind=audit.audit_blind_queries(read(directory/'queries-blind.json'),raw_tasks)
    first=audit.audit_qa_provenance(directory,raw_tasks,source)
    review=read(directory/'gold-review.json')
    matrix=audit.audit_gold_matrix(tasks,source,review)
    for field,names in (
        ('raw_files',('documents-raw.json','metadata-raw.json','queries-raw.json','evidence-catalog-raw.json','task-focus-raw.json')),
        ('reviewed_files',('queries-reviewed.json','evidence-catalog-reviewed.json','task-focus-reviewed.json'))):
        assert review[field]=={name:sha(directory/name) for name in names},field
    failures=audit.FAILURES[start_failures:]
    assert not failures,json.dumps(failures,ensure_ascii=False)
    return {'passed':True,'checks':sum(audit.CHECKS.values())-start_checks,
            'visible_fields':blind['visible_fields'],'first_pass_tasks':first['tasks'],
            'first_pass_candidates':first['candidate_decisions'],'reviewed_candidates':matrix['candidate_decisions'],
            'scope':'Pre-execution QA projection/provenance/matrix prerequisite checks only; full saved-result audit has not run.'}


def main():
    check_manifest(ROOT/'code-manifest.json',protected_code_files())
    assert not (ROOT/'holdout/bundle').exists(),'Never overwrite an existing held-out bundle'
    write(ROOT/'reports/holdout-first-open.json',{'opened_at_utc':datetime.now(timezone.utc).isoformat(),
          'code_manifest_sha256':sha(ROOT/'code-manifest.json'),
          'implementation_author_read_holdout_contents_before_code_seal':False,
          'mechanism':'Separate author agent read instructions and root abstention; not OS enforcement.'})
    directory=ROOT/'holdout/authoring'
    source_record=read(directory/'documents-raw.json')
    source=source_record['documents']
    metadata=read(directory/'metadata-raw.json')['rows']
    tasks=read(directory/'queries-reviewed.json')['rows']
    catalog=read(directory/'evidence-catalog-reviewed.json')
    focus_rows=read(directory/'task-focus-reviewed.json')['rows']
    validate_source_identity(source_record,catalog)
    counts=validate(source,metadata,tasks)
    annotation_check=validate_annotations(tasks,source,catalog,focus_rows)
    review=read(directory/'gold-review.json')
    assert review['passed'] and review['reviewed_tasks']==72
    qa_check=validate_qa_records(directory,source,tasks)
    bundle=ROOT/'holdout/bundle'
    (bundle/'assets/pdf').mkdir(parents=True)
    runtime=read(ROOT/'dev/bundle/runtime-contract.json')
    write(bundle/'runtime-contract.json',dict(runtime,runtime_id=DATASET_ID+'-runtime',
          scope='Same token/quota/clock contract; newly authored held-out synthetic content.'))
    font=Path('C:/Windows/Fonts/malgun.ttf');pdfs=[];checks=[]
    for d in source:
        text='\n'.join('\n'.join(textwrap.wrap(line,width=46,break_long_words=False,break_on_hyphens=False)) for line in d['text'].splitlines())
        extracted_expected='\n'.join(line for line in text.splitlines() if line.strip())
        path=bundle/'assets/pdf'/f"{d['doc_id']}.pdf"
        with pymupdf.open() as pdf:
            page=pdf.new_page(width=595,height=842)
            page.insert_text((44,48),text,fontname='HoldoutKorean',fontfile=str(font),fontsize=9,lineheight=1.6)
            pdf.set_metadata({'title':d['source_label'],'author':'Synthetic held-out experiment','subject':'Fictional '+DATASET_ID})
            pdf.subset_fonts();pdf.save(path,garbage=4,deflate=True)
        with pymupdf.open(path) as pdf:
            actual='\n'.join(p.get_text('text').strip() for p in pdf)
            assert actual==extracted_expected and pdf.page_count==1,d['doc_id']
        assert tokenize(actual)==tokenize(text)==tokenize(d['text']) and path.stat().st_size<=5242880
        pdfs.append({'doc_id':d['doc_id'],'owner':d['owner'],'version':1,'path':f"assets/pdf/{d['doc_id']}.pdf",
                     'filename':path.name,'mime':'application/pdf','expected_text':actual,'sha256':sha(path),'family_id':d['family_id']})
        checks.append({'doc_id':d['doc_id'],'text_exact':True,'tokens_unchanged':True,'bytes':path.stat().st_size})
    write(bundle/'assets/documents.json',pdfs)
    write(bundle/'assets/metadata.json',[{k:m[k] for k in ('doc_id','version','recorded_ai_response')} for m in metadata])
    write(bundle/'assets/unsupported_inputs.json',[]);write(bundle/'tasks.json',tasks)
    write(ROOT/'holdout/annotations/evidence-catalog.json',catalog)
    write(ROOT/'holdout/annotations/task-focus.json',{'rows':focus_rows})
    write(ROOT/'reports/holdout-input-validation.json',{'passed':True,**counts,'pdf_checks':checks,
          'annotation_check':annotation_check,'qa_check':qa_check,'font_sha256':sha(font),'pymupdf':pymupdf.VersionBind,
          'scope':'Structural/input materialization and quote identity, not search utility or universal semantic correctness.',
          'pdf_text_rule':'46-column visual wrapping; extraction omits blank paragraph lines; all other text and source token sequence exact.'})
    print(json.dumps({'passed':True,**counts}))


if __name__=='__main__':main()

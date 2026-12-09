"""Input-only recovery from an authoring enum mismatch; prediction code stays sealed.

The original build_holdout.py, metadata-raw.json and first-open record remain
unchanged. This adapter maps unsupported authored categories to the existing
service category '미분류', identically for all three comparison arms.
"""
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import json,textwrap
import pymupdf
from build_holdout import validate
from run_comparison import ROOT,check_manifest,protected_code_files,read,write,sha
from doc_service.provider import CATEGORIES
from doc_service.search import tokenize


def main():
    check_manifest(ROOT/'code-manifest.json',protected_code_files())
    assert not (ROOT/'holdout/bundle').exists() and not (ROOT/'reports/holdout-01').exists()
    author=ROOT/'holdout/authoring'
    raw=read(author/'metadata-raw.json');adapted=deepcopy(raw);changes=[]
    for row in adapted['rows']:
        category=row['recorded_ai_response']['category']
        if category not in CATEGORIES:
            assert category=='계약서','Only the identified enum mismatch is authorized here'
            changes.append({'doc_id':row['doc_id'],'field':'recorded_ai_response.category','before':category,'after':'미분류'})
            row['recorded_ai_response']['category']='미분류'
    assert len(changes)==6
    adapted['service_adapter']={'reason':'Root authoring instructions listed an unsupported category; keep original semantics in source/title/tags.',
                                'changes':changes,'raw_sha256':sha(author/'metadata-raw.json')}
    write(author/'metadata-service.json',adapted)
    write(ROOT/'reports/holdout-materialization-01-failure.json',{
        'status':'failed_before_pdf_or_search','stage':'validate_metadata','error_code':'INVALID_METADATA',
        'cause':'Root supplied the unsupported 계약서 enum in authoring instructions. Frozen provider accepts 업무보고/회의록/정산내역/미분류.',
        'attempt_script':'build_holdout.py','original_script_unchanged':True,'original_metadata_unchanged':True,
        'first_attempt_open_record':'reports/holdout-first-open.json','affected_rows':changes})
    write(ROOT/'reports/materialization-manifest.json',{
        'sealed_at_utc':datetime.now(timezone.utc).isoformat(),'before_heldout_search':True,
        'code_manifest_sha256':sha(ROOT/'code-manifest.json'),'search_rule_changes':False,
        'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in
                 (Path(__file__).resolve(),author/'metadata-raw.json',author/'metadata-service.json')],
        'scope':'Input enum adapter only; no titles/tags/query/gold/scoring changes.'})
    source=read(author/'documents-raw.json')['documents'];tasks=read(author/'queries-reviewed.json')['rows']
    counts=validate(source,adapted['rows'],tasks)
    review=read(author/'gold-review.json');assert review['passed'] and review['reviewed_tasks']==72
    bundle=ROOT/'holdout/bundle';(bundle/'assets/pdf').mkdir(parents=True)
    runtime=read(ROOT/'dev/bundle/runtime-contract.json')
    write(bundle/'runtime-contract.json',dict(runtime,runtime_id='P1R-STATE-HOLDOUT-1-runtime',
          scope='Same tokens/quota/clock; new held-out synthetic content; unsupported category mapped to existing 미분류.'))
    font=Path('C:/Windows/Fonts/malgun.ttf');pdfs=[];checks=[]
    for d in source:
        text='\n'.join('\n'.join(textwrap.wrap(line,width=46,break_long_words=False,break_on_hyphens=False)) for line in d['text'].splitlines())
        path=bundle/'assets/pdf'/f"{d['doc_id']}.pdf"
        with pymupdf.open() as pdf:
            page=pdf.new_page(width=595,height=842)
            page.insert_text((44,48),text,fontname='HoldoutKorean',fontfile=str(font),fontsize=9,lineheight=1.6)
            pdf.set_metadata({'title':d['source_label'],'author':'Synthetic held-out experiment','subject':'Fictional P1R-STATE-HOLDOUT-1'})
            pdf.subset_fonts();pdf.save(path,garbage=4,deflate=True)
        with pymupdf.open(path) as pdf:
            actual='\n'.join(p.get_text('text').strip() for p in pdf)
            assert actual==text and pdf.page_count==1,d['doc_id']
        assert tokenize(text)==tokenize(d['text']) and path.stat().st_size<=5242880
        pdfs.append({'doc_id':d['doc_id'],'owner':d['owner'],'version':1,'path':f"assets/pdf/{d['doc_id']}.pdf",'filename':path.name,
                     'mime':'application/pdf','expected_text':text,'sha256':sha(path),'family_id':d['family_id']})
        checks.append({'doc_id':d['doc_id'],'text_exact':True,'tokens_unchanged':True,'bytes':path.stat().st_size})
    write(bundle/'assets/documents.json',pdfs)
    write(bundle/'assets/metadata.json',[{k:m[k] for k in ('doc_id','version','recorded_ai_response')} for m in adapted['rows']])
    write(bundle/'assets/unsupported_inputs.json',[]);write(bundle/'tasks.json',tasks)
    write(ROOT/'reports/holdout-input-validation.json',{'passed':True,**counts,'pdf_checks':checks,
          'category_adapter_changes':changes,'materialization_attempt':2,'search_trials_so_far':0,
          'font_sha256':sha(font),'pymupdf':pymupdf.VersionBind})
    check_manifest(ROOT/'code-manifest.json',protected_code_files())
    print(json.dumps({'passed':True,**counts,'category_enum_adaptations':len(changes)}))


if __name__=='__main__':main()

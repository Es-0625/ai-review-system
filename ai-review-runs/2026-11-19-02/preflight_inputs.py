"""Author/QA input preflight. Does not search, score, or create a bundle."""
from pathlib import Path
import argparse, json, sys
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
from closure_input_validation import validate_inputs
from closure_qa_check import validate as validate_qa
from closure_successor import successor_required

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--queries',default='queries-reviewed.json')
    p.add_argument('--catalog',default='evidence-catalog-reviewed.json')
    p.add_argument('--focus',default='task-focus-reviewed.json')
    p.add_argument('--output',required=True)
    p.add_argument('--qa-provenance',action='store_true')
    a=p.parse_args();folder=ROOT/'holdout/authoring'
    def read(name):return json.loads((folder/name).read_text(encoding='utf8'))
    result={'search_calls':0,'service_calls':0,'score_calls':0}
    try:
        source=read('documents-raw.json');docs=source['documents'];md=read('metadata-raw.json')['rows']
        tasks=read(a.queries)['rows'];cat=read(a.catalog);focus=read(a.focus)['rows']
        result.update(validate_inputs(source,md,tasks,cat,focus,
            generation=4 if successor_required(ROOT) else 3),passed=True)
        if a.qa_provenance:
            assert (a.queries,a.catalog,a.focus)==('queries-reviewed.json','evidence-catalog-reviewed.json','task-focus-reviewed.json'), \
                'QA provenance certifies only the canonical reviewed inputs'
            result['qa_provenance']=validate_qa(folder)
    except Exception as e:
        import traceback
        result.update(passed=False,error=type(e).__name__,traceback=traceback.format_exc())
    target=(folder/a.output).resolve();assert target.is_relative_to(folder)
    with target.open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print({'passed':result['passed'],'search_calls':0})
    return 0 if result['passed'] else 1
if __name__=='__main__':raise SystemExit(main())

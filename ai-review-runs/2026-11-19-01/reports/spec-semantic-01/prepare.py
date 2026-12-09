"""Bind independent semantic review to the three completed formal saved runs."""
from datetime import datetime,timezone
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write
from closure_audit import verify_run_inventory,load_dataset,review_semantics


def main():
    checks=[]
    for dataset,name,parent_name,old_review in [
        ('current-dev','development-01','development-09','semantic-development-09.json'),
        ('promoted-dev','promoted-01','promoted-09','semantic-promoted-09.json'),
        ('expanded-dev','expanded-01','holdout-01',None)]:
        run=ROOT/'reports'/name
        summary=load(run/'summary.json');assert summary['status']=='completed'
        assert not (run/'failure.json').exists()
        manifest=load(run/'run-input-manifest.json')
        inventory,inputs,code=verify_run_inventory(ROOT,run,dataset,manifest)
        documents,tasks,focus,metadata=load_dataset(ROOT,dataset,inputs)
        paired={r['task_id']:r for r in rows(run/'paired-results.jsonl')}
        stage={r['id']:r for r in load(ROOT/'reports/implementation-22'/(dataset+'.json'))}
        assert set(paired)==set(stage)==set(tasks) and len(paired)==72
        changed=[tid for tid in paired if paired[tid]['improved']['response']['data']!=stage[tid]['data']]
        assert not changed
        public={tid:r['improved']['response']['data']['results'] for tid,r in paired.items()}
        conflicts={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in paired.items()}
        span_checks=[]
        def spans(obj,body,location):
            if isinstance(obj,dict):
                if {'quote','start','end'}<=obj.keys() and obj.get('source')!='metadata.tags':
                    span_checks.append({'location':location,'passed':body[obj['start']:obj['end']]==obj['quote']})
                for key,value in obj.items():spans(value,body,location+'/'+str(key))
            elif isinstance(obj,list):
                for index,value in enumerate(obj):spans(value,body,location+'/'+str(index))
        for lane,collection in [('results',public),('conflicts',conflicts)]:
            for tid,items in collection.items():
                for item in items:spans(item,documents[item['doc_id']]['expected_text'],tid+'/'+lane+'/'+item['doc_id'])
        assert all(r['passed'] for r in span_checks)
        bind={f:sha(run/f) for f in ('run-input-manifest.json','paired-results.jsonl')}
        out={'dataset':dataset,'run':name,'bindings':bind,'tasks':72,'input_files':len(inputs),'code_files':len(code),
             'formal_data_equals_stage22':not changed,'formal_data_changed_ids':changed,
             'public_documents':sum(map(len,public.values())), 'conflict_documents':sum(map(len,conflicts.values())),
             'public_evidence':sum(len(x['evidence']) for items in public.values() for x in items),
             'nested_and_direct_body_spans':len(span_checks),'all_spans_exact':True}
        if old_review:
            parent=ROOT.parent/'2026-11-18-09'
            oldrun=parent/'reports'/parent_name
            oldpaired={r['task_id']:r for r in rows(oldrun/'paired-results.jsonl')}
            assert set(oldpaired)==set(paired)
            assert all(oldpaired[tid]['improved']['response']['data']==paired[tid]['improved']['response']['data'] for tid in paired)
            oldmanifest=load(oldrun/'run-input-manifest.json')
            oldinput={r['path']:r for r in oldmanifest['files'] if r['path'].startswith(dataset+'/')}
            currentinput={key:inventory[key] for key in inputs}
            assert currentinput==oldinput
            old=load(parent/'reports'/old_review)
            oldbind={f:sha(oldrun/f) for f in ('run-input-manifest.json','paired-results.jsonl')}
            verified=review_semantics(dataset,old,oldbind,tasks,focus,public,conflicts)
            out['semantic_inheritance']={'review_path':str(parent/'reports'/old_review),'review_sha256':sha(parent/'reports'/old_review),
                'reviewer':old['reviewer'],'old_run':str(oldrun),'old_bindings':oldbind,
                'all_72_whole_data_identical_including_nested_fields':True,'all_input_inventory_entries_identical':True,
                'input_files':len(currentinput),'existing_review_schema_coverage':verified,
                'limitation':'Exact saved evidence/input equivalence permits maintaining prior independent judgments; no new claim of generalized language correctness.'}
        write(REPORT/(dataset+'-binding-evidence.json'),out)
        checks.append(out)
    write(REPORT/'prepared.json',{'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
         'fresh_semantic_contents_read':False,'formal_searches_reexecuted':0,'datasets':checks})
    print(json.dumps([{k:r[k] for k in ('dataset','tasks','public_documents','public_evidence','conflict_documents','nested_and_direct_body_spans')} for r in checks]))


if __name__=='__main__':main()

"""Exercise the frozen 04 first-open, PDF build, input seal and attempt on disposable synthetic roots."""
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import sys
import types
from unittest.mock import patch
import pymupdf  # keep native module registrations alive across the service-only import stub

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SNAP=ROOT/'reports/harness-spec-04/source-snapshot'
sys.path[:0]=[str(SNAP/'tests'),str(SNAP),str(ROOT)]
import closure_artifacts as a
import closure_continuation as c
import closure_audit as audit
import closure_seal as seal
from test_closure_continuation import ContinuationTests


def empty_module(name, attrs):
    m=types.ModuleType(name)
    for attr in attrs.split(): setattr(m,attr,None)
    return m


with patch.dict(sys.modules,{k:empty_module(k,attrs) for k,attrs in {
  'doc_service':'','doc_service.provider':'validate_metadata','doc_service.search':'tokenize explain',
  'doc_service.dispatcher':'Service','metrics':'ARMS evaluate semantic_summary summarize',
  'evidence_validation':'audit_evidence summarize_evidence validate_annotations'}.items()}):
    import closure_build as build
    import closure_trial as trial


def seeds(t):
    save=lambda n,v:t.save('holdout/authoring/'+n,v)
    docs=[dict(doc_id=f'BA{i+1:03}',owner=f'P{i//12+1:02}',family_id=i//6,
               text=f'가상 자료 {i+1}',source_label=f'Fixture {i+1}') for i in range(36)]
    d=save('documents-raw.json',{'documents':docs})
    labels=['status_version']*4+['temporal']*2+['direct_fact']*2+['terse_ambiguous','token_variant']+['unanswerable']*2
    tasks=[dict(task_id=f'BB{i+1:03}',actor=f'P{i//24+1:02}',query=f'fixture query {i+1}',kind=labels[i%12],
                family_id=i//12,answerability='unanswerable' if i%12>=10 else 'answerable') for i in range(72)]
    src=save('queries-reviewed.json',{'rows':tasks})
    meta=save('metadata-raw.json',{'rows':[dict(doc_id=d['doc_id'],version=1,grounding='synthetic',
              recorded_ai_response=dict(title='자료',category='테스트',tags=['첫','둘','셋'])) for d in docs]})
    cat=save('evidence-catalog-reviewed.json',{})
    focus=save('task-focus-reviewed.json',{'rows':[{} for _ in tasks]})
    blind=save('queries-blind.json',{'rows':[{k:r[k] for k in ('task_id','actor','query')} for r in tasks]})
    first=save('qa-first-pass.json',{'documents_sha256':a.sha(d),'blind_sha256':a.sha(blind),
              'tasks':[dict(candidate_judgments=[{} for _ in range(12)]) for _ in tasks]})
    save('qa-review.json',dict(passed=True,reviewed_tasks=72,candidate_decisions=864,first_pass_sha256=a.sha(first),
         reviewed_files={p.name:a.sha(p) for p in [src,cat,focus]},raw_files={p.name:a.sha(p) for p in [d,meta]}))
    return src.parent


def refused(fn):
    try:fn()
    except (AssertionError,ValueError,KeyError,FileExistsError,OSError) as exc:
        return {'refused':True,'type':type(exc).__name__,'detail':str(exc)}
    return {'refused':False}


def harness():
    fixture=ContinuationTests()
    fixture.setUp()
    try:
        root=fixture.root
        reports=root/'reports'
        writer=fixture.save
        auth=seeds(fixture)
        code=fixture.seal()
        code['files']=sorted(code['files'],key=lambda r:r['path'])
        marker=reports/'closure-holdout-first-open.json'
        attempt=reports/'closure-holdout-attempt.json'
        input_file=reports/'closure-input-seal.json'
        state=reports/'trial-state'
        records=[]
        with ExitStack() as stk:
            for module in (a,seal,trial,build):
                stk.enter_context(patch.object(module,'ROOT',root))
            # Only the semantic interpretation/metadata provider and inherited
            # synthetic runtime placeholder are substituted. All frozen
            # inventory, hashes, baseline, PDF materialization, seal, marker
            # and call ordering are exercised without service code access.
            qa_call=stk.enter_context(patch.object(build,'validate_qa',return_value={'fixture_qa':True}))
            stk.enter_context(patch.object(build,'validate_annotations',return_value={'fixture_annotations':True}))
            stk.enter_context(patch.object(build,'validate_metadata',return_value=None))
            stk.enter_context(patch.object(build,'tokenize',side_effect=lambda text:text.lower().split()))
            original_load=a.load
            stk.enter_context(patch.object(build,'load',side_effect=lambda p:
                {} if p==root/'current-dev/bundle/runtime-contract.json' else original_load(p)))
            stk.enter_context(redirect_stdout(StringIO()))
            def build_it():
                with patch.object(sys,'argv',['closure_build.py','--authoring',str(auth)]):
                    build.main()
            def input_seal():
                with patch.object(sys,'argv',['closure_seal.py','input']):
                    seal.main()
            claim=lambda:trial.Trial('holdout',state)
            for key in ('service_tests','tests_provenance','service_tests_provenance'):
                altered=deepcopy(code)
                del altered['references'][key]
                writer('reports/closure-code-seal.json',altered)
                outcome=refused(build_it)
                assert outcome['refused'] and not marker.exists() and not qa_call.called
                records.append(dict(case='omit:'+key,phase='first-open',**outcome))
            for mode in ('missing','empty','duplicate','substituted'):
                altered=deepcopy(code)
                service=reports/'service/result.json'
                proof=service.parent/'source-provenance.json'
                before=(service.read_bytes(),proof.read_bytes())
                obj=a.load(service);ids=obj['successful_tests']
                if mode=='missing': del obj['successful_tests']
                elif mode=='empty':obj['successful_tests']=[]
                elif mode=='duplicate':ids[-1]=ids[0]
                else:ids[-1]='replacement-id'
                writer('reports/service/result.json',obj)
                provenance=a.load(proof);provenance['result_sha256']=a.sha(service)
                writer('reports/service/source-provenance.json',provenance)
                for key,path in [('service_tests',service),('service_tests_provenance',proof)]:
                    altered['references'][key]['sha256']=a.sha(path)
                writer('reports/closure-code-seal.json',altered)
                outcome=refused(build_it)
                assert outcome['refused'] and not marker.exists() and not qa_call.called
                records.append(dict(case='service-ids:'+mode,phase='first-open',**outcome))
                service.write_bytes(before[0]);proof.write_bytes(before[1])
            writer('reports/closure-code-seal.json',code)
            build_it()
            built=a.load(reports/'closure-input-build.json')
            assert marker.exists() and qa_call.call_count==1 and len(built['pdf_checks'])==36
            assert all(row['text_exact'] and row['tokens_unchanged'] for row in built['pdf_checks'])
            def mutations(phase,command):
                for label,path in [('bundle',root/'holdout/bundle/tasks.json'),
                                   ('active-authoring',auth/'queries-reviewed.json'),
                                   ('annotations',root/'holdout/annotations/task-focus.json'),
                                   ('added-file',auth/'extra-synthetic.json')]:
                    old=path.read_bytes() if path.exists() else None
                    path.write_bytes((old or b'{}')+b' ')
                    outcome=refused(command)
                    assert outcome['refused'] and not attempt.exists() and not state.exists()
                    if phase=='input-seal':assert not input_file.exists()
                    records.append(dict(case='stale:'+label,phase=phase,**outcome))
                    if old is not None:path.write_bytes(old)
                    else:path.unlink()
            mutations('input-seal',input_seal)
            input_seal()
            inputs=a.load(input_file)
            assert inputs['files']==built['materialized_files']
            mutations('before-attempt',claim)
            # Repack a changed query with a freshly computed input inventory:
            # local hashes agree internally, the original build must still win.
            p=root/'holdout/bundle/tasks.json'
            original=p.read_bytes(),input_file.read_bytes()
            p.write_bytes(original[0]+b' ')
            changed=deepcopy(inputs);changed['files']=a.inventory(a.bundle_files('holdout')+a.evaluation_authoring_files())
            writer('reports/closure-input-seal.json',changed)
            outcome=refused(claim)
            assert outcome['refused'] and not attempt.exists() and not state.exists()
            records.append(dict(case='repacked-stale-bundle',phase='before-attempt',**outcome))
            p.write_bytes(original[0]);input_file.write_bytes(original[1])
            claim()
            assert state.is_dir() and attempt.is_file()
            outcome=refused(lambda:trial.Trial('holdout',reports/'another-trial-state'))
            assert outcome['refused'] and not (reports/'another-trial-state').exists()
            records.append(dict(case='duplicate-attempt',phase='after-attempt',**outcome))
            normal=dict(marker=marker.exists(),qa_calls=qa_call.call_count,pdfs=36,
                        validated_materialized_files=len(built['materialized_files']),
                        unchanged_authoring_files=len(built['authoring_files']),input_sealed=input_file.is_file(),
                        one_attempt_claimed=attempt.is_file(),output_created=state.is_dir())
        return {'normal':normal,'negative_controls':records}
    finally:
        fixture.doCleanups()


if __name__=='__main__':
    result=harness()
    with (HERE/'entrypoints.json').open('x',encoding='utf8') as file:
        json.dump(result,file,ensure_ascii=False,indent=2)
    print(result['normal'],len(result['negative_controls']))

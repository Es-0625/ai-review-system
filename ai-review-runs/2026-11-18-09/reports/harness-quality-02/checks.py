"""Model ordinary missing references/stale copies on synthetic roots, never opening live evaluation data."""
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
import types
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SNAP=ROOT/'reports/harness-spec-02/source-snapshot'
sys.path[:0]=[str(SNAP/'tests'),str(SNAP),str(ROOT)]
import closure_artifacts as files
import closure_continuation as continuation
import closure_seal as seal
import test_closure_continuation as ct


def fake(name, symbols):
    module=types.ModuleType(name)
    for symbol in symbols.split():
        setattr(module,symbol,None)
    return module


# Constructor and pre-open stages do not call search/PDF logic. Avoid importing
# the in-progress service; every target validation and actual exclusive write is real.
with patch.dict(sys.modules,{
    'doc_service':fake('doc_service',''),'doc_service.provider':fake('provider','validate_metadata'),
    'doc_service.search':fake('search','tokenize explain'),'doc_service.dispatcher':fake('dispatcher','Service'),
    'metrics':fake('metrics','ARMS evaluate semantic_summary summarize'),
    'evidence_validation':fake('evidence_validation','audit_evidence summarize_evidence validate_annotations'),
}):
    import closure_trial as trial
    import closure_build as build


class DispatchedToQA(Exception):
    pass


def one(mode):
    c=ct.ContinuationTests()
    c.setUp()
    try:
        root=c.root
        # Fixture independently pins its synthetic ledger. It does not touch
        # the live first-open, input seal, prior corpus or attempt marker.
        s=c.seal()
        # Real seal producer inventory() orders paths. The standalone
        # ContinuationTests fixture uses insertion order, which the Trial
        # constructor properly rejects before claiming its one attempt.
        s['files']=sorted(s['files'],key=lambda entry:entry['path'])
        s['created_utc']='2020-01-01T00:00:00+00:00'
        for key,name,data in [
                ('service_tests','service/result.json',{'passed':61,'executed':61,'exit_code':0}),
                ('tests_provenance','current/source-provenance.json',{'unchanged':True}),
                ('service_tests_provenance','service/source-provenance.json',{'unchanged':True})]:
            out=c.save('reports/'+name,data)
            s['references'][key]={'path':out.relative_to(root).as_posix(),'sha256':c.digest(out)}
        if mode.startswith('omit:'):
            del s['references'][mode.partition(':')[2]]
        if mode=='stale_primary_ref':
            s['references']['development_audit']['sha256']='0'*64
        cp=c.save('reports/closure-code-seal.json',s)
        author=root/'holdout/authoring'
        submitted={'rows':[{'task_id':'demo','query':'reviewed synthetic query'}]}
        reviewed=c.save('holdout/authoring/queries-reviewed.json',submitted)
        approved_review=c.save('holdout/authoring/qa-review.json',{'passed':True,'reviewed_files':{'queries-reviewed.json':c.digest(reviewed)}})
        with ExitStack() as stack:
            for mod in (files,seal,build,trial):
                stack.enter_context(patch.object(mod,'ROOT',root))
            stack.enter_context(patch.object(sys,'argv',['closure_build.py','--authoring',str(author)]))
            check=stack.enter_context(patch.object(build,'validate_qa',side_effect=DispatchedToQA()))
            stage_error=None
            try:build.main()
            except DispatchedToQA:pass
            except (AssertionError,ValueError,KeyError) as error:stage_error=str(error)
            opened=root/'reports/closure-holdout-first-open.json'
            info=dict(mode=mode,first_open_written=opened.exists(),qa_called=check.called,preopen_error=stage_error)
            if mode.startswith('omit:') or mode=='stale_primary_ref':
                return info
            # Complete a small, internally consistent stand-in build. The real
            # implementation records PDF check summaries and QA digest, but not
            # digest(s) for the materialized questions or inherited authoring set.
            assert opened.exists()
            questions=c.save('holdout/bundle/tasks.json',submitted['rows'])
            first_digest=c.digest(questions)
            c.save('holdout/annotations/task-focus.json',{'rows':[]})
            result=c.save('reports/closure-input-build.json',dict(passed=True,created_utc=files.now(),dataset='synthetic',
                documents=36,tasks=72,authoring_directory='holdout/authoring',qa_sha256=c.digest(approved_review),
                qa_check={'passed':True},pdf_checks=[],annotation_check={}))
            if mode=='stale_bundle':
                c.save('holdout/bundle/tasks.json',[{'task_id':'demo','query':'unreviewed stale synthetic copy'}])
            if mode=='stale_author':
                c.save('holdout/authoring/queries-reviewed.json',{'rows':[{'task_id':'demo','query':'earlier synthetic revision'}]})
            with patch.object(sys,'argv',['closure_seal.py','input']), redirect_stdout(io.StringIO()):
                seal.main()
            ip=root/'reports/closure-input-seal.json'
            saved=files.load(ip)
            if mode=='stale_code_link':
                saved['code_seal_sha256']='0'*64
                c.save('reports/closure-input-seal.json',saved)
            out=root/'reports/new-trial'
            try:trial.Trial('holdout',out)
            except (AssertionError,ValueError,KeyError) as error:info['pre_attempt_error']=str(error)
            now_reviewed=files.load(reviewed)['rows']
            now_questions=files.load(questions)
            info.update(input_sealed=ip.exists(),one_shot_claimed=(root/'reports/closure-holdout-attempt.json').exists(),
                        output_created=out.exists(),questions_equal_reviewed=now_questions==now_reviewed,
                        qa_review_matches_authoring=files.load(approved_review)['reviewed_files']['queries-reviewed.json']==c.digest(reviewed),
                        materialized_sha256_at_build=first_digest,materialized_sha256_at_claim=c.digest(questions),
                        code_sha256=c.digest(cp),build_sha256=c.digest(result),equivalent_chain_files_count=len(saved['files']))
            return info
    finally:
        c.doCleanups()


if __name__=='__main__':
    statuses=[one(mode) for mode in (
        'normal','stale_bundle','stale_author','stale_primary_ref','stale_code_link',
        'omit:service_tests','omit:tests_provenance','omit:service_tests_provenance')]
    for result in statuses:
        print(result['mode'],result['first_open_written'],result.get('one_shot_claimed'),result.get('questions_equal_reviewed'))
    with (HERE/'entrypoints-sorted.json').open('x',encoding='utf8') as f:
        json.dump(statuses,f,indent=2,ensure_ascii=False)

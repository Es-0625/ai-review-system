"""Recheck the original two independent harness blockers on handoff03."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import sys
from unittest import mock

sys.dont_write_bytecode=True
REPORT=Path(__file__).resolve().parent
ROOT=REPORT.parents[1]
sys.path.insert(0,str(ROOT))
from closure_artifacts import load, sha, write, code_files
import closure_audit
import closure_input_validation
import closure_qa_check
import preflight_inputs


def main():
    handoff=load(ROOT/'reports/generation-harness-handoff-03.json')
    checks=[{**r,'actual_sha256':sha(ROOT/r['path']),
             'matched':sha(ROOT/r['path'])==r['sha256']} for r in handoff['changed_since_handoff_02']]
    assert all(r['matched'] for r in checks)
    original=ROOT/'reports/spec-preflight-01/repro-result.json'
    assert sha(original)==handoff['original_spec_repro_sha256']
    synthetic=REPORT/'synthetic-root'
    folder=synthetic/'holdout/authoring'
    folder.mkdir(parents=True,exist_ok=False)
    for path in (ROOT/'reports/spec-preflight-01/cross-document-id-synthetic-inputs').iterdir():
        if path.is_file():
            with (folder/path.name).open('xb') as f:f.write(path.read_bytes())
    qa=closure_qa_check.validate(folder)
    stdout=StringIO()
    with mock.patch.object(preflight_inputs,'ROOT',synthetic), \
         mock.patch('sys.argv',['preflight_inputs.py','--qa-provenance','--output','postfix-qa.json']), \
         redirect_stdout(stdout):
        status=preflight_inputs.main()
    result={'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
            'changed_source_hashes':checks,'original_repro_preserved_sha256':sha(original),
            'fresh_semantic_contents_read':False,'actual_fresh_audit_marker_exists':(ROOT/'reports/closure-holdout-audit-attempt.json').exists(),
            'H1_original_actual_preflight':{'exit_code':status,'report':load(folder/'postfix-qa.json'),
                                           'stdout':stdout.getvalue(),'qa_integrity_still_passes':qa['passed']}}
    inputs=(load(folder/'documents-raw.json'), load(folder/'metadata-raw.json')['rows'],
            load(folder/'queries-reviewed.json')['rows'],load(folder/'evidence-catalog-reviewed.json'),
            load(folder/'task-focus-reviewed.json')['rows'])
    inputs[0]['documents'][0]['text']=inputs[0]['documents'][0]['text'].replace(' 정답 힌트 BC002','')
    pure=[]
    cases=[('source','BC001',False),('source','BC002',False),('source','P01',False),
           ('source','P02',False),('source','BD001',False),('source','EG001',False),
           ('metadata','BD001',False),('metadata','EG001',False),
           ('source','ＢＣ００２',False),('source','bc002',False),('source','ROAD12',True)]
    for lane,token,expected in cases:
        changed=deepcopy(inputs)
        if lane=='source':changed[0]['documents'][0]['text']+=' 표시 '+token
        else:changed[1][0]['recorded_ai_response']['title']='표시 '+token
        try:
            closure_input_validation.validate_inputs(*changed)
            accepted,error=True,None
        except Exception as e:
            accepted,error=False,{'type':type(e).__name__,'message':str(e)}
        pure.append({'lane':lane,'token':token,'expected_acceptance':expected,'accepted':accepted,
                     'matched':accepted==expected,'error':error})
    result['H1_original_and_boundary_controls']=pure

    run=synthetic/'reports/saved-holdout'
    run.mkdir(parents=True,exist_ok=False)
    oldrun=ROOT/'reports/spec-preflight-01/audit-retry-synthetic-root/reports/saved-holdout'
    for name in ('run-input-manifest.json','paired-results.jsonl'):
        with (run/name).open('xb') as f:f.write((oldrun/name).read_bytes())
    attempts=[]
    for number in (1,2):
        output=synthetic/'reports'/f'holdout-audit-{number:02d}.json'
        args=['closure_audit.py','--dataset','holdout','--run',str(run),
              '--tests',str(synthetic/'reports/tests.json'),'--service-tests',str(synthetic/'reports/service-tests.json'),
              '--preservation','--output',str(output)]
        out=StringIO()
        try:
            with mock.patch.object(closure_audit,'ROOT',synthetic),mock.patch('sys.argv',args),redirect_stdout(out):
                exitcode=closure_audit.main()
            error=None
        except Exception as e:
            exitcode=None
            error={'type':type(e).__name__,'message':str(e)}
        attempts.append({'number':number,'exit_code':exitcode,'error':error,
                         'output_created':output.exists(),'stdout':out.getvalue()})
        if number==1:
            first_sha=sha(output)
            marker_sha=sha(synthetic/'reports/closure-holdout-audit-attempt.json')
    result['H2_original_retry']={'attempts':attempts,
        'first_failure_preserved':first_sha==sha(synthetic/'reports/holdout-audit-01.json'),
        'claim_preserved':marker_sha==sha(synthetic/'reports/closure-holdout-audit-attempt.json'),
        'claim':load(synthetic/'reports/closure-holdout-audit-attempt.json')}
    paths={p.relative_to(ROOT).as_posix() for p in code_files(ROOT)}
    result['changed_sources_sealed']=all(r['path'] in paths for r in checks)
    result['handoff03_reports']=[{'path':r['path'],'matched':sha(ROOT/r['path'])==r['sha256']}
                                  for r in handoff['verification_reports']]
    result['passed']=(status==1 and not result['H1_original_actual_preflight']['report']['passed']
        and qa['passed'] and all(r['matched'] for r in pure)
        and attempts[0]['exit_code']==1 and attempts[1]['error']['type']=='FileExistsError'
        and not attempts[1]['output_created'] and result['H2_original_retry']['first_failure_preserved']
        and result['H2_original_retry']['claim_preserved'] and result['changed_sources_sealed']
        and all(r['matched'] for r in result['handoff03_reports']))
    result['known_blockers']=[] if result['passed'] else ['See failed direct recheck conditions']
    result['scope']='Only original H1/H2 fixes and touched-boundary controls; not final all-source or three-development approval.'
    result['source_hashes_after']=[{'path':r['path'],'sha256':sha(ROOT/r['path']),
                                  'unchanged':sha(ROOT/r['path'])==r['sha256']} for r in checks]
    assert all(r['unchanged'] for r in result['source_hashes_after'])
    write(REPORT/'recheck-result.json',result)
    print(json.dumps({'passed':result['passed'],'h1_preflight_exit':status,
                      'h1_control_matches':sum(r['matched'] for r in pure),
                      'h2_retry_error':attempts[1]['error']['type'],
                      'second_audit_output_created':attempts[1]['output_created'],
                      'actual_fresh_audit_marker_exists':result['actual_fresh_audit_marker_exists']},ensure_ascii=False))


if __name__=='__main__':main()

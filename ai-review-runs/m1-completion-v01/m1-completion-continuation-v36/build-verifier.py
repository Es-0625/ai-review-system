from pathlib import Path

H = Path(__file__).resolve().parent
source = (H.parent / 'm1-completion-continuation-v33/verify-results.mjs').read_text(encoding='utf-8')
source = source.replace('wholeflow-attribution-regression-live-v01/', 'wholeflow-attribution-regression-live-v02/')
source = source.replace("if(row.refs.host_submission){\n   try{", "const savedHost=path.join(run,'observations',row.observation_id,'host-submission.json');\n  const hostRef=row.refs.host_submission??(fs.existsSync(savedHost)?descriptor(savedHost):null);\n  if(hostRef){\n   verifyPin(hostRef);const rawHost=read(hostRef.record_ref);\n   assert.deepEqual(rawHost.request_ref,row.refs.assessment_request);\n   try{")
source = source.replace('submissionRef:row.refs.host_submission', 'submissionRef:hostRef')
source = source.replace('submission_valid:false,meaning_rows:null,public_reason:null,validation_error:', 'submission_valid:false,submission:hostRef,meaning_rows:rawHost.meaning_rows,public_reason:rawHost.assessment.public_reason,validation_error:')
anchor = "check('calibration_gate'"
extra = """check('failed_host_submission_preserved',()=>{
 const failed=hostRows.filter(r=>!r.submission_valid);
 assert.equal(failed.length,1);assert.equal(failed[0].observation_id,'AC08-R2');
 assert.equal(failed[0].meaning_rows.find(r=>r.criterion_id==='M06').status,'disagreement');
 assert.equal(hostRows.length,18);assert.equal(accepted.length,17);
 assert.equal(report.rows.find(r=>r.observation_id==='AC08-R2').raw_meaning_rows.find(r=>r.criterion_id==='M06').ai_result,'undetermined');
 assert.equal(report.rows.filter(r=>r.phase==='generation'&&r.observed).length,0);
});
"""
assert anchor in source
source = source.replace(anchor, extra + anchor)
source = source.replace('host_assessments:hostRows.length,', 'host_submissions_saved:hostRows.length,host_assessments_accepted:accepted.length,host_submissions_rejected:hostRows.filter(r=>!r.submission_valid).length,')
with (H / 'verify-results.mjs').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(source)
print('Created saved-evidence verifier; no model or retry.')

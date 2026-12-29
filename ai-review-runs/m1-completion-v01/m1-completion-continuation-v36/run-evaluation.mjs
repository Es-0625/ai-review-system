/** Run the fixed controller once; host assessments arrive through its normal inbox. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {runLive} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/index.mjs';
import {inspectLiveAuthority} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/authority.mjs';
import {descriptor,verifyPin,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url));
const save=(name,o)=>{const file=path.join(H,name);fs.writeFileSync(file,bytes(o),{flag:'wx'});return descriptor(file);};
assert.equal(read(path.join(H,'readiness-result-v01.json')).status,'passed_live_evaluation_readiness');
const options=read(path.join(H,'evaluation-options-v01.json')),authority=inspectLiveAuthority(options);
const before=read(path.join(H,'preservation-before.json'));verifyPin(before.control_snapshot);
const abort=new AbortController();process.once('SIGINT',()=>abort.abort());process.once('SIGTERM',()=>abort.abort());
save('execution-start-v01.json',{started_at:new Date().toISOString(),options:descriptor(path.join(H,'evaluation-options-v01.json')),entrypoint:descriptor(fileURLToPath(import.meta.url)),automatic_retries:0,...INVARIANTS});
let report=null,error=null;
try{report=await runLive({...options,signal:abort.signal});}
catch(e){error={code:e.code??null,message:String(e.message)};}
finally{
 save('evaluation-control-at-completion-v01.json',read(authority.coordinates.evaluation_control));
 fs.writeFileSync(authority.coordinates.evaluation_control,fs.readFileSync(before.control_snapshot.record_ref));
}
const controls={evaluation:read(authority.coordinates.evaluation_control),probe:read(authority.coordinates.probe_control)};
assert.equal(controls.evaluation.authorized,false);assert.equal(controls.evaluation.action,'pause');assert.equal(controls.evaluation.grant,null);assert.equal(controls.probe.authorized,false);
const reportFile=path.join(authority.coordinates.run_directory,'report.json');
const result={status:report?.status??'failed_before_report',error,report:fs.existsSync(reportFile)?descriptor(reportFile):null,
 completed_at:new Date().toISOString(),planned_observations:57,
 observed:report?.rows.filter(r=>r.observed).length??null,valid:report?.rows.filter(r=>r.status==='valid').length??null,
 failed:report?.rows.filter(r=>r.status==='failed').length??null,unavailable:report?.rows.filter(r=>r.status==='unavailable').length??null,
 not_run:report?.rows.filter(r=>r.status==='not_run').length??null,stop:report?.stop??null,accounting:report?.accounting??null,
 evaluation_authorized:false,evaluation_control_restored:true,automatic_retries:0,...INVARIANTS};
save('execution-result-v01.json',result);
console.log(JSON.stringify(result));
if(error||report?.status!=='finished_provisional_live_regression')process.exitCode=1;

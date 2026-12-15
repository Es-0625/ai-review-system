// Run once, preserving invalid, unavailable and unstarted schedule positions.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,readPath} from './general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {prepareWholeflowEnvironment} from './wholeflow-environment-proposal-v06/environment.mjs';
import {runPairSchedule} from './wholeflow-controller-proposal-v08/runner.mjs';
import {saveWholeflowReport} from './wholeflow-report-proposal-v03/report.mjs';

const r=import.meta.dirname,directory=join(r,'wholeflow-actual-v03'),path=join(directory,'coordinates.json');
const coordinates=JSON.parse(fs.readFileSync(path)),args=coordinates.args,roots=args.roots;
assert.equal(args.executionMode,'live');assert.equal(coordinates.planned_conversations,156);
for(const ref of Object.values(coordinates.provenance))if(ref?.record_ref)readArtifact(ref,{roots});
const reportContract=JSON.parse(readArtifact(coordinates.provenance.report_contract,{roots}));
for(const ref of reportContract.files)readArtifact(ref,{roots});
assert.equal(coordinates.provenance.execution_driver.record_ref,resolve(import.meta.filename));
const store=new ArtifactStore(join(directory,'driver-records'));
fs.writeFileSync(join(directory,'driver-started.json'),JSON.stringify({started_at:new Date().toISOString(),planned_conversations:156,automatic_retries:0},null,2)+'\n',{flag:'wx'});
const abort=new AbortController();process.once('SIGINT',()=>abort.abort(new Error('Operator interrupted actual whole conversation evaluation')));
let environment=null,evaluation=null,report=null,failure=null;
try{
 console.log(JSON.stringify({phase:'environment_probe_start',model_turn_permitted:false}));
 environment=await prepareWholeflowEnvironment({...args,signal:abort.signal});store.append('environment-return',environment);
 console.log(JSON.stringify({phase:'environment_probe_complete',status:environment.result.status,actual_model_calls:environment.result.actual_model_calls}));
 if(environment.result.status==='passed'){
  console.log(JSON.stringify({phase:'whole_conversation_start',planned:156,automatic_retries:0}));
  evaluation=await runPairSchedule({...args,environmentRef:environment.result.proof,signal:abort.signal});store.append('evaluation-return',evaluation);
  for(const ref of reportContract.files)readArtifact(ref,{roots});
  report=saveWholeflowReport({evaluationRef:evaluation.artifact,roots,directory:join(directory,'report-records')});
  store.append('report-return',{json:report.json,markdown:report.markdown});
 }
}catch(error){
 failure={code:error.code??null,message:error.message,inspection:error.inspection??null};store.append('driver-failure',failure);
}
const calls=environment?.result.actual_model_calls===0&&evaluation?evaluation.result.actual_model_calls:
 !evaluation&&environment?.result.status!=='passed'?environment?.result.actual_model_calls??null:null;
const summary={schema_version:'M1-WHOLEFLOW-ACTUAL-DRIVER-0.1',status:failure?'unavailable':evaluation?.result.status??environment?.result.status??'unavailable',
 planned_conversations:156,environment:environment?.artifact??null,evaluation:evaluation?.artifact??null,report:report?{json:report.json,markdown:report.markdown}:null,
 counts:report?.report.counts??null,actual_model_calls:calls,automatic_retries:0,failure,
 execution_completed:evaluation?.result.rows.length===156&&evaluation.result.status==='valid',
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
fs.writeFileSync(join(directory,'driver-summary.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({phase:'driver_terminal',status:summary.status,counts:summary.counts,actual_model_calls:calls,M1_complete:false}));
process.exitCode=summary.execution_completed?0:1;

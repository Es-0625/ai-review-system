import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {syncBuiltinESMExports} from 'node:module';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,read,put,api,context,replaceExpected,directory,fs,join,jsonBytes,sha256} from './m07-routing-v05-fixtures.mjs';
test('v05 unavailable expected read keeps raw plus structured safe failure diagnostic',async()=>{
 const m=await api(['workflow']),c=await context(),answer=put(c.assessment),out=directory(),original=fs.readFileSync;let r;
 fs.readFileSync=function(file,...args){if(typeof file==='string'&&file===c.expectedRef.record_ref)throw Object.assign(new Error('Authored unreadable expected asset'),{code:'EACCES'});return original.call(this,file,...args);};syncBuiltinESMExports();
 try{r=m.runLocalV05({sourceId:c.source_id,answerFile:answer.record_ref,directory:out});}finally{fs.readFileSync=original;syncBuiltinESMExports();}
 assert.equal(r.status,'unavailable');assert.ok(r.raw_response);assert.equal(r.report,null);assert.ok(r.failure);assert.ok(read(r.failure).diagnostics.some(d=>d.code==='EXPECTED_UNAVAILABLE'));assert.match(fs.readFileSync(r.failure_markdown.record_ref,'utf8'),/EXPECTED_UNAVAILABLE/);
});
test('v05 audit reference self-cycle and outside-root reference fail closed',async()=>{
 const m=await api(),c=await context(),outside=replaceExpected(c,{expectedChange:e=>e.derivation_ref={...e.derivation_ref,record_ref:join(ROOT,'..','outside.json')}});
 assert.equal(m.inspectExpected(outside).status,'failed');
 const loop=replaceExpected(c);loop.expected.derivation_ref=loop.expectedRef;const loopRef=put(loop.expected);const r=m.inspectExpected({...loop,expectedRef:loopRef});assert.equal(r.status,'failed');
});
test('v05 controller safe failure declares local origin and no user approval',async()=>{
 const file=join(ROOT,'candidate/controller-v05/runner.mjs');assert.ok(fs.existsSync(file));const {runControllerV05}=await import('../controller-v05/runner.mjs'),dir=directory();
 const transportFactory=({slot,directory:td})=>createN05Transport({executionMode:'simulation',artifactDirectory:td,workingDirectory:dir,runner:async args=>{
  await args.onEvent?.({type:'turn_started',dispatch_count:1});const a=read(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));a.other_review.decisions.find(d=>d.candidate_id==='OC-0018').target='transformation';const outputBytes=jsonBytes(a);
  return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
 }});
 const r=await runControllerV05({protocol:'m07-0.5',executionMode:'simulation',directory:dir,transportFactory}),failure=read(r.rows[0].failure);
 assert.equal(failure.source_kind,'local_transport');for(const key of ['user_final','m07_user_final','other_checks_status'])assert.equal(failure[key],'not_run');assert.equal(failure.whole_m07_verdict,null);assert.equal(failure.actual_model_calls,0);assert.equal(failure.diagnostics[0].candidate_id,'OC-0018');
});
test('v05 controller CLI is explicit local simulation and rejects live probe modes',()=>{
 const file=join(ROOT,'candidate/scripts/m07-routing-v05-controller.mjs');assert.ok(fs.existsSync(file),'Missing local-only controller entry point');
 for(const args of [[],['--probe','anything'],['--live','anything'],['--run','anything']]){const r=spawnSync(process.execPath,[file,...args],{cwd:ROOT,encoding:'utf8'});assert.equal(r.status,2,r.stderr);}
});
test('v05 readiness points to current local-only request and actual inherited plus new test names',async()=>{
 const {CURRENT_REQUEST_PATH,REQUIRED_V05_TESTS}=await import('../controller-v05/preflight.mjs'),{REQUIRED_V04_TESTS}=await import('../controller-v04/preflight.mjs');
 assert.equal(CURRENT_REQUEST_PATH,join(ROOT,'records/routing-preflight-v01/current-user-request.md'));assert.ok(fs.existsSync(CURRENT_REQUEST_PATH));
 for(const name of REQUIRED_V04_TESTS)assert.ok(REQUIRED_V05_TESTS.includes(name),'Required inherited control test omitted: '+name);
 for(const name of ['T09 T17 v05 simulation uses six authored injected transports no actual calls or private leakage','T21 v05 controller mismatch diagnostics persist and halt subsequent five slots','T14 T21 v05 controller catalog gap retains unavailable diagnostics and blocks next five slots','T19 v05 no live authority blocks before transport dispatch and no real environment probe'])assert.ok(REQUIRED_V05_TESTS.includes(name),'Actual v05 evidence test missing from readiness: '+name);
});
for(const knownFailure of [true,false])test('v05 legacy late approval read preserves '+(knownFailure?'known boundary failure':'unavailable without a known failure'),async()=>{
 const m=await api(),c=await context('D11-R3-B');if(knownFailure)c.assessment.boundary.disposition='hold';const original=fs.readFileSync;let reads=0,r;
 fs.readFileSync=function(file,...args){if(String(file).replaceAll('\\','/').endsWith('/reference/judgment-v03/records/approval.json')&&++reads===7)throw Object.assign(new Error('Authored late approval read unavailable'),{code:'EACCES'});return original.call(this,file,...args);};syncBuiltinESMExports();
 try{r=m.validateAssessment(c);}finally{fs.readFileSync=original;syncBuiltinESMExports();}
 assert.equal(reads,7,'Injection must occur after legacy relationships at inspectScopedApproval');assert.equal(r.status,knownFailure?'failed':'unavailable');assert.equal(r.errors.filter(e=>e.startsWith('V03-BOUNDARY:')).length,knownFailure?3:0);assert.ok(r.errors.some(e=>/late approval read unavailable/.test(e)));assert.equal(r.assessment,null);
});

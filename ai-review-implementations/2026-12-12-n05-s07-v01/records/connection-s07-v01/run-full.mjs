// LOCAL regression only. Does not authenticate, probe a runtime, or call a model.
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {ArtifactStore,readPath} from '../../candidate/src/artifacts.mjs';
import {inspectPreparation} from '../../candidate/preparation/readiness.mjs';
import {selectTestFiles} from '../../candidate/preparation/test-selection.mjs';
import {countsOf,completePass,LOCAL_TEST_PROFILE} from '../../candidate/scripts/test-run-profile-latency-v01.mjs';
import {inspectLive18LocalProof} from '../../candidate/controller-s07-live-v01/local-proof.mjs';
const ROOT=resolve(import.meta.dirname,'../..');
if(process.argv.length!==3||!/^[a-z0-9-]+$/.test(process.argv[2]))throw new Error('Explicit local run tag required; no execution switches');
const directory=join(import.meta.dirname,process.argv[2]+'-'+randomUUID().slice(0,8));fs.mkdirSync(directory);
const store=new ArtifactStore(directory),before=candidateSnapshot().sha256;
const preparation=inspectPreparation(ROOT),selection=selectTestFiles(ROOT,[]);
store.append('preparation',preparation);store.append('selection',selection);
const fixturePaths=[...new Set([...JSON.parse(fs.readFileSync(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json'),'utf8')).files.map(x=>x.path),'records/current-user-request.md','records/routing-preflight-v01/current-user-request.md','records/live-connection-v01/current-user-request.md','records/connection-v01/current-user-request.md','records/connection-s07-v01/current-user-request.md'])];
const fixtureChecks=fixturePaths.map(path=>{try{const ref=readPath(join(ROOT,path),{roots:[ROOT]}).descriptor;if(path==='records/connection-v01/current-user-request.md'&&ref.sha256!=='19f8e9a7f4e9816680ac9362f47563cf42be047ca65e1077640c4d24f5d83622')throw new Error('Historical fixture seed differs');return {path,status:'passed',sha256:ref.sha256,bytes:ref.bytes};}catch(error){return {path,status:'failed',message:error.message};}});
store.append('fixture-preparation',{status:fixtureChecks.every(x=>x.status==='passed')?'passed':'failed',checks:fixtureChecks,new_authorization:false,actual_model_calls:0});
if(preparation.status!=='passed'||selection.status!=='passed'||fixtureChecks.some(x=>x.status!=='passed')){
 console.log(JSON.stringify({status:'failed_or_unavailable_before_tests',preparation:preparation.errors,selection:selection.errors,fixtures:fixtureChecks.filter(x=>x.status!=='passed'),directory}));process.exit(1);
}
const tap=join(directory,'raw.tap'),args=['--test','--test-concurrency=4','--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+tap,...selection.paths];
store.append('start',{command:[process.execPath,...args],candidate_sha256:before,files:selection.paths,local_test_profile:LOCAL_TEST_PROFILE,runner:readPath(import.meta.filename,{roots:[ROOT]}).descriptor,automatic_retry:false});
console.log(JSON.stringify({status:'started_local_only',directory,files:selection.paths.length,candidate_sha256:before}));
const result=spawnSync(process.execPath,args,{cwd:ROOT,encoding:'utf8',maxBuffer:32*1024*1024});
const record={exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',candidate_sha256:before,candidate_sha256_after:candidateSnapshot().sha256,full_suite:true,actual_model_calls:0,actual_environment_or_transport_probes:0,live_binding_status:'implemented_environment_unverified',command:[process.execPath,...args],local_test_profile:LOCAL_TEST_PROFILE,...countsOf(result.stdout??'')};
let tapCounts=null;try{tapCounts=countsOf(fs.readFileSync(tap,'utf8').replace(/^# /gm,''));}catch(error){record.tap_error=error.message;}
record.tap_counts=tapCounts;
record.validation_status=completePass(record)&&tapCounts&&['test_count','passed','failed','cancelled','skipped','todo'].every(k=>record[k]===tapCounts[k])?'passed':'failed_or_incomplete';
const rawRef=store.append('full-test-result',record);store.writeBytes('spec-and-stderr',record.stdout+record.stderr,'txt');
let localCheckRef=null,localProofError=null;
if(record.validation_status==='passed')try{
 const candidateRef=store.append('local-check',{schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:before,exit_code:0,failed:0,actual_model_calls:0,test_count:record.test_count,raw_test_record:rawRef});
 inspectLive18LocalProof(candidateRef,before,[ROOT]);localCheckRef=candidateRef;
}catch(error){localProofError=error.message;store.append('local-proof-validation-failure',{status:'failed',message:localProofError,actual_model_calls:0});}
const summary={status:record.validation_status==='passed'&&localCheckRef?'passed':'failed_or_incomplete',files:selection.paths.length,test_count:record.test_count,passed:record.passed,failed:record.failed,cancelled:record.cancelled,skipped:record.skipped,todo:record.todo,candidate_sha256:before,candidate_sha256_after:record.candidate_sha256_after,raw:rawRef,tap:fs.existsSync(tap)?readPath(tap,{roots:[ROOT]}).descriptor:null,local_check:localCheckRef,local_proof_error:localProofError,automatic_retry:false,actual_model_calls:0,actual_environment_or_transport_probes:0,live_binding_status:'implemented_environment_unverified',runtime_readiness_proof_issued:false};
store.append('summary',summary);console.log(JSON.stringify(summary));process.exitCode=summary.status==='passed'?0:1;

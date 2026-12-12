// Local authored regression only. No runtime authentication, probe, model or retry.
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {ArtifactStore,readPath} from '../../candidate/src/artifacts.mjs';
import {inspectPreparation} from '../../candidate/preparation/readiness.mjs';
import {selectTestFiles} from '../../candidate/preparation/test-selection.mjs';
import {countsOf,completePass,LOCAL_TEST_PROFILE} from '../../candidate/scripts/test-run-profile-latency-v01.mjs';
const ROOT=resolve(import.meta.dirname,'../..');
const [mode,tag]=process.argv.slice(2);
if(process.argv.length!==4||!['focused','full'].includes(mode)||!/^[a-z0-9-]+$/.test(tag))throw new Error('Expected focused|full and a new local tag only');
const directory=join(import.meta.dirname,tag+'-'+randomUUID().slice(0,8));fs.mkdirSync(directory);
const store=new ArtifactStore(directory),before=candidateSnapshot().sha256;
const preparation=inspectPreparation(ROOT);
const required=JSON.parse(fs.readFileSync(join(import.meta.dirname,'required-test-files.json'),'utf8'));
const requiredSelection=selectTestFiles(ROOT,required.paths);
const requested=mode==='focused'?required.paths.filter(p=>p.includes('/m07-identity-v08-')):[];
const selection=selectTestFiles(ROOT,requested);
const selectedSet=new Set(selection.paths.map(p=>resolve(p)));
const fullListMatches=mode!=='full'||(selection.paths.length===required.paths.length&&required.paths.every(p=>selectedSet.has(resolve(ROOT,p))));
store.append('preparation',preparation);store.append('required-selection',requiredSelection);store.append('selection',selection);
const fixturePaths=[...new Set([...JSON.parse(fs.readFileSync(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json'),'utf8')).files.map(x=>x.path),'records/current-user-request.md','records/routing-preflight-v01/current-user-request.md','records/live-connection-v01/current-user-request.md','records/connection-v01/current-user-request.md','records/connection-s07-v01/current-user-request.md'])];
const fixtures=fixturePaths.map(path=>{try{const ref=readPath(join(ROOT,path),{roots:[ROOT]}).descriptor;if(path==='records/connection-v01/current-user-request.md'&&ref.sha256!=='19f8e9a7f4e9816680ac9362f47563cf42be047ca65e1077640c4d24f5d83622')throw new Error('Historical seed differs');return {path,status:'passed',...ref};}catch(error){return {path,status:'failed',message:error.message};}});
store.append('fixture-preparation',{status:fixtures.every(x=>x.status==='passed')?'passed':'failed',checks:fixtures,new_authorization:false,actual_model_calls:0});
if(preparation.status!=='passed'||requiredSelection.status!=='passed'||selection.status!=='passed'||!fullListMatches||fixtures.some(x=>x.status!=='passed')){
 const summary={status:'blocked_before_tests',tests_started:0,preparation_errors:preparation.errors,selection_errors:[...requiredSelection.errors,...selection.errors],full_list_matches:fullListMatches,fixture_errors:fixtures.filter(x=>x.status!=='passed'),actual_model_calls:0};
 store.append('summary',summary);console.log(JSON.stringify({directory,...summary}));process.exit(1);
}
const tap=join(directory,'raw.tap'),args=['--test','--test-concurrency=4','--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+tap,...selection.paths];
store.append('start',{mode,command:[process.execPath,...args],candidate_sha256:before,files:selection.paths,local_test_profile:LOCAL_TEST_PROFILE,runner:readPath(import.meta.filename,{roots:[ROOT]}).descriptor,automatic_retry:false});
console.log(JSON.stringify({status:'started_local_only',directory,files:selection.paths.length,candidate_sha256:before}));
const result=spawnSync(process.execPath,args,{cwd:ROOT,encoding:'utf8',maxBuffer:32*1024*1024});
const record={mode,exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',candidate_sha256:before,candidate_sha256_after:candidateSnapshot().sha256,full_suite:mode==='full',actual_model_calls:0,actual_environment_or_transport_probes:0,live_binding_status:'unavailable',command:[process.execPath,...args],local_test_profile:LOCAL_TEST_PROFILE,...countsOf(result.stdout??'')};
let tapCounts=null;try{tapCounts=countsOf(fs.readFileSync(tap,'utf8').replace(/^# /gm,''));}catch(error){record.tap_error=error.message;}
record.tap_counts=tapCounts;
record.validation_status=completePass(record)&&tapCounts&&['test_count','passed','failed','cancelled','skipped','todo'].every(k=>record[k]===tapCounts[k])?'passed':'failed_or_incomplete';
const raw=store.append('test-result',record);store.writeBytes('spec-and-stderr',record.stdout+record.stderr,'txt');
let proof=null;
if(record.validation_status==='passed'&&mode==='full')proof=store.append('local-check',{schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:before,exit_code:0,failed:0,actual_model_calls:0,test_count:record.test_count,raw_test_record:raw});
const summary={status:record.validation_status,mode,files:selection.paths.length,test_count:record.test_count,passed:record.passed,failed:record.failed,cancelled:record.cancelled,skipped:record.skipped,todo:record.todo,candidate_sha256:before,candidate_sha256_after:record.candidate_sha256_after,raw,tap:fs.existsSync(tap)?readPath(tap,{roots:[ROOT]}).descriptor:null,local_check:proof,automatic_retry:false,actual_model_calls:0,actual_environment_or_transport_probes:0,live_binding_status:'unavailable',runtime_readiness_proof_issued:false};
store.append('summary',summary);console.log(JSON.stringify({directory,...summary}));process.exitCode=summary.status==='passed'?0:1;

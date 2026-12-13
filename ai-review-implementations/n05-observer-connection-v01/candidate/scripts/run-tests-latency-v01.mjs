// Local concurrency-4 derivative; both CLI paths share nested observation.
import {LOCAL_TEST_PROFILE,countsOf,completePass} from './test-run-profile-latency-v01.mjs';
import {spawnSync} from 'node:child_process';
import {mkdirSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {ArtifactStore,readPath} from '../src/artifacts.mjs';
import {inspectPreparation} from '../preparation/readiness.mjs';
import {selectTestFiles} from '../preparation/test-selection.mjs';
import {prepareNestedRun,finishNestedRun} from '../acceptance-observer-v01/run.mjs';
const root=fileURLToPath(new URL('../../',import.meta.url));
const tag=(process.argv[2]??'suite').replace(/[^a-z0-9-]/gi,'-');
const preparation=inspectPreparation(root);
const preparationDir=join(root,'records/preparation-checks');mkdirSync(preparationDir,{recursive:true});
const preparationPath=join(preparationDir,tag+'-'+Date.now()+'-'+randomUUID().slice(0,8)+'.json');
writeFileSync(preparationPath,JSON.stringify({...preparation,checked_at:new Date().toISOString(),tests_started:preparation.status==='passed'?null:0},null,2)+'\n',{flag:'wx'});
if(preparation.status!=='passed'){
 console.error('COPY_PREPARATION_BLOCKED '+preparationPath);console.error(preparation.errors.join('\n'));
 process.exit(1);
}
const requested=process.argv.slice(3);
const selection=selectTestFiles(root,requested);
const selectionDir=join(root,'records/test-selection-checks');mkdirSync(selectionDir,{recursive:true});
const selectionPath=join(selectionDir,tag+'-'+Date.now()+'-'+randomUUID().slice(0,8)+'.json');
writeFileSync(selectionPath,JSON.stringify({...selection,checked_at:new Date().toISOString(),preparation_check:preparationPath,tests_started:selection.status==='passed'?null:0},null,2)+'\n',{flag:'wx'});
if(selection.status!=='passed'){
 console.error('TEST_SELECTION_BLOCKED '+selectionPath);
 for(const error of selection.errors)console.error(`${error.code}: argument[${error.index??'discovery'}]=${JSON.stringify(error.argument)}; path=${JSON.stringify(error.path)}; ${error.message}`);
 process.exit(1);
}
const paths=selection.paths;
let observation;
try{observation=prepareNestedRun(root,paths,{nodeFlags:['--test','--test-concurrency=4']});}catch(error){
 const dir=join(root,'records/nested-observation-checks');mkdirSync(dir,{recursive:true});
 const file=join(dir,tag+'-'+randomUUID()+'.json');
 writeFileSync(file,JSON.stringify({status:error.code==='ENOENT'?'unavailable':'failed',code:error.code??'NESTED_PREPARATION_ERROR',message:error.message,selection_check:selectionPath,tests_started:0,actual_model_calls:0},null,2)+'\n',{flag:'wx'});
 console.error('NESTED_OBSERVATION_BLOCKED '+file+' '+(error.code??'NESTED_PREPARATION_ERROR')+': '+error.message);process.exit(1);
}
const before=candidateSnapshot().sha256;
const started=new Date().toISOString(),result=spawnSync(process.execPath,observation.args,{cwd:root,env:observation.env,encoding:'utf8',windowsHide:true,maxBuffer:32*1024*1024});
const observationCheck=finishNestedRun(observation,result),observationPassed=['passed','not_requested'].includes(observationCheck.status);
const id=tag+'-'+Date.now()+'-'+randomUUID().slice(0,8);const dir=join(root,'records/test-runs');mkdirSync(dir,{recursive:true});
const record={id,started_at:started,preparation_check:preparationPath,selection_check:selectionPath,command:[process.execPath,...observation.args],nested_observation:observationCheck,local_test_profile:LOCAL_TEST_PROFILE,exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',actual_model_calls:0};
Object.assign(record,{candidate_sha256:before,candidate_sha256_after:candidateSnapshot().sha256,full_suite:requested.length===0,...countsOf(record.stdout)});
const complete=completePass(record)&&observationPassed;record.validation_status=complete?'passed':'failed_or_incomplete';
writeFileSync(join(dir,id+'.json'),JSON.stringify(record,null,2)+'\n',{flag:'wx'});
writeFileSync(join(dir,id+'.txt'),record.stdout+record.stderr,{flag:'wx'});
process.stdout.write(record.stdout+record.stderr);console.log('PRESERVED_TEST_RECORD '+join(dir,id+'.json'));
if(record.full_suite&&complete){const store=new ArtifactStore(join(root,'records/local-checks'));const proof=store.append('local-check',{schema_version:'N05-LOCAL-CHECK-0.1',exit_code:0,actual_model_calls:0,candidate_sha256:before,test_count:record.test_count,failed:0,raw_test_record:readPath(join(dir,id+'.json'),{roots:[root]}).descriptor});console.log('LOCAL_CHECK_PROOF '+proof.record_ref);}
if(!observationPassed)console.error('NESTED_OBSERVATION_REJECTED '+JSON.stringify(observationCheck.errors));
process.exitCode=complete?0:1;

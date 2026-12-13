import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {randomUUID} from 'node:crypto';
import {observationScope,moduleSnapshot,inspectNested,hash,put} from './contract.mjs';
export function prepareNestedRun(root,files,{nodeFlags=['--test'],env=process.env}={}){
 const scope=observationScope(env);
 if(!scope)return {enabled:false,args:[...nodeFlags,'--test-reporter=spec',...files],env:{...env}};
 const modules=moduleSnapshot(root),id='nested-'+randomUUID(),identity=scope.identity;
 const intent={schema_version:'N05-NESTED-INTENT-0.1',id,identity,owner_pid:process.pid,execution_root:resolve(root),input_sha256:scope.input_sha256,files:files.map(p=>resolve(p)),modules};
 const intentPath=join(scope.directory,id+'-intent.json');put(intentPath,intent);
 const childEnv={...env,N05_NESTED_OBSERVATION_INTENT:intentPath};delete childEnv.NODE_TEST_CONTEXT;
 return {enabled:true,id,directory:scope.directory,intent,input:scope.input,intent_sha256:hash(fs.readFileSync(intentPath)),env:childEnv,args:[...nodeFlags,'--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter='+pathToFileURL(join(root,'candidate/acceptance-observer-v01/reporter.mjs')).href,'--test-reporter-destination='+join(scope.directory,id+'-events.jsonl'),...files]};
}
export function finishNestedRun(plan,result){
 if(!plan.enabled)return {status:'not_requested',job_checked:false};
 put(join(plan.directory,plan.id+'-result.json'),{schema_version:'N05-NESTED-RESULT-0.1',id:plan.id,identity:plan.intent.identity,intent_sha256:plan.intent_sha256,owner_pid:process.pid,pid:result.pid??null,exit_code:result.status,signal:result.signal??null,error:result.error?.message??null,command:[process.execPath,...plan.args],stdout_sha256:hash(result.stdout??''),stderr_sha256:hash(result.stderr??'')});
 return inspectNested(plan.directory,plan.id,{input:plan.input});
}

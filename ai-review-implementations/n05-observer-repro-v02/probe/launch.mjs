import fs from 'node:fs';
import {join,resolve,relative,isAbsolute} from 'node:path';
import {pathToFileURL} from 'node:url';
import {spawnSync} from 'node:child_process';
const ROOT=resolve(import.meta.dirname,'..'),id=process.argv[2],directory=resolve(process.env.N05_REPRO_RECORD_DIR??''),rel=relative(join(ROOT,'records'),directory);
if(!/^R0[1-9]$/.test(id??'')||process.env.N05_REPRO_CASE!==id||!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Explicit owned diagnostic case required');
const childCwd=join(ROOT,'fixtures/inner'),env={...process.env};
if(env.NODE_TEST_CONTEXT!==undefined)throw new Error('Launcher unexpectedly received nested test context');
let args;
if(id==='R01'||id==='R09')args=[join(ROOT,'probe/plain-child.mjs')];
else {
 args=['--test','--test-reporter=spec'];
 if(id==='R06'){
  delete env.NODE_OPTIONS;
  args.unshift('--import='+pathToFileURL(join(ROOT,'candidate/acceptance-v02/observe.mjs')).href);
 }
 if(id==='R07'||id==='R08'){
  const reporter=pathToFileURL(join(ROOT,'probe',id==='R07'?'coordinator-reporter.mjs':'observer-reporter.mjs')).href;
  args.push('--test-reporter-destination=stdout','--test-reporter='+reporter,'--test-reporter-destination='+join(directory,'coordinator.jsonl'));
 }
 if(id==='R03')args.push(join(childCwd,'first.test.mjs'));
 else if(id==='R04')args.push('first.test.mjs','한글 space.test.mjs');
 else if(id!=='R05')args.push('first.test.mjs');
}
if(id==='R09')delete env.NODE_OPTIONS;
const intent={case_id:id,launcher_pid:process.pid,launcher_parent_pid:process.ppid,executable:process.execPath,args,cwd:childCwd,node_options_inherited:process.env.NODE_OPTIONS??null,node_options_sent:env.NODE_OPTIONS??null,node_test_context_sent:env.NODE_TEST_CONTEXT??null,collector_directory_sent:env.N05_COLLECT_DIR,collector_run_id_sent:env.N05_ACCEPTANCE_RUN_ID,automatic_retries:0};
fs.writeFileSync(join(directory,'launch-intent.json'),JSON.stringify(intent,null,2)+'\n',{flag:'wx'});
const result=spawnSync(process.execPath,args,{cwd:childCwd,env,encoding:'utf8',windowsHide:true,maxBuffer:4*1024*1024});
fs.writeFileSync(join(directory,'launch-result.json'),JSON.stringify({...intent,child_pid:result.pid??null,exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',actual_model_calls:0},null,2)+'\n',{flag:'wx'});
process.exitCode=typeof result.status==='number'?result.status:1;

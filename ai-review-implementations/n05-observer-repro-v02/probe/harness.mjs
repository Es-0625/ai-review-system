import fs from 'node:fs';
import {join,resolve,relative,isAbsolute} from 'node:path';
import {spawnSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {countsOf} from '../candidate/scripts/test-run-profile-latency-v01.mjs';
const ROOT=resolve(import.meta.dirname,'..'),cases=JSON.parse(fs.readFileSync(join(import.meta.dirname,'cases.json'),'utf8')).cases;
export function executeCase(id){
 const selected=cases.find(r=>r.id===id);assert.ok(selected);
 const owned=resolve(process.env.N05_COLLECT_DIR??''),rel=relative(join(ROOT,'records'),owned);assert.ok(rel&&!rel.startsWith('..')&&!isAbsolute(rel));
 const directory=join(owned,'probe');fs.mkdirSync(directory);
 const env={...process.env,N05_REPRO_CASE:id,N05_REPRO_RECORD_DIR:directory};delete env.NODE_TEST_CONTEXT;
 const result=spawnSync(process.execPath,[join(ROOT,'probe/launch.mjs'),id],{cwd:ROOT,env,encoding:'utf8',windowsHide:true,maxBuffer:4*1024*1024});
 fs.writeFileSync(join(directory,'outer-result.json'),JSON.stringify({case_id:id,owner_pid:process.pid,launcher_pid:result.pid??null,exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',actual_model_calls:0},null,2)+'\n',{flag:'wx'});
 assert.equal(result.status,0,result.stderr);assert.equal(result.error,undefined);
 const launched=JSON.parse(fs.readFileSync(join(directory,'launch-result.json'),'utf8'));assert.equal(launched.exit_code,0,launched.stderr);assert.equal(launched.error,null);
 const bodies=fs.readdirSync(directory).filter(n=>/^body-.+\.json$/.test(n)).map(n=>JSON.parse(fs.readFileSync(join(directory,n),'utf8')));
 assert.equal(bodies.length,selected.inner_tests||1);assert.ok(bodies.every(r=>r.case_id===id&&r.value===4));
 if(selected.inner_tests){const count=countsOf(launched.stdout);assert.equal(count.test_count,selected.inner_tests);assert.equal(count.passed,selected.inner_tests);for(const key of ['failed','cancelled','skipped','todo'])assert.equal(count[key],0);}
 // Observer presence is deliberately assessed after termination, not asserted as a passing test here.
}

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
import * as common from '../observability/phase-observer.mjs';
import * as compatible from './support/phase-observer.mjs';
const root=resolve(import.meta.dirname,'../..'),base=join(root,'records/dependency-observer-tests');
fs.mkdirSync(base,{recursive:true});

test('shared observer and legacy test path expose the same functions and state',()=>{
 assert.deepEqual(Object.keys(common),Object.keys(compatible));
 for(const key of Object.keys(common))assert.equal(common[key],compatible[key],key);
});

function child(enabled){
 const directory=fs.mkdtempSync(join(base,enabled?'enabled-':'disabled-')),trace=join(directory,'trace');fs.mkdirSync(trace);
 const file=join(directory,'probe.mjs'),a=pathToFileURL(join(root,'candidate/observability/phase-observer.mjs')).href,b=pathToFileURL(join(root,'candidate/test/support/phase-observer.mjs')).href;
 fs.writeFileSync(file,`import * as shared from ${JSON.stringify(a)};import * as alias from ${JSON.stringify(b)};const error=new Error('authored');let same=false;const value=await alias.phaseContext('U01',()=>shared.phaseAsync('dependency.probe',async()=>{try{alias.phaseSync('dependency.error',()=>{throw error;});}catch(e){same=e===error;}return 37;}));console.log(JSON.stringify({value,same,identity:shared.phaseSync===alias.phaseSync}));\n`,{flag:'wx'});
 const env={...process.env};delete env.NODE_TEST_CONTEXT;delete env.N05_PHASE_TRACE_DIR;delete env.N05_PHASE_ROOT;delete env.N05_PHASE_CASE_MAP;delete env.N05_PHASE_ACTIVE_CASE;
 if(enabled)Object.assign(env,{N05_PHASE_TRACE_DIR:trace,N05_PHASE_ROOT:root});
 const result=spawnSync(process.execPath,[file],{cwd:root,env,encoding:'utf8',windowsHide:true});
 fs.writeFileSync(join(directory,'result.json'),JSON.stringify({exit_code:result.status,stdout:result.stdout,stderr:result.stderr,error:result.error?.message??null,actual_model_calls:0},null,2),{flag:'wx'});
 assert.equal(result.status,0,result.stderr);assert.deepEqual(JSON.parse(result.stdout),{value:37,same:true,identity:true});
 return {trace,result};
}
test('disabled common observer preserves values and original error identity without trace output',()=>{
 const {trace,result}=child(false);assert.deepEqual(fs.readdirSync(trace),[]);assert.equal(result.stderr,'');
});
test('enabled common observer retains one shared trace and balanced success/error observations',()=>{
 const {trace,result}=child(true),files=fs.readdirSync(trace);assert.equal(result.stderr,'');assert.equal(files.length,1);
 const rows=fs.readFileSync(join(trace,files[0]),'utf8').trim().split('\n').map(JSON.parse);
 assert.equal(rows.filter(r=>r.stage==='observer.ready').length,1);assert.equal(rows.filter(r=>r.stage==='observer.process_exit').length,1);
 const start=rows.filter(r=>r.type==='span_start'),end=rows.filter(r=>r.type==='span_end');assert.equal(start.length,2);assert.equal(end.length,2);
 assert.ok(start.every(r=>r.test_id==='U01'));assert.deepEqual(new Set(start.map(r=>r.span_id)),new Set(end.map(r=>r.span_id)));
 assert.equal(end.find(r=>r.stage==='dependency.error').status,'threw');assert.equal(end.find(r=>r.stage==='dependency.probe').status,'fulfilled');
});
test('runtime observer imports do not depend on the omitted test directory',()=>{
 let count=0;
 function visit(directory){for(const item of fs.readdirSync(directory,{withFileTypes:true})){const file=join(directory,item.name);if(item.isDirectory()){if(file!==join(root,'candidate/test'))visit(file);}else if(item.name.endsWith('.mjs')){const text=fs.readFileSync(file,'utf8');assert.ok(!text.includes('../test/support/phase-observer.mjs'),file);if(text.includes('../observability/phase-observer.mjs'))count++;}}}
 visit(join(root,'candidate'));assert.equal(count,11);
});

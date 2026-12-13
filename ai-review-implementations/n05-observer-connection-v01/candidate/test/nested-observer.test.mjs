import test,{before} from 'node:test';import assert from 'node:assert/strict';
import fs from 'node:fs';import {join,resolve} from 'node:path';import {pathToFileURL} from 'node:url';import {randomUUID} from 'node:crypto';
import {ownedRun,put} from '../acceptance-v02/owned-run.mjs';
import {collectShard} from '../acceptance-v02/collect.mjs';
import {moduleNames,hash,observationScope} from '../acceptance-observer-v01/contract.mjs';
import {prepareNestedRun} from '../acceptance-observer-v01/run.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),parent=join(ROOT,'records/nested-observer-cases');fs.mkdirSync(parent,{recursive:true});
const batch=fs.mkdtempSync(join(parent,'case-')),inputs=join(batch,'inputs');fs.mkdirSync(inputs);
const url=p=>JSON.stringify(pathToFileURL(join(ROOT,p)).href),write=(p,s)=>fs.writeFileSync(p,s,{flag:'wx'}),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const bindings={run_id:'nested-boundary-'+randomUUID(),scope:'local_authored_observation_boundary'},options={expectedBindings:bindings,expectedConcurrency:1};
let normal,good,id,otherId,host,body,records;
before(async()=>{
 body=join(inputs,'body.test.mjs');
 write(body,`import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {dirname,join} from 'node:path';
const p=process.env.N05_NESTED_OBSERVATION_INTENT,dir=dirname(p),intent=JSON.parse(fs.readFileSync(p)),ready=JSON.parse(fs.readFileSync(join(dir,intent.id+'-ready.json'))),context=JSON.parse(fs.readFileSync(join(dir,'context-'+process.ppid+'-0.jsonl'),'utf8').split('\\n')[0]);
assert.equal(ready.pid,process.ppid);assert.equal(ready.observer_ready,true);assert.equal(context.event,'context_start');assert.equal(context.pid,process.ppid);
fs.writeFileSync(join(dir,intent.id+'-body-order.json'),JSON.stringify({ready_before_body:true,observer_start_before_body:true,parent_pid:process.ppid,pid:process.pid}));
test('body sees the parent observer and ready record before execution',()=>assert.equal(2+2,4));\n`);
 host=join(inputs,'cli-host.test.mjs');
 write(host,`import test from 'node:test';import assert from 'node:assert/strict';import {spawnSync} from 'node:child_process';
for(const name of ['run-tests.mjs','run-tests-latency-v01.mjs'])test('actual CLI '+name,()=>{const env={...process.env};delete env.NODE_TEST_CONTEXT;const r=spawnSync(process.execPath,[${JSON.stringify(join(ROOT,'candidate/scripts'))}+'/'+name,'nested-connection',${JSON.stringify(body)}],{env,cwd:${JSON.stringify(ROOT)},encoding:'utf8',windowsHide:true});assert.equal(r.status,0,r.stdout+r.stderr);assert.match(r.stdout,/tests\\s+1/);});\n`);
 normal=join(batch,'normal');await ownedRun({root:ROOT,directory:normal,files:[host],bindings,concurrency:1});
 good=collectShard(normal,{...options,expectedFiles:[host]});put(join(normal,'collected.json'),good);
 assert.equal(good.status,'passed',JSON.stringify(good.errors));assert.equal(good.nested_observations.length,2);[id,otherId]=good.nested_observations.map(r=>r.id);
 records=good.nested_observations;
});
function clone(name){const d=join(batch,name);fs.cpSync(normal,d,{recursive:true,errorOnExist:true});return d;}
function json(d,name,fn){const p=join(d,name),v=read(p);fn(v);fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n');}
function events(d,name,fn){const p=join(d,name),v=fs.readFileSync(p,'utf8').trimEnd().split('\n').map(JSON.parse),next=fn(v)??v;fs.writeFileSync(p,next.map(JSON.stringify).join('\n')+'\n');}
function check(d){return collectShard(d,{...options,expectedFiles:[host]});}
function rejected(name,edit,code){const d=clone(name);edit(d);const r=check(d);put(join(d,'boundary-result.json'),r);assert.equal(r.accepted,false);assert.ok(r.errors.some(e=>e.code===code),JSON.stringify(r.errors));}
test('N01 both actual CLIs preserve native output and collect their nested parents',()=>{assert.equal(good.counts.test_count,2);assert.ok(records.every(r=>r.status==='passed'&&r.counts.test_count===1&&r.job_checked));assert.equal(new Set(records.map(r=>r.pid)).size,2);});
test('N02 observer readiness precedes actual test-file body in both CLIs',()=>{for(const r of records){const order=read(join(normal,r.id+'-body-order.json'));assert.equal(order.parent_pid,r.pid);assert.equal(order.ready_before_body,true);assert.equal(order.observer_start_before_body,true);assert.equal(r.child_hosts[0].pid,order.pid);}});
test('N03 nested reporter does not send an early outer terminal summary',()=>{const events=fs.readFileSync(join(normal,'control.jsonl'),'utf8').trimEnd().split('\n').map(JSON.parse).filter(e=>e.event==='terminal_summary');assert.equal(events.length,1);assert.equal(events[0].pid,good.job.root_pid);});
test('N04 missing reporter readiness is unavailable',()=>rejected('missing-ready',d=>fs.unlinkSync(join(d,id+'-ready.json')),'NESTED_RECORD_UNAVAILABLE'));
test('N05 missing intent cannot hide remaining observation artifacts',()=>rejected('missing-intent',d=>fs.unlinkSync(join(d,id+'-intent.json')),'NESTED_RECORD_UNAVAILABLE'));
test('N06 missing process result cannot be inferred from passing totals',()=>rejected('missing-result',d=>fs.unlinkSync(join(d,id+'-result.json')),'NESTED_RECORD_UNAVAILABLE'));
test('N07 missing reporter stream is unavailable',()=>rejected('missing-events',d=>fs.unlinkSync(join(d,id+'-events.jsonl')),'NESTED_RECORD_UNAVAILABLE'));
test('N08 missing overall summary is not replaced by file summaries',()=>rejected('missing-total',d=>events(d,id+'-events.jsonl',v=>v.filter(e=>e.type!=='test:summary'||e.data?.file).map((e,i)=>({...e,seq:i+1}))),'NESTED_TOTAL_MISSING'));
test('N09 missing file summary is not replaced by a total',()=>rejected('missing-file',d=>events(d,id+'-events.jsonl',v=>v.filter(e=>e.type!=='test:summary'||!e.data?.file).map((e,i)=>({...e,seq:i+1}))),'NESTED_FILE_COVERAGE'));
test('N10 missing reporter end blocks an otherwise passing stream',()=>rejected('missing-end',d=>events(d,id+'-events.jsonl',v=>v.slice(0,-1)),'NESTED_REPORTER_INCOMPLETE'));
test('N11 missing parent context exit remains unavailable',()=>rejected('missing-context-exit',d=>events(d,'context-'+records[0].pid+'-0.jsonl',v=>v.filter(e=>e.event!=='context_exit')),'NESTED_CONTEXT_INCOMPLETE'));
test('N12 a foreign run identity is rejected',()=>rejected('foreign-run',d=>json(d,id+'-ready.json',v=>v.identity.run_id='foreign'),'NESTED_ARTIFACT_BINDING'));
test('N13 a foreign binding digest is rejected',()=>rejected('foreign-binding',d=>events(d,id+'-events.jsonl',v=>{v[0].identity.bindings_sha256='0'.repeat(64);return v;}),'NESTED_REPORTER_IDENTITY'));
test('N14 a ready record from another invocation cannot substitute',()=>rejected('swapped-ready',d=>fs.writeFileSync(join(d,id+'-ready.json'),fs.readFileSync(join(d,otherId+'-ready.json'))),'NESTED_ARTIFACT_BINDING'));
test('N15 a PID outside the owned Job is rejected',()=>rejected('foreign-pid',d=>json(d,id+'-result.json',v=>v.pid=99999999),'NESTED_JOB_OWNERSHIP'));
test('N16 wrong child parent linkage is rejected',()=>rejected('wrong-child-parent',d=>events(d,'context-'+records[0].child_hosts[0].pid+'-0.jsonl',v=>{v[0].parent_pid=99999999;return v;}),'NESTED_CHILD_COVERAGE'));
test('N17 a missing child context is rejected',()=>rejected('missing-child',d=>fs.unlinkSync(join(d,'context-'+records[0].child_hosts[0].pid+'-0.jsonl')),'NESTED_CHILD_COVERAGE'));
test('N18 wrong native totals are rejected',()=>rejected('wrong-total',d=>events(d,id+'-events.jsonl',v=>{const t=v.find(e=>e.type==='test:summary'&&!e.data.file);t.data.counts.tests++;t.data.counts.passed++;return v;}),'NESTED_FILE_TOTALS'));
test('N19 known process failure takes precedence when readiness is missing',()=>{const d=clone('known-failure');fs.unlinkSync(join(d,id+'-ready.json'));json(d,id+'-result.json',v=>v.exit_code=1);const r=check(d);put(join(d,'boundary-result.json'),r);assert.equal(r.status,'failed');assert.ok(r.errors.some(e=>e.code==='NESTED_PROCESS_FAILURE'));});

function scopeFixture(name){
 const directory=join(batch,name);fs.mkdirSync(directory);const bindings={run_id:'scope-'+name};const sha=hash(JSON.stringify(bindings));
 put(join(directory,'input.json'),{root:ROOT,bindings,bindings_sha256:sha,shard_id:name});
 return {directory,env:{N05_COLLECT_ROOT:ROOT,N05_COLLECT_DIR:directory,N05_COLLECT_SHARD_ID:name,N05_COLLECT_BINDINGS_SHA:sha,N05_ACCEPTANCE_RUN_ID:bindings.run_id,N05_ACCEPTANCE_BINDINGS:JSON.stringify(bindings)}};
}
function moduleCopy(name){const root=join(batch,name);for(const path of moduleNames){fs.mkdirSync(resolve(root,path,'..'),{recursive:true});fs.copyFileSync(join(ROOT,path),join(root,path));}return root;}
test('N20 standalone preparation retains original spec command without observation',()=>{const p=prepareNestedRun(ROOT,[body],{env:{}});assert.equal(p.enabled,false);assert.deepEqual(p.args,['--test','--test-reporter=spec',body]);});
test('N21 partial observation environment blocks preparation',()=>assert.throws(()=>observationScope({N05_COLLECT_DIR:normal}),e=>e.code==='NESTED_SCOPE_INCOMPLETE'));
test('N22 altered run and binding environment block before any intent is created',()=>{for(const key of ['N05_ACCEPTANCE_RUN_ID','N05_COLLECT_BINDINGS_SHA']){const f=scopeFixture('bad-'+key);assert.throws(()=>prepareNestedRun(ROOT,[body],{env:{...f.env,[key]:'foreign'}}),e=>e.code==='NESTED_SCOPE_BINDING');assert.deepEqual(fs.readdirSync(f.directory),['input.json']);}});
for(const [number,path] of [[23,'candidate/acceptance-observer-v01/reporter.mjs'],[24,'candidate/acceptance-v02/observe.mjs']])test('N'+number+' missing '+path+' blocks before intent creation',()=>{const f=scopeFixture('missing-module-'+number),root=moduleCopy('modules-'+number);fs.unlinkSync(join(root,path));assert.throws(()=>prepareNestedRun(root,[body],{env:f.env}),e=>e.code==='ENOENT');assert.deepEqual(fs.readdirSync(f.directory),['input.json']);});

test('N25 actual reporter load failure prevents the test body and stays rejected',async()=>{
 const copy=moduleCopy('load-failure-modules');fs.writeFileSync(join(copy,'candidate/acceptance-observer-v01/reporter.mjs'),"throw new Error('authored reporter load failure');\n");
 const marker=join(inputs,'must-not-start.marker'),target=join(inputs,'must-not-start.test.mjs');write(target,`import test from 'node:test';import fs from 'node:fs';fs.writeFileSync(${JSON.stringify(marker)},'started');test('must not run',()=>{});\n`);
 const f=join(inputs,'load-failure-host.test.mjs');write(f,`import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {spawnSync} from 'node:child_process';import {prepareNestedRun,finishNestedRun} from ${url('candidate/acceptance-observer-v01/run.mjs')};test('authored loading failure',()=>{const p=prepareNestedRun(${JSON.stringify(copy)},[${JSON.stringify(target)}]);const r=spawnSync(process.execPath,p.args,{env:p.env,encoding:'utf8',windowsHide:true});const audit=finishNestedRun(p,r);assert.notEqual(r.status,0);assert.notEqual(audit.status,'passed');assert.equal(fs.existsSync(${JSON.stringify(marker)}),false);});\n`);
 const d=join(batch,'actual-load-failure'),b={...bindings,run_id:'load-failure-'+randomUUID()};await ownedRun({root:ROOT,directory:d,files:[f],bindings:b,concurrency:1});const r=collectShard(d,{expectedBindings:b,expectedFiles:[f],expectedConcurrency:1});put(join(d,'collected.json'),r);assert.equal(r.accepted,false);assert.ok(r.errors.some(e=>e.code==='NESTED_PROCESS_FAILURE'));assert.equal(r.job.quiescent,true);assert.equal(fs.existsSync(marker),false);
});
test('N26 ordinary Node with zero exit but no observer remains unavailable',async()=>{
 const f=join(inputs,'ordinary-unobserved-host.test.mjs');write(f,`import test from 'node:test';import assert from 'node:assert/strict';import {spawnSync} from 'node:child_process';test('ordinary unobserved child',()=>{const env={...process.env};for(const k of Object.keys(env))if(k.startsWith('N05_')||k==='NODE_OPTIONS'||k==='NODE_TEST_CONTEXT')delete env[k];const r=spawnSync(process.execPath,['-e','process.stdout.write(String(2+2))'],{env,encoding:'utf8',windowsHide:true});assert.equal(r.status,0);assert.equal(r.stdout,'4');});\n`);
 const d=join(batch,'actual-unobserved'),b={...bindings,run_id:'unobserved-'+randomUUID()};await ownedRun({root:ROOT,directory:d,files:[f],bindings:b,concurrency:1});const r=collectShard(d,{expectedBindings:b,expectedFiles:[f],expectedConcurrency:1});put(join(d,'collected.json'),r);assert.equal(r.status,'unavailable');assert.ok(r.errors.some(e=>e.code==='NODE_DESCENDANT_CONTEXT_MISSING'));assert.equal(r.job.quiescent,true);assert.equal(r.counts.passed,1);
});

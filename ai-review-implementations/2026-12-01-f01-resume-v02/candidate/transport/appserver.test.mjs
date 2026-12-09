import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,writeFile,readFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {watch} from 'node:fs';
import {runAppServer,makeThreadParams} from './appserver.mjs';
test('thread has no environment, extensions or implicit document context',()=>{
 const p=makeThreadParams({instructions:'fixed',workingDirectory:'C:/empty',disabledMcp:['a']});
 assert.deepEqual(p.environments,[]);assert.deepEqual(p.dynamicTools,[]);assert.deepEqual(p.selectedCapabilityRoots,[]);assert.equal(p.ephemeral,true);
 assert.equal(p.baseInstructions,'fixed');assert.equal(p.config['mcp_servers.a.enabled'],false);
 assert.equal(p.config['include_environment_context'],false);
});
async function fixture(mode){
 const dir=await mkdtemp(path.join(tmpdir(),'n02-appserver-test-'));
 const script=path.join(dir,'server.mjs');
 await writeFile(script,`import readline from 'node:readline';const send=o=>console.log(JSON.stringify(o));for await(const l of readline.createInterface({input:process.stdin})){const r=JSON.parse(l);if(!r.id)continue;if(r.method==='initialize')send({id:r.id,result:{}});if(r.method==='config/read')send({id:r.id,result:{config:{mcp_servers:{example:{url:'SECRET-TEST-VALUE'}}}}});if(r.method==='thread/start')send({id:r.id,result:{thread:{id:'thread1'},model:'gpt-6.2-astra',reasoningEffort:'xhigh',serviceTier:'default'}});if(r.method==='turn/start'){send({id:r.id,result:{turn:{id:'turn1'}}});send({method:'item/completed',params:{threadId:'thread1',turnId:'turn1',item:{type:'userMessage',id:'u1',content:[]}}});${mode==='failure'?`send({method:'turn/completed',params:{threadId:'thread1',turn:{id:'turn1',status:'failed',error:{message:'synthetic failure'}}}});`:`send({method:'item/completed',params:{threadId:'thread1',turnId:'turn1',item:{type:'agentMessage',id:'m1',phase:'final_answer',text:' {"original":"한글"}\\r\\n'}}});send({method:'thread/tokenUsage/updated',params:{threadId:'thread1',turnId:'turn1',tokenUsage:{last:{inputTokens:3,cachedInputTokens:1,outputTokens:2,reasoningOutputTokens:0,totalTokens:5}}}});send({method:'turn/completed',params:{threadId:'thread1',turn:{id:'turn1',status:'completed',items:[]}}});`}}}`);
 return {dir,script};
}
test('JSON-RPC adapter preserves final message and usage, redacts config/read raw values',async()=>{
 const {dir,script}=await fixture('success');const out=path.join(dir,'capture');
 const r=await runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]});
 assert.equal(r.outputBytes.toString(),' {"original":"한글"}\r\n');assert.equal(r.usage.input_tokens,3);assert.equal(r.usage.cost,null);
 assert.ok(!(await readFile(path.join(out,'stdout.raw.jsonl'),'utf8')).includes('SECRET-TEST-VALUE'));
 assert.equal(r.transport.spawn_count,1);
});
test('failed turn keeps execution failure and does not turn missing output into invalid model JSON',async()=>{
 const {dir,script}=await fixture('failure');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'capture'),workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.status==='failed'&&e.record.output_present===false);
});

test('fixed model mismatch blocks turn/start before any generation',async()=>{
 const {dir,script}=await fixture('success');
 await writeFile(script,(await readFile(script,'utf8')).replace("model:'gpt-6.2-astra'","model:'different-model'"));
 const out=path.join(dir,'capture');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}),/Effective model/);
 assert.ok(!(await readFile(path.join(out,'stdin.raw.jsonl'),'utf8')).includes('turn/start'));
});

test('raw tool call fails, preserves observed raw usage even before tokenUsage notification',async()=>{
 const {dir,script}=await fixture('success');
 const code=await readFile(script,'utf8');
 const marker="send({method:'item/completed',params:{threadId:'thread1',turnId:'turn1',item:{type:'agentMessage'";
 const injected="send({method:'rawResponseItem/completed',params:{item:{type:'function_call',name:'skills.list'}}});send({method:'rawResponse/completed',params:{responseId:'raw1',usage:{inputTokens:8,outputTokens:4,totalTokens:12,cachedInputTokens:0,reasoningOutputTokens:0}}});";
 const split=code.indexOf(marker);assert.ok(split>0);
 await writeFile(script,code.slice(0,split)+injected+'}}');
 const out=path.join(dir,'capture');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.tool_events.length===1&&e.record.usage?.totalTokens===12);
});

test('thread total usage overrides raw response/last usage without double counting',async()=>{
 const {dir,script}=await fixture('success');let code=await readFile(script,'utf8');
 code=code.replace("tokenUsage:{last:","tokenUsage:{total:{inputTokens:16,outputTokens:8,totalTokens:24},last:");
 await writeFile(script,code);
 const r=await runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'capture'),workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]});
 assert.equal(r.usage.total_tokens,24);assert.equal(r.usage.output_tokens,8);
});

test('App Server preabort never spawns, inflight abort remains cancelled',async()=>{
 const {dir,script}=await fixture('success');const pre=new AbortController();pre.abort();
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'pre'),workingDirectory:dir,instructions:'fixed',signal:pre.signal}),e=>e.record.spawn_count===0);
 let code=await readFile(script,'utf8');const at=code.indexOf("if(r.method==='turn/start')");
 await writeFile(script,code.slice(0,at)+"if(r.method==='turn/start'){setInterval(()=>{},1000);}}");
 const inflight=new AbortController();const result=runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'during'),workingDirectory:dir,instructions:'fixed',signal:inflight.signal,executable:process.execPath,prefixArgs:[script]});
 setTimeout(()=>inflight.abort(),180);
 await assert.rejects(result,e=>e.record.status==='cancelled'&&e.record.spawn_count===1);
});

async function atomicFixture(fault){
 const dir=await mkdtemp(path.join(tmpdir(),'n02-appserver-boundary-'));const script=path.join(dir,'server.mjs');
 await writeFile(script,`import readline from 'node:readline';const fault=${JSON.stringify(fault)};for await(const l of readline.createInterface({input:process.stdin})){const r=JSON.parse(l);let lines=[];const send=x=>lines.push(JSON.stringify(x));if(r.method==='initialize'){if(fault==='null')lines.push('null');else send({id:r.id,result:{}});}if(r.method==='config/read'){if(fault==='malformed-config')lines.push('{bad-protocol');if(fault==='late-config')send({id:900,method:'unexpected/approval',params:{}});send({id:r.id,result:{config:{mcp_servers:{fake:{url:'SYNTHETIC-SECRET-MARKER'}}}}});}if(r.method==='thread/start')send({id:r.id,result:{thread:{id:'t'},model:'gpt-6.2-astra',reasoningEffort:'xhigh',serviceTier:'default'}});if(r.method==='turn/start'){send({id:r.id,result:{turn:{id:'v'}}});send({method:'item/completed',params:{item:{type:'agentMessage',id:'m',phase:'final_answer',text:'{}'}}});send({method:'turn/completed',params:{turn:{id:'v',status:'completed'}}});if(fault==='late-json')lines.push('{malformed');if(fault==='duplicate-final')send({method:'item/completed',params:{item:{type:'agentMessage',id:'m2',phase:'final_answer',text:'{}'}}});}if(lines.length){const text=lines.join('\\n')+'\\n';if(fault==='closed-startup'&&r.method==='config/read')process.stdout.write(text,()=>process.exit(0));else process.stdout.write(text);}}`);
 return {dir,script};
}
test('config replies remain redacted when an earlier fault cleared pending RPCs',async()=>{
 const {dir,script}=await atomicFixture('late-config'),out=path.join(dir,'capture');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}));
 assert.ok(!(await readFile(path.join(out,'stdout.raw.jsonl'),'utf8')).includes('SYNTHETIC-SECRET-MARKER'));
});
for(const fault of ['late-json','duplicate-final','null'])test(`protocol ${fault} is retained as failed even near completion`,async()=>{
 const {dir,script}=await atomicFixture(fault),out=path.join(dir,'capture');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.status==='failed');
 assert.equal(JSON.parse(await readFile(path.join(out,'transport.json'),'utf8')).status,'failed');
});
test('unexpected startup close settles as failure without depending on cancellation',async()=>{
 const {dir,script}=await atomicFixture('closed-startup'),out=path.join(dir,'capture');
 const safety=new AbortController();const guard=setTimeout(()=>safety.abort(),1500);
 try{await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',signal:safety.signal,executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.status==='failed');}finally{clearTimeout(guard);}
});
for(const [mode,replaceFrom,replaceTo] of [
 ['numeric-method',"send({id:r.id,result:{}})","send({method:1})"],
 ['bad-final-text',"text:'{}'","text:42"]
])test(`parsed ${mode} envelope cannot escape the recorded failure path`,async()=>{
 const {dir,script}=await atomicFixture('success');await writeFile(script,(await readFile(script,'utf8')).replace(replaceFrom,replaceTo));
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'capture'),workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.status==='failed');
});
test('cancel during output persistence cannot return a completed result',async()=>{
 const {dir,script}=await fixture('success'),out=path.join(dir,'capture'),ctl=new AbortController();
 const watcher=watch(dir,{recursive:true},(_,name)=>{if(name?.endsWith('output.raw.json'))ctl.abort();});
 try{await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',signal:ctl.signal,executable:process.execPath,prefixArgs:[script]}),e=>e.record.status==='cancelled'&&e.record.output_present===true);}finally{watcher.close();}
});

test('malformed line before config reply cannot expose the buffered config tail',async()=>{
 const {dir,script}=await atomicFixture('malformed-config'),out=path.join(dir,'capture');
 await assert.rejects(runAppServer({inputBytes:Buffer.from('{}'),artifactDirectory:out,workingDirectory:dir,instructions:'fixed',executable:process.execPath,prefixArgs:[script]}));
 assert.ok(!(await readFile(path.join(out,'stdout.raw.jsonl'),'utf8')).includes('SYNTHETIC-SECRET-MARKER'));
});
